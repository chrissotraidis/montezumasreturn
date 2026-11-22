#include "snapshot.h"
#include "particles.h"
#include <math.h>
#include <string.h>

typedef struct { uint8_t *data; size_t size, offset; int mode; bool good, swimming, inventory, swim_orientation, compact_paths, fall_view; } io_t;
static uint32_t number(io_t *io, uint32_t value, int bytes) {
    if (io->offset+(size_t)bytes>io->size) { io->good=false; return 0; }
    if (io->mode==0) {
        for (int i=0;i<bytes;++i) io->data[io->offset+i]=(uint8_t)(value>>(8*(bytes-1-i)));
    } else if (io->mode!=2) {
        value=0;
        for (int i=0;i<bytes;++i) value=value<<8 | io->data[io->offset+i];
    }
    io->offset+=(size_t)bytes;
    return value;
}
static float real(io_t *io, float value) {
    uint32_t bits; memcpy(&bits,&value,4); bits=number(io,bits,4); memcpy(&value,&bits,4);
    if (!isfinite(value)) io->good=false;
    return value;
}
static void reals(io_t *io,float *values,int count) {
    for (int i=0;i<count;++i) values[i]=real(io,values[i]);
}
static bool boolean(io_t *io,bool value) {
    const uint32_t result=number(io,value,1);
    if (result>1) io->good=false;
    return result!=0;
}

uint32_t snapshot_crc(const void *data,size_t size) {
    const uint8_t *p=data;
    uint32_t crc=0xffffffff;
    for (size_t i=0;i<size;++i) {
        crc^=p[i];
        for (int bit=0;bit<8;++bit) crc=(crc>>1)^(0xedb88320u & (0u-(crc&1)));
    }
    return ~crc;
}
static uint32_t record_crc(const uint8_t *data,size_t size) {
    // Header CRC covers every byte, treating its own four bytes as zero.
    uint32_t crc=0xffffffff;
    for (size_t i=0;i<size;++i) {
        crc^=i>=12 && i<16 ? 0 : data[i];
        for (int b=0;b<8;++b) crc=(crc>>1)^(0xedb88320u & (0u-(crc&1)));
    }
    return ~crc;
}
static void player_fields(io_t *io,snapshot_state_t *state) {
    player_t p=*state->player;
    reals(io,p.p,3); reals(io,p.v,3);
    p.yaw=real(io,p.yaw); p.yaw_rate=real(io,p.yaw_rate); p.pitch=real(io,p.pitch);
    p.jump_timer=real(io,p.jump_timer); p.jump_spent=boolean(io,p.jump_spent);
    p.room=(int16_t)number(io,(uint16_t)p.room,2); p.grounded=boolean(io,p.grounded);
    reals(io,p.ground_v,3);
    p.contact_count=(int)number(io,(uint32_t)p.contact_count,1);
    if (p.contact_count>PLAYER_MAX_CONTACTS) { io->good=false; return; }
    for (int i=0;i<PLAYER_MAX_CONTACTS;++i) {
        contact_t *c=&p.contacts[i];
        reals(io,c->n,3); c->depth=real(io,c->depth); reals(io,c->v,3);
        c->flags=(uint16_t)number(io,c->flags,2); c->texture=(uint16_t)number(io,c->texture,2);
    }
    p.seen_count=(int)number(io,(uint32_t)p.seen_count,1);
    if (p.seen_count>WORLD_MAX_VISIBLE) { io->good=false; return; }
    for (int i=0;i<WORLD_MAX_VISIBLE;++i) {
        p.seen[i]=(int16_t)number(io,(uint16_t)p.seen[i],2);
        if (i<p.seen_count && (p.seen[i]<0 || p.seen[i]>=state->world->room_count)) io->good=false;
    }
    p.health=real(io,p.health); p.surface_rate=real(io,p.surface_rate);
    p.attack_phase=(uint8_t)number(io,p.attack_phase,1); p.attack_kind=(uint8_t)number(io,p.attack_kind,1);
    p.attack_spent=boolean(io,p.attack_spent); p.attack_timer=real(io,p.attack_timer);
    p.attack_serial=number(io,p.attack_serial,4); p.rope=(int16_t)number(io,(uint16_t)p.rope,2);
    p.rope_cooldown=real(io,p.rope_cooldown);
    if (p.room<0 || p.room>=state->world->room_count || p.rope < -1 || p.rope>=state->actors->rope_count ||
        p.attack_phase>2 || p.attack_kind>ATTACK_KICK || p.health<0 || p.health>1 || p.surface_rate<0)
        io->good=false;
    if (io->mode==1) *state->player=p;
}
static void campaign_fields(io_t *io,snapshot_state_t *state) {
    campaign_t c=*state->campaign;
    c.lives=(int32_t)number(io,(uint32_t)c.lives,4); c.deaths=(int32_t)number(io,(uint32_t)c.deaths,4);
    c.game_over=boolean(io,c.game_over); c.seconds=real(io,c.seconds);
    reals(io,c.spawn,3); c.yaw=real(io,c.yaw); c.pitch=real(io,c.pitch);
    if (c.lives<0 || c.deaths<0 || c.seconds<0 || (c.game_over && c.lives!=0)) io->good=false;
    if (io->mode==1) *state->campaign=c;
}
static void body_fields(io_t *io,snapshot_state_t *state) {
    bodies_t *bodies=state->world->bodies;
    for (int i=0;i<bodies->count;++i) {
        body_t b=bodies->list[i];
        b.awake=boolean(io,b.awake); b.enabled=boolean(io,b.enabled);
        for (int k=0;k<3;++k) b.on[k]=boolean(io,b.on[k]);
        for (int k=0;k<3;++k) {
            b.dir[k]=(int8_t)number(io,(uint8_t)b.dir[k],1);
            if (b.dir[k] < -1 || b.dir[k]>1) io->good=false;
        }
        const int paths=io->compact_paths && b.inst ? (int)b.inst->path_count : 3;
        if (io->compact_paths && (!b.inst || paths<0 || paths>3)) { io->good=false; return; }
        reals(io,b.theta,paths); reals(io,b.linear,paths);
        if (io->compact_paths && io->mode==1)
            for (int k=paths;k<3;++k) b.theta[k]=b.linear[k]=0;
        if (io->mode==1) bodies->list[i]=b;
    }
}
static void event_fields(io_t *io,snapshot_state_t *state) {
    events_t *e=state->events;
    int points=(int32_t)number(io,(uint32_t)e->points,4);
    bool checkpoint=boolean(io,e->checkpoint),complete=boolean(io,e->complete);
    uint32_t fired=number(io,e->fired,4);
    int pending=(int)number(io,(uint32_t)e->pending_count,2);
    if (pending>EVENTS_PENDING) { io->good=false; return; }
    for (int i=0;i<e->object_count;++i) {
        bool enabled=boolean(io,e->enabled[i]),inside=boolean(io,e->inside[i]);
        int32_t counter=(int32_t)number(io,(uint32_t)e->counter[i],4);
        if (io->mode==1) { e->enabled[i]=enabled; e->inside[i]=inside; e->counter[i]=counter; }
    }
    for (int i=0;i<pending;++i) {
        event_pending_t p=e->pending[i];
        p.action=(uint16_t)number(io,p.action,2); p.wait=real(io,p.wait);
        if (p.action>=e->action_count) io->good=false;
        if (io->mode==1) e->pending[i]=p;
    }
    if (io->mode==1) {
        e->points=points; e->checkpoint=checkpoint; e->complete=complete;
        e->fired=fired; e->pending_count=pending;
    }
}
static void actor_fields(io_t *io,snapshot_state_t *state) {
    actors_t *actors=state->actors;
    int treasure=(int)number(io,(uint32_t)actors->treasure,2);
    int capacity=actors->treasure_total;
    for (int i=0;actors->pickups && i<actors->pickup_count;++i)
        if ((actors->pickups[i].flags & (PICKUP_TREASURE|PICKUP_TEMPLATE))==(PICKUP_TREASURE|PICKUP_TEMPLATE)) ++capacity;
    if (treasure>capacity) io->good=false;
    if (io->mode==1) actors->treasure=treasure;
    for (int i=0;i<actors->pickup_count;++i) {
        bool taken=boolean(io,actors->taken[i]);
        if (io->mode==1) actors->taken[i]=taken;
    }
    for (int i=0;i<actors->count;++i) {
        actor_t a=actors->list[i];
        reals(io,a.p,3); reals(io,a.v,3); a.yaw=real(io,a.yaw); a.health=real(io,a.health);
        a.room=(int16_t)number(io,(uint16_t)a.room,2);
        a.alive=boolean(io,a.alive); a.awake=boolean(io,a.awake); a.grounded=boolean(io,a.grounded);
        a.cooldown=real(io,a.cooldown); a.stun=real(io,a.stun); a.clock=real(io,a.clock);
        a.bitten=(int32_t)number(io,(uint32_t)a.bitten,4); a.hit_serial=number(io,a.hit_serial,4);
        reals(io,a.repulsion,3); reals(io,a.friction_normal,3); reals(io,a.bounce_impulse,3);
        a.pitch=real(io,a.pitch); a.pitch_rate=real(io,a.pitch_rate); a.yaw_rate=real(io,a.yaw_rate);
        a.generation=number(io,a.generation,4);
        a.hit_active=boolean(io,a.hit_active);a.pending_damage=real(io,a.pending_damage);
        a.hit_pulse=number(io,a.hit_pulse,4);
        if (a.pending_damage<0) io->good=false;
        a.death_remaining=real(io,a.death_remaining); a.death_elapsed=real(io,a.death_elapsed);
        if (a.death_remaining<0 || a.death_elapsed<0) io->good=false;
        if (a.room<0 || a.room>=state->world->room_count || a.bitten<0) io->good=false;
        if (io->mode==1) actors->list[i]=a;
    }
}
static void animation_fields(io_t *io,snapshot_state_t *state) {
    animations_t *a=state->animations;
    for (int i=0;i<a->binding_count;++i) {
        animation_state_t s=a->states[i];
        s.clip=(uint16_t)number(io,s.clip,2); s.role=(uint8_t)number(io,s.role,1);
        s.seconds=real(io,s.seconds); s.definition=(uint16_t)number(io,s.definition,2);
        s.choice=(uint16_t)number(io,s.choice,2);
        s.frame=real(io,s.frame); s.fps=real(io,s.fps); s.duration=real(io,s.duration);
        s.random=number(io,s.random,4); s.pulse=number(io,s.pulse,4);
        s.revision=number(io,s.revision,4); s.loops=number(io,s.loops,4); s.finished=boolean(io,s.finished);
        s.previous_clip=(uint16_t)number(io,s.previous_clip,2);
        s.previous_frame=real(io,s.previous_frame); s.blend_elapsed=real(io,s.blend_elapsed);
        if ((s.previous_clip!=0xffff && s.previous_clip>=a->clip_count) ||
            s.previous_frame<0 || s.blend_elapsed<0 || s.blend_elapsed>.3f) io->good=false;
        if ((s.clip!=0xffff && s.clip>=a->clip_count) || s.role>=ANIM_ROLES ||
            (s.definition!=0xffff && s.definition>=a->program_definitions) ||
            s.seconds<0 || s.frame<0 || s.fps<0 || s.duration<0) io->good=false;
        if (io->mode==1) a->states[i]=s;
    }
}
static void particle_fields(io_t *io,snapshot_state_t *state) {
    particles_t *p=state->world->particles;
    for (int i=0;p && i<p->count;++i) {
        particle_emitter_t e=p->emitters[i];
        e.timer=real(io,e.timer); e.random=number(io,e.random,4); e.produced=number(io,e.produced,4);
        if (e.timer<0 || e.timer>fmaxf(p->defs[i].delay,p->defs[i].period) || !e.random || e.produced>p->defs[i].maximum) io->good=false;
        if (io->mode==1) p->emitters[i]=e;
    }
}
static bool fields(io_t *io,snapshot_state_t *state) {
    player_fields(io,state); campaign_fields(io,state); body_fields(io,state);
    event_fields(io,state); actor_fields(io,state); animation_fields(io,state); particle_fields(io,state);
    if (io->swimming) {
        player_t *p=state->player;
        const float air=real(io,p->air),clock=real(io,p->swim_clock),rate=real(io,p->pitch_rate);
        const uint32_t mode=number(io,p->water_mode,1);
        if (air<0 || air>1 || clock<0 || (mode!=0 && mode!=2 && mode!=3)) io->good=false;
        const float pitch=io->swim_orientation ? real(io,p->swim_pitch) : p->pitch;
        if (io->swim_orientation && fabsf(pitch)>state->world->swim[SWIM_PITCH_LIMIT]+1e-5f) io->good=false;
        if (io->mode==1) { p->air=air;p->swim_clock=clock;p->pitch_rate=rate;p->water_mode=(uint8_t)mode;p->swim_pitch=pitch; }
    } else if (io->mode==1) {
        state->player->air=1;state->player->swim_clock=0;
        state->player->pitch_rate=0;state->player->water_mode=0;state->player->swim_pitch=0;
    }
    if (io->inventory) {
        events_t *e=state->events;
        if (number(io,(uint32_t)e->inventory_items,2)!=(uint32_t)e->inventory_items) io->good=false;
        for (int i=0;i<e->inventory_items;++i) {
            const uint32_t count=number(io,e->inventory_counts[i],4);
            if (io->mode==1) e->inventory_counts[i]=count;
        }
    } else if (io->mode==1 && state->events->inventory_counts) {
        memset(state->events->inventory_counts,0,(size_t)state->events->inventory_items*sizeof(uint32_t));
    }
    if (io->fall_view) {
        const bool fall=boolean(io,state->player->fall_view);
        if (io->mode==1) state->player->fall_view=fall;
    } else if (io->mode==1) {
        // Older records did not store a separate automatic target. Resume
        // their former stateless rule rather than inherit the live player.
        player_t *p=state->player;
        p->fall_view=!p->water_mode && p->rope<0 && !p->grounded && p->v[1]<-5;
    }
    return io->good;
}
static bool header(io_t *io,const snapshot_state_t *s,uint32_t *length,uint32_t *crc,uint32_t *generation) {
    static const uint8_t magic[]=SNAPSHOT_MAGIC;
    for (int i=0;i<8;++i) if (number(io,magic[i],1)!=magic[i]) io->good=false;
    *length=number(io,*length,4); *crc=number(io,*crc,4);
    if (number(io,s->asset_id,4)!=s->asset_id) io->good=false;
    *generation=number(io,*generation,4);
    const int counts[]={s->world->bodies->count,s->events->object_count,s->actors->count,
                        s->actors->pickup_count,s->animations->binding_count,s->world->room_count,
                        s->world->particles ? s->world->particles->count : 0};
    for (int i=0;i<7;++i) if (number(io,(uint32_t)counts[i],2)!=(uint32_t)counts[i]) io->good=false;
    const uint32_t features=number(io,(io->swimming ? 1u : 0u)|(io->inventory ? 2u : 0u)|
                                   (io->swim_orientation ? 4u : 0u)|(io->compact_paths ? 8u : 0u)|(io->fall_view ? 16u : 0u),2);
    if ((features&~31u) || ((features&1) && s->world->swim[SWIM_PERIOD]<=0) ||
        ((features&2) && !s->events->inventory_items) ||
        ((features&4) && (!(features&1) || s->world->swim[SWIM_TURN_MAX]<=0))) io->good=false;
    io->swimming=(features&1)!=0;io->inventory=(features&2)!=0;io->swim_orientation=(features&4)!=0;
    io->compact_paths=(features&8)!=0;io->fall_view=(features&16)!=0;
    return io->good;
}
static size_t compact_path_savings(const bodies_t *bodies) {
    size_t saved=0;
    for (int i=0;i<bodies->count;++i) {
        const body_t *b=&bodies->list[i];
        if (!b->inst || b->inst->path_count>3) return 0;
        for (uint32_t k=b->inst->path_count;k<3;++k) {
            uint32_t theta,linear;
            memcpy(&theta,&b->theta[k],4);memcpy(&linear,&b->linear[k],4);
            // Preserve even signed zero/nonzero legacy tails by using dense
            // encoding. The compact form represents omitted slots as +0.
            if (theta || linear) return 0;
            saved+=8;
        }
    }
    return saved;
}
size_t snapshot_write(const snapshot_state_t *s,uint32_t generation,void *data,size_t capacity) {
    if (!data || capacity<SNAPSHOT_HEADER || capacity>SNAPSHOT_MAX) return 0;
    // Mode 2 measures/validates without touching a buffer or game state.
    // Choose a canonical layout independently of the caller's capacity.
    io_t measure={NULL,SIZE_MAX,SNAPSHOT_HEADER,2,true,s->world->swim[SWIM_PERIOD]>0,s->events->inventory_items>0,
                  s->world->swim[SWIM_PERIOD]>0 && s->world->swim[SWIM_TURN_MAX]>0,false,true};
    snapshot_state_t copy=*s;
    if (!fields(&measure,&copy)) return 0;
    const bool compact=measure.offset>SNAPSHOT_DENSE_LIMIT && compact_path_savings(s->world->bodies)>0;
    io_t io={data,capacity,SNAPSHOT_HEADER,0,true,s->world->swim[SWIM_PERIOD]>0,s->events->inventory_items>0,
             s->world->swim[SWIM_PERIOD]>0 && s->world->swim[SWIM_TURN_MAX]>0,compact,true};
    if (!fields(&io,&copy)) return 0;
    uint32_t size=(uint32_t)io.offset,crc=0;
    io.offset=0;
    if (!header(&io,s,&size,&crc,&generation)) return 0;
    crc=record_crc(data,size); io.offset=12; number(&io,crc,4);
    return size;
}
bool snapshot_validate(const snapshot_state_t *s,const void *data,size_t size,uint32_t *generation) {
    if (!data || size<SNAPSHOT_HEADER || size>SNAPSHOT_MAX) return false;
    io_t io={(uint8_t *)data,size,0,-1,true,false,false,false,false,false};
    uint32_t length=0,crc=0,gen=0;
    if (!header(&io,s,&length,&crc,&gen) || length!=size || crc!=record_crc(data,size)) return false;
    snapshot_state_t copy=*s;
    if (!fields(&io,&copy) || io.offset!=size) return false;
    if (generation) *generation=gen;
    return true;
}
bool snapshot_read(snapshot_state_t *s,const void *data,size_t size,uint32_t *generation) {
    if (!snapshot_validate(s,data,size,generation)) return false;
    io_t io={(uint8_t *)data,size,SNAPSHOT_HEADER,1,true,(((const uint8_t *)data)[39]&1)!=0,
             (((const uint8_t *)data)[39]&2)!=0,(((const uint8_t *)data)[39]&4)!=0,
             (((const uint8_t *)data)[39]&8)!=0,(((const uint8_t *)data)[39]&16)!=0};
    if (!fields(&io,s)) return false;
    particles_t *p=s->world->particles;
    if (p) {
        memset(p->list,0,(size_t)p->capacity*sizeof *p->list); p->active=0; p->extent=0;
        if (p->query_cache) memset(p->query_cache,0,(size_t)p->query_capacity*sizeof *p->query_cache);
    }
    bodies_refresh(s->world->bodies);
    return true;
}
