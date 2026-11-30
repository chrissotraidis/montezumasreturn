#include "velocity_field.h"
#include "actors.h"
#include "bodies.h"
#include <math.h>
#include "math_compat.h"
#include <stdlib.h>
#include <string.h>

_Static_assert(sizeof(actor_def_t) == 124, "actor record layout");
_Static_assert(sizeof(pickup_def_t) == 32, "pickup record layout");
_Static_assert(sizeof(level_rope_t) == 36, "rope record layout");

#define ACTOR_GRAVITY 10.0f
#define FLYER_STEER 2.0f        // 1/s: velocity error to acceleration
#define BITE_COOLDOWN 1.0f      // s between bites or punches
#define HIT_STUN 0.45f          // s an actor reels after Max's strike
#define HIT_IMPULSE 245.0f      // 7 units/s on a 35-mass eagle (native trace)
#define ORBIT 1.6f              // eagles circle Max this far out
#define ORBIT_RATE 1.4f         // rad/s
#define SWOOP_PERIOD 3.0f       // s between swoops
#define SWOOP_TIME 0.8f
#define STRIKE_NEAR 0.2f        // strike window in front of Max (traced hits)
#define STRIKE_FAR 1.7f
#define STRIKE_SIDE 0.95f
#define STRIKE_LOW -0.8f
#define STRIKE_HIGH 1.1f

static float dot3(const float a[3], const float b[3]) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

static float motion_value(const uint8_t *p) {
    const uint32_t bits=(uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
    float value;
    memcpy(&value,&bits,sizeof value);
    return value;
}

static unsigned nav_u16(const uint8_t *data) { return (unsigned)data[0]<<8 | data[1]; }

static bool load_navigation(actors_t *a,const uint8_t *data,size_t size,const world_t *world,const actor_def_t *defs) {
    if (size<8 || memcmp(data,"NAV1",4)) return false;
    unsigned count=nav_u16(data+4), textures=nav_u16(data+6);
    if (count>(unsigned)a->count || (textures && textures!=(unsigned)world->texture_count) || size<8+4u*textures) return false;
    a->contact_penalties=textures ? data+8 : NULL;
    for(unsigned i=0;i<textures;++i) {
        float penalty=motion_value(data+8+4*i);
        if (!isfinite(penalty) || penalty<0) return false;
    }
    size_t pos=8+4u*textures;
    // Store the descriptors with the actor list. Cells and penalties refer
    // to the retained actors.bin payload, like pickup and rope definitions.
    walker_area_t *areas=(walker_area_t *)(a->list+a->count);
    for (unsigned i=0;i<count;++i) {
        if(size-pos<36) return false;
        const uint8_t *r=data+pos;
        unsigned actor=nav_u16(r);
        walker_area_t *g=&areas[i];
        g->plane=nav_u16(r+2);g->width=nav_u16(r+4);g->height=nav_u16(r+6);
        g->cell_x=nav_u16(r+8);g->cell_z=nav_u16(r+10);
        g->origin_x=motion_value(r+12);g->origin_z=motion_value(r+16);
        g->step_x=motion_value(r+20);g->step_z=motion_value(r+24);
        g->retreat_min=motion_value(r+28);g->retreat_max=motion_value(r+32);
        const size_t bytes=((g->width+1u)/2u)*(size_t)g->height;
        pos+=36;
        if(actor>=(unsigned)a->count || a->list[actor].area || defs[actor].kind!=ACTOR_WALKER || !(defs[actor].flags&ACTOR_SCARED) || g->plane>7 ||
           g->cell_x>=g->width || g->cell_z>=g->height || bytes>size-pos ||
           !isfinite(g->origin_x) || !isfinite(g->origin_z) ||
           !isfinite(g->step_x) || !isfinite(g->step_z) || g->step_x<=0 || g->step_z<=0 ||
           !isfinite(g->retreat_min) || !isfinite(g->retreat_max) || g->retreat_min<0 || g->retreat_max<g->retreat_min)
            return false;
        g->cells=data+pos;pos+=bytes;
        a->list[actor].area=g;
    }
    for (int i=0;i<a->count;++i)
        if ((defs[i].flags&ACTOR_CONTACT_PENALTY) && (!textures || defs[i].kind!=ACTOR_WALKER)) return false;
    return pos==size;
}

bool actors_init(actors_t *a, const uint8_t *data, int size, const world_t *level) {
    memset(a, 0, sizeof *a);
    if (!data || size < 16) return false;
    const bool extended=!memcmp(data,"MR64AC06",8);
    if (!extended && memcmp(data,"MR64AC05",8)) return false;
    a->count = data[8] << 8 | data[9];
    a->pickup_count = data[10] << 8 | data[11];
    a->rope_count = data[12] << 8 | data[13];
    const size_t pickups_at = 16 + sizeof(actor_def_t) * (size_t)a->count;
    const size_t ropes_at = pickups_at + sizeof(pickup_def_t) * (size_t)a->pickup_count;
    const size_t rope_stride=extended ? 48 : sizeof(level_rope_t);
    const size_t motion_at=ropes_at + rope_stride * (size_t)a->rope_count;
    if (motion_at>(size_t)size || data[14]>1 || data[15]>1) return false;
    if (data[15]) {
        if ((size_t)size < motion_at + 20u*(size_t)a->count) return false;
        a->initial_motion=data+motion_at;
        for (int i=0;i<5*a->count;++i)
            if (!isfinite(motion_value(a->initial_motion+4*i))) return false;
    }
    const size_t navigation_at=motion_at+(data[15] ? 20u*(size_t)a->count : 0);
    if (!data[14] && (size_t)size!=navigation_at) return false;
    const size_t actor_slots=(size_t)(a->count ? a->count : 1);
    size_t descriptors=0;
    if (data[14]) {
        if ((size_t)size-navigation_at<8) return false;
        descriptors=nav_u16(data+navigation_at+4);
        if (descriptors>(unsigned)a->count) return false;
    }
    const actor_def_t *defs = (const actor_def_t *)(data + 16);
    a->pickups = (const pickup_def_t *)(data + pickups_at);
    if (extended) {
        a->rope_records=data+ropes_at;
        // Keep the room lookup with the immutable rope geometry for the stage lifetime.
        a->rope_room_capacity=level ? level->room_count : 0;
        if (a->rope_room_capacity<0) return false;
        a->owned_ropes=calloc(1,(size_t)(a->rope_count ? a->rope_count : 1)*sizeof(level_rope_t)+
                                  (size_t)a->rope_room_capacity);
        if (!a->owned_ropes) return false;
        for (int i=0;i<a->rope_count;++i)
            memcpy(&a->owned_ropes[i],a->rope_records+48*i,sizeof(level_rope_t));
        a->ropes=a->owned_ropes;
    } else a->ropes = (const level_rope_t *)(data + ropes_at);
    a->taken = calloc((size_t)(a->pickup_count ? a->pickup_count : 1), sizeof(bool));
    for (int i = 0; i < a->pickup_count; ++i) a->treasure_total += (a->pickups[i].flags & PICKUP_TEMPLATE) ? 0 : (a->pickups[i].flags & PICKUP_TREASURE);
    a->list = calloc(1,actor_slots*sizeof(actor_t)+descriptors*sizeof(walker_area_t));
    if(!a->list || !a->taken || (data[14] && !load_navigation(a,data+navigation_at,(size_t)size-navigation_at,level,defs))) {
        free(a->taken);free(a->list);free(a->owned_ropes);memset(a,0,sizeof *a);return false;
    }
    for (int i = 0; i < a->count; ++i) {
        actor_t *x = &a->list[i];
        x->def = &defs[i];
    }
    actors_reset(a, level);
    return true;
}

void actors_reset(actors_t *a, const world_t *level) {
    a->treasure = 0;
    a->enemies=(enemy_counts_t){.known=true};
    memset(a->taken, 0, (size_t)a->pickup_count * sizeof(bool));
    for (int i = 0; i < a->count; ++i) {
        actor_t *x = &a->list[i];
        const actor_def_t *def = x->def;
        const walker_area_t *area=x->area;
        memset(x, 0, sizeof *x);
        x->area=area;
        x->plan.random=1;
        x->def = def;
        memcpy(x->p, def->pos, sizeof x->p);
        if (a->initial_motion) {
            const uint8_t *v=a->initial_motion+20*i;
            for (int k=0;k<3;++k) x->v[k]=motion_value(v+4*k);
            x->pitch_rate=motion_value(v+12);
            x->yaw_rate=motion_value(v+16);
        }
        x->yaw = def->yaw;
        x->health = def->health;
        x->room = def->room >= 0 ? def->room : world_locate(level, -1, x->p);
        x->alive = !(def->flags & ACTOR_TEMPLATE);
        x->generation = x->alive ? 1 : 0;
        if (x->alive && !(def->flags&ACTOR_NOT_ENEMY)) ++a->enemies.total;
        if (x->alive && (def->flags & ACTOR_FINITE_LIFE)) x->death_remaining=def->death_lifetime;
    }
}

void actors_spawn(actors_t *a,int slot,const world_t *world,const float p[3],const float v[3],const float rotation[3],const float angular[3]) {
    actor_t *x=&a->list[slot];
    const actor_def_t *def=x->def;
    const uint32_t generation=x->generation+1;
    if (!(def->flags&ACTOR_NOT_ENEMY)) ++a->enemies.total;
    const walker_area_t *area=x->area;
    memset(x,0,sizeof *x);
    x->area=area;x->plan.random=1;
    x->def=def; x->generation=generation; x->alive=true; x->health=def->health; x->yaw=rotation[1];
    x->pitch=rotation[0]; x->pitch_rate=angular[0]; x->yaw_rate=angular[1];
    memcpy(x->p,p,sizeof x->p); memcpy(x->v,v,sizeof x->v);
    if (def->kind==ACTOR_TIMED || (def->flags & ACTOR_FINITE_LIFE)) x->death_remaining=def->death_lifetime;
    x->room=world_locate(world,def->room,p);
    for (int i=0;i<a->pickup_count;++i) if (a->pickups[i].event==def->event) a->taken[i]=false;
}

void actors_wake(void *ctx, int event_object) {
    actors_t *a = ctx;
    for (int i = 0; i < a->count; ++i)
        if (a->list[i].def->event == event_object) a->list[i].awake = true;
}

typedef struct {
    float push[3], n_sum[3];
    float radius,penalty;
    const uint8_t *rates;
    unsigned textures;
    int contacts;
    bool ground;
} push_t;

static void push_touch(void *ctx, const float n[3], float dist) {
    push_t *p = ctx;
    const float depth = p->radius - dist;
    if (depth <= 0) return;
    for (int i = 0; i < 3; ++i) p->push[i] += n[i] * depth, p->n_sum[i] += n[i];
    p->contacts++;
    if(p->rates && world_contact_texture<p->textures)
        p->penalty=fmaxf(p->penalty,motion_value(p->rates+4*world_contact_texture));
    if (n[1] > 0.5f) p->ground = true;
}

// Moves the actor's sphere by v * dt and pushes it out of the world,
// removing velocity into what it touched.
static float move(actor_t *x, const world_t *level, float dt,const uint8_t *rates) {
    float next[3];
    for (int i = 0; i < 3; ++i) next[i] = x->p[i] + x->v[i] * dt;
    push_t p = {.radius = x->def->radius,.rates=rates,.textures=level->texture_count};
    if (x->def->physics & (ACTOR_ENV_COLLIDE|ACTOR_BODY_COLLIDE))
        scene_query_parts(level,x->room,next,x->def->radius,
                          x->def->physics & ACTOR_ENV_COLLIDE,x->def->physics & ACTOR_BODY_COLLIDE,push_touch,&p);
    if (p.contacts) {
        const float scale = 1.0f / (float)p.contacts;
        for (int i = 0; i < 3; ++i) next[i] += p.push[i] * scale;
        const float len = sqrtf(dot3(p.n_sum, p.n_sum));
        if (len > 1e-6f) {
            float n[3];
            for (int i = 0; i < 3; ++i) n[i] = p.n_sum[i] / len;
            const float into = dot3(x->v, n);
            if (into < 0) for (int i = 0; i < 3; ++i) x->v[i] -= into * n[i] * (1 + (x->def->kind==ACTOR_MOVABLE ? x->def->bounce : 0));
        }
    }
    x->health-=p.penalty;
    x->grounded = p.ground;
    memcpy(x->p, next, sizeof next);
    x->room = world_locate(level, x->room, x->p);
    return p.penalty;
}

// Passive bodies use the same ten integration substeps and physical force
// model as Max. Controller steering remains separate from corpse motion.
static float wrap(float a);
#define PASSIVE_PLANES 24
// Closest feasible velocity for the small convex set of contact planes.
// Enumerating up to three active constraints avoids order-dependent corners.
typedef struct {
    float normal[PASSIVE_PLANES][3];
    int count;
    float repulsion[3], friction_normal[3];
    float radius, support;
    uint16_t texture;
} passive_contacts_t;
static void passive_touch(void *ctx,const float n[3],float distance) {
    passive_contacts_t *c=ctx;
    if (distance>c->radius) return;
    for (int i=0;i<c->count;++i)
        if (dot3(c->normal[i],n)>.99999f) return;
    if (c->count>=PASSIVE_PLANES) return;
    memcpy(c->normal[c->count++],n,3*sizeof(float));
    const float penetration=fmaxf(0,.8f*c->radius-distance);
    for (int k=0;k<3;++k) c->repulsion[k]+=n[k]*(2500*penetration);
    if (n[1]>c->support) { c->texture=world_contact_texture; c->support=n[1]; memcpy(c->friction_normal,n,3*sizeof(float)); }
}
static bool feasible(const passive_contacts_t *c,const float v[3]) {
    for (int i=0;i<c->count;++i) if (dot3(c->normal[i],v)<-1e-5f) return false;
    return true;
}
static void consider(const passive_contacts_t *c,const float wanted[3],const float candidate[3],float best[3],float *error) {
    if (!feasible(c,candidate)) return;
    float d[3]; for (int k=0;k<3;++k) d[k]=candidate[k]-wanted[k];
    const float e=dot3(d,d);
    if (e<*error) { *error=e; memcpy(best,candidate,3*sizeof(float)); }
}
static void project_velocity(const passive_contacts_t *c,const float wanted[3],float out[3]) {
    memcpy(out,wanted,3*sizeof(float));
    if (feasible(c,wanted)) return;
    float error=dot3(wanted,wanted); memset(out,0,3*sizeof(float));
    for (int i=0;i<c->count;++i) {
        const float *a=c->normal[i]; float v[3]; const float d=dot3(a,wanted);
        for (int k=0;k<3;++k) v[k]=wanted[k]-d*a[k];
        consider(c,wanted,v,out,&error);
        for (int j=i+1;j<c->count;++j) {
            const float *b=c->normal[j],ab=dot3(a,b),det=1-ab*ab;
            if (det<1e-8f) continue;
            const float db=dot3(b,wanted),u=(d-ab*db)/det,w=(db-ab*d)/det;
            for (int k=0;k<3;++k) v[k]=wanted[k]-u*a[k]-w*b[k];
            consider(c,wanted,v,out,&error);
        }
    }
    // Three independent planes through zero intersect at zero, already a candidate.
}
static void cap_velocity(float v[3],float cap) {
    const float speed=sqrtf(dot3(v,v));
    if (speed>cap && speed>0) for (int k=0;k<3;++k) v[k]*=cap/speed;
}
static void passive_step(actor_t *x,const world_t *world,float step,scene_empty_region_t *cache,int owner,float lift,const float *impulse,passive_contacts_t *contacts,bool reuse);
void actors_passive_step(actor_t *x,const world_t *world,float step) {
    actors_passive_step_cached(x,world,step,NULL);
}
void actors_passive_step_cached(actor_t *x,const world_t *world,float step,scene_empty_region_t *cache) {
    passive_contacts_t contacts;
    passive_step(x,world,step,cache,-1,0,NULL,&contacts,false);
}
void actors_bubble_step(actor_t *actor,const world_t *world,float dt,scene_empty_region_t *cache,
                       float lift,const float impulse[3]) {
    passive_contacts_t contacts;
    passive_step(actor,world,dt,cache,-1,lift,impulse,&contacts,false);
}
static void passive_step(actor_t *x,const world_t *world,float step,scene_empty_region_t *cache,int owner,float lift,const float *impulse,passive_contacts_t *contacts,bool reuse) {
    const float cap=50*x->def->radius;
    for (int k=0;k<3;++k) { x->v[k]+=x->bounce_impulse[k]; x->bounce_impulse[k]=0; }
    cap_velocity(x->v,cap);
    const float speed=sqrtf(dot3(x->v,x->v));
    const float gravity=x->def->kind!=ACTOR_FLYER && (x->def->physics & ACTOR_GRAVITY_ON) ?
                        ACTOR_GRAVITY*x->def->gravity_factor : 0;
    float passive[3]={0,lift-gravity,0};
    if ((x->def->kind==ACTOR_MOVABLE || x->def->kind==ACTOR_COBRA) && world && x->room>=0 && x->room<world->room_count) {
        if (world->rooms[x->room].zone_count) {
            const level_zone_t *zones=world_zones(world,x->room);
            for (unsigned z=0;z<world->rooms[x->room].zone_count;++z) {
                bool inside=true;
                for (int k=0;k<3;++k) inside &= x->p[k]>=zones[z].min[k] && x->p[k]<=zones[z].max[k];
                if (!inside) continue;
                if (world->zone_enabled && !world->zone_enabled(world->zone_enabled_ctx,x->room,z)) continue;
                const float *d=zones[z].direction;
                const float weight=world->zone_weight ? world->zone_weight(world->zone_enabled_ctx,x->room,z,x->p) : 1;
                if (zones[z].effect==ZONE_ACCELERATION) {
                    for(int k=0;k<3;++k)passive[k]+=d[k]*weight;
                } else {
                    velocity_field_add(passive, &zones[z], x->v, weight);
                }
            }
        }
        if(world->zone_acceleration){float acceleration[3]={0};
            world->zone_acceleration(world->zone_acceleration_ctx,x->p,acceleration);
            for(int k=0;k<3;++k)passive[k]+=acceleration[k];}
    }
    if (x->def->kind==ACTOR_COBRA) {
        float offset[3];
        for (int k=0;k<3;++k) offset[k]=x->def->pos[k]-x->p[k];
        // Native cobra controller at 00480234 restores its horizontal anchor.
        if (dot3(offset,offset)>.2f) {
            passive[0]+=offset[0]*x->def->force;
            passive[2]+=offset[2]*x->def->force;
        }
    }
    if (speed>0) {
        const float drag=7.04f*x->def->air_factor/x->def->mass*fminf(speed*speed,39.0625f);
        for (int k=0;k<3;++k) passive[k]-=x->v[k]/speed*drag;
    }
    const unsigned collision=x->def->physics & (ACTOR_ENV_COLLIDE|ACTOR_BODY_COLLIDE);
    if (collision && !reuse) {
        *contacts=(passive_contacts_t){.radius=x->def->radius,.texture=LEVEL_NO_TEXTURE};
        scene_query_parts_excluding(world,x->room,x->p,x->def->radius,
            collision&ACTOR_ENV_COLLIDE,collision&ACTOR_BODY_COLLIDE,passive_touch,contacts,cache,owner);
    }
    const bool touching=collision && contacts->count;
    const bool frictionless=touching && x->def->kind==ACTOR_MOVABLE && world && world->frictionless &&
        contacts->texture<world->texture_count &&
        (world->frictionless[contacts->texture/8] & (1u << (contacts->texture%8)));
    const float kinetic=frictionless ? 0 : .5f;
    const float friction=kinetic*x->def->surface_friction*fmaxf(0,-dot3(x->friction_normal,passive));
    float before[3],wanted[3];
    for (int k=0;k<3;++k) {
        before[k]=x->v[k]+x->repulsion[k]*step;
        const float loss=speed>0 ? x->v[k]/speed*fminf(friction,speed/step) : 0;
        wanted[k]=before[k]+(passive[k]-loss)*step;
        if (impulse) wanted[k]+=impulse[k];
    }
    cap_velocity(wanted,cap);
    if (touching) {
        float projected[3]; project_velocity(contacts,wanted,projected);
        float blocked[3]; for (int k=0;k<3;++k) blocked[k]=projected[k]-wanted[k];
        const float amount=sqrtf(dot3(blocked,blocked));
        if (amount>.1f && x->def->bounce>0) {
            for (int k=0;k<3;++k) blocked[k]/=amount;
            const float into=dot3(before,blocked);
            if (into<0) for (int k=0;k<3;++k) x->bounce_impulse[k]=-into*x->def->bounce*blocked[k];
        }
        memcpy(wanted,projected,sizeof wanted);
        memcpy(x->repulsion,contacts->repulsion,sizeof x->repulsion);
        memcpy(x->friction_normal,contacts->friction_normal,sizeof x->friction_normal);
        x->grounded=contacts->support>.5f;
    } else {
        memset(x->repulsion,0,sizeof x->repulsion);
        memset(x->friction_normal,0,sizeof x->friction_normal);
        x->grounded=false;
    }
    for (int k=0;k<3;++k) { x->p[k]+=wanted[k]*step; x->v[k]=wanted[k]; }
    x->room=world_locate(world,x->room,x->p);
    x->pitch_rate=fmaxf(-(float)M_PI,fminf((float)M_PI,x->pitch_rate));
    x->yaw_rate=fmaxf(-(float)M_PI,fminf((float)M_PI,x->yaw_rate));
    x->pitch=fmaxf(-(float)M_PI/2,fminf((float)M_PI/2,x->pitch+x->pitch_rate*step));
    x->yaw=wrap(x->yaw+x->yaw_rate*step);
}
static void free_motion(actor_t *x,const world_t *world,const events_t *events,float dt) {
    const int event=x->def->event;
    const int owner=events && event>=0 && event<events->object_count ? events->objects[event].instance : -1;
    const bool bump = world->movable_bumper_at && x->def->kind==ACTOR_MOVABLE &&
                      (x->def->physics & ACTOR_BODY_COLLIDE);
    // Scene geometry and the excluded owner are fixed during this actor's ten substeps.
    passive_contacts_t contacts;
    float point[3];
    int room=-1;
    for (int n=0;n<10;++n) {
        const bool reuse=n && room==x->room && !memcmp(point,x->p,sizeof point);
        room=x->room;
        memcpy(point,x->p,sizeof point);
        passive_step(x,world,dt/10,NULL,owner,0,NULL,&contacts,reuse);
        if (bump) world->movable_bumper_at(world->bumper_ctx,x->p,x->v,x->def->radius,dt,event);
    }
}

// Exchange momentum along the contact normal. The bias relieves existing
// overlap through the normal movement solvers, so both bodies still hit walls.
static void push_movable(actor_t *actor, player_t *player, float dt) {
    float normal[3], relative[3];
    for (int k = 0; k < 3; ++k) {
        normal[k] = actor->p[k] - player->p[k];
        relative[k] = player->v[k] - actor->v[k];
    }
    float distance2 = dot3(normal, normal);
    float reach = actor->def->radius + PLAYER_RADIUS;
    if (distance2 >= reach * reach || distance2 < 1e-12f || dt <= 0) return;
    float distance = sqrtf(distance2);
    for (int k = 0; k < 3; ++k) normal[k] /= distance;
    float closing = dot3(relative, normal);
    float correction = fmaxf(0, reach - distance - .0127f) * .25f / dt;
    float impulse = fmaxf(0, closing + correction) / (1 / PLAYER_MASS + 1 / actor->def->mass);
    for (int k = 0; k < 3; ++k) {
        actor->v[k] += normal[k] * impulse / actor->def->mass;
        player->v[k] -= normal[k] * impulse / PLAYER_MASS;
    }
}

static float wrap(float a) {
    while (a > (float)M_PI) a -= 2 * (float)M_PI;
    while (a < -(float)M_PI) a += 2 * (float)M_PI;
    return a;
}

// Max's strike in phase 1 hits an actor in the window in front of him once.
static bool strike_motion(actor_t *x,const player_t *pl,float impulse[3]) {
    if (pl->attack_phase != 1 || x->hit_serial == pl->attack_serial) return false;
    const float fx = sinf(pl->yaw), fz = -cosf(pl->yaw);
    const float dx = x->p[0] - pl->p[0], dy = x->p[1] - pl->p[1], dz = x->p[2] - pl->p[2];
    const float ahead = dx * fx + dz * fz, across = fabsf(dx * cosf(pl->yaw) + dz * sinf(pl->yaw));
    const float margin = x->def->radius * 0.5f;
    if (ahead < STRIKE_NEAR || ahead > STRIKE_FAR + margin || across > STRIKE_SIDE + margin ||
        dy < STRIKE_LOW || dy > STRIKE_HIGH + margin)
        return false;
    x->hit_serial = pl->attack_serial;
    const float dv = fminf(HIT_IMPULSE / x->def->mass, 9.0f);
    x->v[0] += fx * dv, x->v[2] += fz * dv, x->v[1] += 0.5f;
    if (impulse) { impulse[0]=fx*dv*x->def->mass;impulse[1]=.5f*x->def->mass;impulse[2]=fz*dv*x->def->mass; }
    return true;
}
void actors_strike_movable(actor_t *x,const player_t *pl) {
    if (x->def->physics&ACTOR_PUNCHABLE) (void)strike_motion(x,pl,NULL);
}
static void apply_hit_damage(actor_t *actor,events_t *events,float amount) {
    actor->health-=amount;
    const int object=actor->def->event;
    if (amount>0 && events && object>=0 && object<events->object_count && events->objects[object].kind==EV_DAMAGEABLE_ACTOR)
        events_fire(events,object,EV_TRIGGER,false);
}
static bool strike(actors_t *actors,int slot,player_t *pl) {
    actor_t *x=&actors->list[slot];float impulse[3];
    if (!strike_motion(x,pl,impulse)) return false;
    const combat_def_t fallback={.flags=COMBAT_HURT_BY_MONTE,.back=1,.mode1_frame=-1};
    const combat_def_t *d=actors->combat ? &actors->combat[slot] : &fallback;
    if (!(d->flags&COMBAT_HURT_BY_MONTE)) return false;
    // Land recovery absorbs additional blows without restarting its clip.
    if (x->hit_active && !(d->flags&COMBAT_DELAYED)) {
        if (actors->audit_write) actors->audit_write("MR64HI %lu %d %lu %lu %.9g\n",(unsigned long)actors->audit_tick,slot,(unsigned long)x->hit_serial,(unsigned long)x->hit_pulse,x->health);
        return false;
    }
    // The existing box/contact-point and impulse proxies remain approximate.
    // Apply the observed damage operator to the impulse this proxy delivers.
    float direction[3]={x->p[0]-pl->p[0],x->p[1]-pl->p[1]-.5f,x->p[2]-pl->p[2]};
    const float distance=sqrtf(dot3(direction,direction));
    if (distance>1e-6f) for (int k=0;k<3;++k) direction[k]/=distance;
    const float forward[3]={sinf(x->yaw),0,-cosf(x->yaw)};
    const float amount=x->def->kind==ACTOR_FLYER ? combat_air_damage(direction,forward,impulse) :
        combat_land_damage(direction,forward,impulse,d->side,d->back);
    const bool deferred=(d->flags&COMBAT_DELAYED) && actors->hit_complete;
    if (deferred) x->pending_damage=amount;
    else apply_hit_damage(x,actors->events,amount);
    // The native punch state takes damage without leaving its attack when
    // STUN_WHILE_PUNCHING is false and the target remains within reach.
    // The current controller's attack cooldown includes its wait between bites;
    // a separate authored lurk timer must not be mistaken for a punch.
    float target[3];for(int k=0;k<3;++k)target[k]=pl->p[k]-x->p[k];
    const bool punching=x->def->kind==ACTOR_WALKER && x->stun<=0 &&
        x->cooldown>0 && x->cooldown<=BITE_COOLDOWN &&
        dot3(target,target)<=x->def->reach*x->def->reach;
    const bool recover=!punching || (d->flags&COMBAT_STUN_WHILE_PUNCHING);
    x->hit_active=actors->hit_complete && ((d->flags&COMBAT_DELAYED) || (recover && (d->flags&COMBAT_RECOVERY)));
    ++x->hit_pulse;
    if (!actors->combat && !x->hit_active) x->stun=HIT_STUN; // isolated unbound controller fixtures
    x->awake=true;
    if (actors->audit_write) {
        actors->audit_write("MR64HR %lu %d %lu %lu %u %u %.9g %.9g %.9g",(unsigned long)actors->audit_tick,slot,
            (unsigned long)x->hit_serial,(unsigned long)x->hit_pulse,x->def->kind,x->hit_active,x->health,amount,x->pending_damage);
        for (int k=0;k<3;++k) actors->audit_write(" %.9g",direction[k]);
        for (int k=0;k<3;++k) actors->audit_write(" %.9g",forward[k]);
        for (int k=0;k<3;++k) actors->audit_write(" %.9g",impulse[k]);
        actors->audit_write(" %.9g %.9g\n",d->side,d->back);
    }
    return !deferred;
}

// For finite flyers the stored lifetime is a birth clock. A strike or
// OBJECT/DIE must never restart it as a combat death delay.
static float death_delay(const actor_def_t *def) {
    if (def->kind==ACTOR_FLYER && (def->flags & ACTOR_FINITE_LIFE)) return 0;
    return def->death_lifetime;
}

static void begin_death(actors_t *a,actor_t *x,events_t *events,float dt) {
    if (!(x->def->flags&ACTOR_NOT_ENEMY)) ++a->enemies.killed;
    x->alive=false;x->hit_active=false;x->pending_damage=0;
    if (events) events_fire(events,x->def->event,EV_PREDEATH,false);
    x->death_elapsed=dt;
    x->death_remaining=fmaxf(0,death_delay(x->def)-dt);
    if (events && x->death_remaining<=0) events_fire(events,x->def->event,EV_DEATH,true);
}

static void scripted_death(void *ctx,int event) {
    actors_t *a=ctx;
    for (int i=0;i<a->count;++i) {
        actor_t *x=&a->list[i];
        if (x->def->event==event && x->alive && a->events->enabled[event] && death_delay(x->def)>0) {
            // OBJECT/DIE runs authored body shrink/lifetime actions. It
            // does not kill the controller or apply combat damage.
            x->death_elapsed=0;
            x->death_remaining=x->def->death_lifetime;
        }
    }
}

void actors_bind_events(actors_t *a,events_t *events) {
    a->events=events;
    events->wake=actors_wake;events->wake_ctx=a;
    events->die=scripted_death;events->die_ctx=a;
}

static int rope_event(const actors_t *a,int rope) {
    int16_t event;memcpy(&event,a->rope_records+48*rope+36,2);return event;
}
static bool sample_rope(void *ctx,int rope,float fraction,float dt,rope_sample_t *out) {
    const actors_t *a=ctx;
    if (rope<0 || rope>=a->rope_count || !isfinite(fraction) || fraction<0 || fraction>1) return false;
    const int event=rope_event(a,rope);
    for (int parent=event;parent>=0;parent=a->events->objects[parent].parent)
        if (parent>=a->events->object_count || !a->events->enabled[parent]) return false;
    const uint8_t *record=a->rope_records+48*rope;
    uint16_t flags;memcpy(&flags,record+38,2);
    *out=(rope_sample_t){.line=a->ropes[rope],.flags=flags};
    memcpy(&out->across_damping,record+40,4);memcpy(&out->along_damping,record+44,4);
    const int parent=a->events->objects[event].parent;
    if (parent<0) return true;
    const int instance=a->events->objects[parent].instance;
    if (instance<0 || !a->rope_world->bodies || instance>=a->rope_world->bodies->count) return false;
    const body_t *body=&a->rope_world->bodies->list[instance];
    const float scale=body->scale>1e-6f ? body->scale : 1;
    float *ends[2]={out->line.a,out->line.b};
    for (int end=0;end<2;++end) {
        float local[3];memcpy(local,ends[end],sizeof local);
        for (int k=0;k<3;++k) {
            float before=body->before.t[k],now=body->now.t[k];
            for (int j=0;j<3;++j) {
                before+=body->before.r[3*k+j]/scale*local[j];
                now+=body->now.r[3*k+j]/scale*local[j];
            }
            ends[end][k]=before+(now-before)*fraction;
            if (dt>0) out->velocity[k]+=.5f*(now-before)/dt;
        }
    }
    return true;
}
static void transition_rope(void *ctx,int rope,bool attached) {
    actors_t *a=ctx;
    if (rope<0 || rope>=a->rope_count) return;
    const int event=rope_event(a,rope);
    a->events->inside[event]=attached;
    events_fire(a->events,event,attached ? EV_ENTER : EV_EXIT,false);
}
bool actors_bind_ropes(actors_t *a,world_t *world) {
    world->rope_ctx=NULL;world->rope_sample=NULL;world->rope_transition=NULL;world->rope_kinds=NULL;
    if (!a->rope_records) return true;
    if (!a->events) return false;
    for (int i=0;i<a->rope_count;++i) {
        const uint8_t *record=a->rope_records+48*i;
        const int event=rope_event(a,i);uint16_t flags;memcpy(&flags,record+38,2);
        float across,along;memcpy(&across,record+40,4);memcpy(&along,record+44,4);
        const level_rope_t *r=&a->ropes[i];
        if (event<0 || event>=a->events->object_count || (flags&~3u) ||
            r->room<0 || r->room>=world->room_count || !isfinite(across) || !isfinite(along) || across<0 || along<0 ||
            !isfinite(r->capture) || !isfinite(r->orbit) || r->capture<=0 || r->orbit<=0) return false;
        float length=0;
        for (int k=0;k<3;++k) {
            if (!isfinite(r->a[k]) || !isfinite(r->b[k])) return false;
            const float d=r->b[k]-r->a[k];length+=d*d;
        }
        if (length<1e-12f) return false;
        const int parent=a->events->objects[event].parent;
        if (parent>=event || (parent>=0 && a->events->objects[parent].instance<0)) return false;
    }
    if (world->room_count>0 && world->room_count<=a->rope_room_capacity) {
        uint8_t *kinds=(uint8_t *)(a->owned_ropes+(a->rope_count ? a->rope_count : 1));
        memset(kinds,0,(size_t)world->room_count);
        for (int i=0;i<a->rope_count;++i) {
            uint16_t flags;memcpy(&flags,a->rope_records+48*i+38,2);
            const uint8_t kind=flags&ROPE_VERTICAL ? ROPE_CATCH_VERTICAL : ROPE_CATCH_HORIZONTAL;
            const int owner=a->ropes[i].room;
            kinds[owner]|=kind;
            for (int room=0;room<world->room_count;++room)
                for (int side=0;side<6;++side)
                    if (world->rooms[room].links[side]==owner) { kinds[room]|=kind;break; }
        }
        world->rope_kinds=kinds;
    }
    a->rope_world=world;world->rope_ctx=a;world->rope_sample=sample_rope;world->rope_transition=transition_rope;
    return true;
}

static void flyer(actor_t *x, player_t *pl, float dt, float dist, const float to[3], float clock) {
    // Circle Max at about ORBIT units (the traced eagles hover 1 to 3 units
    // away and pass in front of him), swooping in every few seconds.
    const float phase = clock * ORBIT_RATE;
    const float swoop = fmodf(clock + x->def->pos[0], SWOOP_PERIOD) < SWOOP_TIME ? 0.6f : ORBIT;
    float goal[3] = {to[0] + cosf(phase + x->def->pos[2]) * swoop, to[1], to[2] + sinf(phase + x->def->pos[2]) * swoop};
    const float gd = sqrtf(dot3(goal, goal));
    float desired[3] = {0, 0, 0};
    if (x->stun <= 0 && !x->hit_active && gd > 1e-4f)
        for (int i = 0; i < 3; ++i) desired[i] = goal[i] / gd * fminf(x->def->speed, gd * 2.0f);
    if (x->cooldown > BITE_COOLDOWN * 0.5f)   // pull away after a bite
        for (int i = 0; i < 3; ++i) desired[i] = -to[i] / fmaxf(dist, 1e-3f) * x->def->speed;
    float acc[3];
    for (int i = 0; i < 3; ++i) acc[i] = (desired[i] - x->v[i]) * FLYER_STEER;
    const float limit = x->def->force / x->def->mass, len = sqrtf(dot3(acc, acc));
    if (len > limit) for (int i = 0; i < 3; ++i) acc[i] *= limit / len;
    for (int i = 0; i < 3; ++i) x->v[i] += acc[i] * dt;
    x->yaw = atan2f(x->v[0], -x->v[2]);
    (void)pl;
}

// Navigation approximation: keep self-propelled grounded motion on nearby
// support. No position clamp; airborne motion and strike recoil remain physical.
static bool walk_support(const actor_t *x,const world_t *world,float vx,float vz,float dt) {
    const float speed=sqrtf(vx*vx+vz*vz);
    if (speed<1e-6f) return true;
    const float acceleration=x->def->force/x->def->mass;
    const float current=sqrtf(x->v[0]*x->v[0]+x->v[2]*x->v[2]);
    const float ahead=x->def->radius+speed*dt+(acceleration>0 ? current*current/(2*acceleration) : 0);
    float foot[3]={x->p[0]+vx/speed*ahead,x->p[1]-x->def->radius,x->p[2]+vz/speed*ahead};
    // A single ray can land in the joint between two supporting decks.
    // Check the leading edge of the same footprint before braking.
    for (int sample=0;sample<2;++sample) {
        if (scene_support(world,x->room,foot,x->def->radius*.5f,x->def->radius*2,
                          x->def->physics&ACTOR_ENV_COLLIDE,x->def->physics&ACTOR_BODY_COLLIDE)) return true;
        foot[0]+=vx/speed*x->def->radius;
        foot[2]+=vz/speed*x->def->radius;
    }
    return false;
}

// A map row stores even X in the low nibble. The low three bits give
// clearance for AREA_PLANE; the high bit marks an obstructed cell.
static bool cell_walkable(const walker_area_t *area, float x, float z) {
    const float cx = area->cell_x + (x-area->origin_x)/area->step_x + .5f;
    const float cz = area->cell_z + (z-area->origin_z)/area->step_z + .5f;
    if (!(cx>=0 && cx<area->width && cz>=0 && cz<area->height)) return false;
    const unsigned column=(unsigned)cx, row=(unsigned)cz;
    const unsigned stride = (area->width+1)/2;
    const unsigned pair = area->cells[(unsigned)row*stride + (unsigned)column/2];
    const unsigned cell = (pair >> (4*(column&1))) & 15;
    return (cell&7) >= area->plane && !(cell&8);
}

static float walkable_distance(const actor_t *actor, float angle, float requested) {
    const walker_area_t *area = actor->area;
    const float dx = sinf(angle), dz = -cosf(angle);
    const float step = fminf(area->step_x, area->step_z);
    const unsigned limit = area->width + area->height;
    float distance = 0;
    for (unsigned i = 1; i <= limit && distance < requested; ++i) {
        const float next = step*i;
        if (!cell_walkable(area, actor->p[0]+next*dx, actor->p[2]+next*dz)) break;
        distance = next;
    }
    return fminf(requested, distance);
}

static unsigned walker_random(walker_plan_t *plan) {
    plan->random = plan->random*1103515245u + 12345u;
    return (plan->random >> 16) & 32767;
}

static void choose_retreat(actor_t *actor, const float to[3]) {
    walker_plan_t *plan = &actor->plan;
    float best = -1;
    // The original samples sixteen headings with requested lengths of 4–7.
    for (int i = 0; i < 16; ++i) {
        const float heading = actor->yaw + 6.2831853f*walker_random(plan)/32767.f;
        const float requested = 4.f + 3.f*walker_random(plan)/32767.f;
        const float length = walkable_distance(actor, heading, requested);
        if (length < actor->def->radius+.3f) continue;
        const float dx = sinf(heading)*length, dz = -cosf(heading)*length;
        if (dx*to[0] + dz*to[2] > 0) continue;
        const float separation = hypotf(dx-to[0], dz-to[2]);
        if (separation > best) {
            best = separation;
            plan->target_x = actor->p[0]+dx;
            plan->target_z = actor->p[2]+dz;
            plan->valid = true;
        }
    }
    if (!plan->valid) plan->retreat = false;
}

static void choose_walking_goal(actor_t *actor) {
    walker_plan_t *plan = &actor->plan;
    const walker_area_t *area = actor->area;
    // Sample reachable destinations on the authored plane. This controller
    // supports direct paths; other walkers retain their existing steering.
    for (int i = 0; i < 200; ++i) {
        const int column = (int)(walker_random(plan)%area->width);
        const int row = (int)(walker_random(plan)%area->height);
        const float x = area->origin_x + area->step_x*(column-(int)area->cell_x);
        const float z = area->origin_z + area->step_z*(row-(int)area->cell_z);
        if (!cell_walkable(area,x,z)) continue;
        const float dx = x-actor->p[0], dz = z-actor->p[2];
        const float length = hypotf(dx,dz);
        if (length < 7.f*fminf(area->step_x,area->step_z)) continue;
        if (walkable_distance(actor,atan2f(dx,-dz),length)+.2f < length) continue;
        plan->target_x = x;
        plan->target_z = z;
        plan->valid = true;
        return;
    }
}

static float navigation_heading(actor_t *actor, const float to[3], float dt, float distance) {
    walker_plan_t *plan = &actor->plan;
    const walker_area_t *area = actor->area;
    const float range = hypotf(actor->p[0]-plan->target_x, actor->p[2]-plan->target_z);
    if (!plan->retreat && distance < actor->def->scared_retreat+actor->def->radius+PLAYER_RADIUS) {
        plan->retreat = true;
        plan->remaining = area->retreat_min+(area->retreat_max-area->retreat_min)*walker_random(plan)/32767.f;
        plan->valid = false;
    }
    if (plan->retreat) {
        plan->remaining -= dt;
        if (plan->remaining <= 0) {
            plan->retreat = false;
            plan->valid = false;
        }
    }
    if (range < .35f || (range < .8f && range > plan->last_range)) plan->valid = false;
    plan->last_range = range;
    if (!plan->valid && plan->retreat) choose_retreat(actor,to);
    if (!plan->valid) choose_walking_goal(actor);
    return plan->valid ? atan2f(plan->target_x-actor->p[0],actor->p[2]-plan->target_z) : actor->yaw;
}

static void walker(actor_t *x, const world_t *world, player_t *pl, float dt, float dist, const float to[3]) {
    x->v[1] -= ACTOR_GRAVITY * dt;
    if (x->stun > 0 || x->hit_active) return;
    const bool scared=x->def->flags & ACTOR_SCARED;
    const float direction=scared ? -1 : 1;
    const float want = x->area ? navigation_heading(x,to,dt,dist) : atan2f(direction*to[0], -direction*to[2]);
    const float turn = wrap(want - x->yaw), step = x->def->turn_rate * dt;
    x->yaw = wrap(x->yaw + fmaxf(-step, fminf(step, turn)));
    // Close in at the slower of the two limits (the rat lists walk 4.5, run 2.8).
    float speed = dist > 5.5f ? x->def->speed : fminf(x->def->walk_speed, x->def->speed);
    if (scared) speed=dist<x->def->scared_retreat ? x->def->speed : x->def->walk_speed;
    if ((!scared && dist < x->def->reach) || (scared && !x->area && dist>=x->def->attack_dist) || fabsf(turn)>1.2f) speed=0;
    if (x->area && walkable_distance(x,x->yaw,.3f)<.3f) speed=0;
    float tx = sinf(x->yaw) * speed, tz = -cosf(x->yaw) * speed;
    if (x->grounded && !walk_support(x,world,tx,tz,dt)) {
        // Retain the supported component closest to the desired direction.
        const bool along_x=walk_support(x,world,tx,0,dt),along_z=walk_support(x,world,0,tz,dt);
        if (along_x && (!along_z || fabsf(tx)>=fabsf(tz))) tz=0;
        else if (along_z) tx=0;
        else tx=tz=0;
    }
    const float limit = x->def->force / x->def->mass * dt;
    const float ex = tx - x->v[0], ez = tz - x->v[2], e = sqrtf(ex * ex + ez * ez);
    const float k = e > limit ? limit / e : 1;
    x->v[0] += ex * k, x->v[2] += ez * k;
    (void)pl;
}

void actors_pickup_position(const pickup_def_t *pickup,const events_t *events,float position[3]) {
    if (!events || pickup->event<0) {
        memcpy(position,pickup->pos,3*sizeof(float));
        return;
    }
    if ((pickup->flags&PICKUP_BODY_CENTER) && events->bodies) {
        int instance=events->objects[pickup->event].instance;
        if (instance>=0 && instance<events->bodies->count) {
            const body_t *body=&events->bodies->list[instance];
            xform_t frame=bodies_model_frame(body,&body->now);
            memcpy(position,frame.t,sizeof frame.t);
            return;
        }
    }
    events_position(events,pickup->event,position);
}

void actors_tick(actors_t *a, const world_t *level, player_t *pl, events_t *events, float dt) {
    for (int i = 0; i < a->pickup_count; ++i) {
        const pickup_def_t *k = &a->pickups[i];
        if (a->taken[i] || (events && k->event >= 0 && !events->enabled[k->event])) continue;
        float d[3], pos[3];
        actors_pickup_position(k,events,pos);
        for (int j = 0; j < 3; ++j) d[j] = pl->p[j] - pos[j];
        const float reach = k->radius + PLAYER_RADIUS;
        if (dot3(d, d) > reach * reach) continue;
        a->taken[i] = true;
        for (int actor=0;actor<a->count;++actor)
            if (a->list[actor].def->event==k->event && a->list[actor].def->kind==ACTOR_MOVABLE)
                a->list[actor].alive=false;
        a->treasure += k->flags & PICKUP_TREASURE;
        pl->health = fminf(1.0f, pl->health + k->health);
        if (events) {
            events_inventory_collect(events,k->event);
            events->points += (int)k->points;
            events_fire(events, k->event, EV_TRIGGER, true);
        }
    }
    for (int i = 0; i < a->count; ++i) {
        actor_t *x = &a->list[i];
        if (events && x->def->event>=0 && !events->enabled[x->def->event]) continue;
        if (!x->alive && x->death_remaining<=0) continue;
        bool seen = false;
        for (int k = 0; k < pl->seen_count; ++k) seen |= pl->seen[k] == x->room;
        if (!seen && events && level->bodies && x->def->event>=0) {
            const int instance=events->objects[x->def->event].instance;
            if (instance>=0 && instance<level->bodies->count) {
                const uint64_t also=level->bodies->list[instance].also;
                for(int k=0;k<pl->seen_count;++k)if(pl->seen[k]>=0 && pl->seen[k]<64)seen|=(also>>pl->seen[k])&1;
            }
        }
        // Like objects, actors only run while their room is seen (the JEFFER
        // rat stays home).
        if (!seen) continue;
        if (x->alive && x->death_remaining>0) {
            x->death_elapsed+=dt;
            x->death_remaining=fmaxf(0,x->death_remaining-dt);
            if (x->death_remaining<=0) {
                x->alive=false;
                if (events) events_fire(events,x->def->event,EV_DEATH,true);
                continue;
            }
        }
        if (x->alive && x->hit_active && a->hit_complete && a->hit_complete(a->hit_ctx,i,dt)) {
            const float amount=x->pending_damage;
            apply_hit_damage(x,events,amount);x->pending_damage=0;x->hit_active=false;
            if (a->audit_write) a->audit_write("MR64HD %lu %d %lu %.9g %.9g\n",(unsigned long)a->audit_tick,i,(unsigned long)x->hit_pulse,x->health,amount);
            if (x->health<=0) { begin_death(a,x,events,dt);free_motion(x,level,events,dt);continue; }
        }
        if (!x->alive) {
            free_motion(x,level,events,dt);
            x->death_elapsed+=dt;
            x->death_remaining=fmaxf(0,x->death_remaining-dt);
            if (x->death_remaining<=0 && events) events_fire(events,x->def->event,EV_DEATH,true);
            continue;
        }
        if (x->def->kind==ACTOR_COBRA) {
            float delta[3];
            for (int k=0;k<3;++k) delta[k]=pl->p[k]-x->p[k];
            float target=x->def->default_target_yaw;
            if (dot3(delta,delta)<=x->def->attack_dist*x->def->attack_dist &&
                delta[0]*delta[0]+delta[2]*delta[2]>1e-10f)
                target=atan2f(-delta[0],-delta[2]);
            const float turn=x->def->turn_rate*dt;
            x->yaw=wrap(x->yaw+fmaxf(-turn,fminf(turn,wrap(target-x->yaw))));
            free_motion(x,level,events,dt);
            if (events) x->health-=events_actor_damage(events,x->def->event,x->p)*dt;
            if (x->health<=0) begin_death(a,x,events,dt);
            continue;
        }
        if (x->def->kind==ACTOR_TIMED) continue;
        if (x->def->kind==ACTOR_MOVABLE) {
            actors_strike_movable(x,pl);
            if (x->def->physics & ACTOR_OTHER_COLLIDE) push_movable(x,pl,dt);
            free_motion(x,level,events,dt);
            continue;
        }
        float to[3];
        for (int k = 0; k < 3; ++k) to[k] = pl->p[k] - x->p[k];
        if (x->def->kind == ACTOR_FLYER) to[1] += 0.3f;
        const float dist = sqrtf(dot3(to, to));
        const bool asleep = (x->def->flags & ACTOR_ASLEEP) && !x->awake;
        if (!asleep && dist < x->def->attack_dist) x->awake = true;
        x->cooldown = fmaxf(0, x->cooldown - dt);
        x->stun = fmaxf(0, x->stun - dt);
        if (x->awake && !asleep) {
            x->clock += dt;
            if (x->def->kind == ACTOR_FLYER) flyer(x, pl, dt, dist, to, x->clock);
            else walker(x, level, pl, dt, dist, to);
        } else if (x->def->kind == ACTOR_WALKER) {
            x->v[0] = x->v[2] = 0;
            x->v[1] -= ACTOR_GRAVITY * dt;
        } else {
            continue;
        }
        const float health_before=x->health;
        if ((x->def->flags&ACTOR_CONTACT_PENALTY) && a->contact_penalties) {
            for (int step=0;step<10 && x->health>0;++step) {
                const float penalty=move(x,level,dt*.1f,x->hit_active ? NULL : a->contact_penalties);
                // The measured land hit-recovery threshold is half a health point.
                // During the hit pose, further contact still resolves the body.
                if (penalty>=.5f && a->hit_complete && a->combat && (a->combat[i].flags&COMBAT_RECOVERY)) {
                    ++x->hit_pulse;
                    x->hit_active=true;
                }
            }
        } else move(x,level,dt,NULL);
        const bool received_damage=strike(a,i,pl);
        // Bites and punches at Max.
        if (!asleep && !x->hit_active && x->stun <= 0 && x->cooldown <= 0 && dist < x->def->reach) {
            pl->health -= x->def->damage;
            x->cooldown = BITE_COOLDOWN;
            // After NUM_BITES_HI bites a walker lurks (backs off) for a while.
            if (x->def->bites > 0 && ++x->bitten >= (int)x->def->bites) {
                x->bitten = 0;
                x->cooldown = x->def->lurk;
                x->stun = x->def->lurk;
                for (int k = 0; k < 3; k += 2) x->v[k] = -to[k] / fmaxf(dist, 1e-3f) * x->def->walk_speed;
            }
        }
        // Check for death when a hit delivers health damage. Some authored
        // walkers start at zero and remain active until a hit or a script.
        if ((received_damage || x->health<health_before) && x->health <= 0) begin_death(a,x,events,dt);
    }
}

int actors_children_enabled(const events_t *events,int root) {
    int enabled=0;
    for (int i=root;i<events->object_count;++i) {
        int parent=i;
        while (parent>=0 && parent!=root) parent=events->objects[parent].parent;
        if (parent==root && events->enabled[i]) ++enabled;
    }
    return enabled;
}

void actors_audit_hits(actors_t *a,uint32_t tick,void (*write)(const char *,...)) { a->audit_tick=tick;a->audit_write=write; }
