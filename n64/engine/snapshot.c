#include "snapshot.h"
#include "particles.h"
#include "scene_lights.h"
#include <math.h>
#include <string.h>

typedef struct {
    uint8_t *data;size_t size,offset;int mode;
    bool good,swimming,inventory,swim_orientation,compact_paths,fall_view,particle_state,particle_lights,particle_order,scene_lights,compact_scene,compact_particles,packed_pickups,packed_events,throw_queues,packed_bodies,campaign_map;
    int32_t scene_savings,particle_savings;
    size_t event_savings;
    bool in_boss,enemy_stats;
    uint16_t boss_treasure_total;
    uint32_t light_order_seen[LIGHT_MAX_ORDER/32];
} io_t;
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
    uint32_t bits; memcpy(&bits,&value,4); bits=number(io,bits,4);
    // Reject infinities and both NaN encodings before any float comparison.
    // MIPS traps on ordered NaN comparisons even after validation marked bad.
    if ((bits&0x7f800000u)==0x7f800000u) { io->good=false;return 0; }
    memcpy(&value,&bits,4);return value;
}
static void reals(io_t *io,float *values,int count) {
    for (int i=0;i<count;++i) values[i]=real(io,values[i]);
}
// Compact light groups omit only the exact +0 bit pattern. Signed zero and
// every other finite f32 retain their original bits. High mask bits and
// explicitly stored +0 are noncanonical and reject before state application.
static void sparse_reals(io_t *io,float *values,unsigned count,bool compact,int32_t *saved){
    if(!compact){
        if(io->mode==2){
            int savings=-1; // one mask byte per group
            for(unsigned k=0;k<count;++k){uint32_t bits;memcpy(&bits,values+k,4);if(!bits)savings+=4;}
            *saved+=savings;
        }
        reals(io,values,(int)count);return;
    }
    uint32_t mask=0;
    for(unsigned k=0;k<count;++k){uint32_t bits;memcpy(&bits,values+k,4);if(bits)mask|=1u<<k;}
    mask=number(io,mask,1);
    if(mask&~((1u<<count)-1))io->good=false;
    for(unsigned k=0;k<count;++k){
        if(mask>>k&1){
            values[k]=real(io,values[k]);uint32_t bits;memcpy(&bits,values+k,4);
            if(!bits)io->good=false;
        }else values[k]=0;
    }
}
static void light_reals(io_t *io,float *values,unsigned count){
    sparse_reals(io,values,count,io->compact_scene,&io->scene_savings);
}
static void particle_reals(io_t *io,float *values,unsigned count){
    sparse_reals(io,values,count,io->compact_particles,&io->particle_savings);
}
static float particle_real(io_t *io,float value){
    particle_reals(io,&value,1);return value;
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
    // Older notes stored only the count. A slide in contact also needs
    // the preceding load to reproduce friction on the first resumed substep.
    unsigned contacts = (unsigned)p.contact_count;
    if (io->mode == 0 || io->mode == 2) {
        const float zero_load[3] = {0};
        if (contacts > PLAYER_MAX_CONTACTS) { io->good = false; return; }
        if (contacts && memcmp(p.previous_load, zero_load, sizeof zero_load))
            contacts |= 0x80u;
    }
    contacts = number(io, contacts, 1);
    p.contact_count = (int)(contacts & 0x7fu);
    if (p.contact_count > PLAYER_MAX_CONTACTS || contacts == 0x80u) {
        io->good = false;
        return;
    }
    if (contacts & 0x80u) reals(io, p.previous_load, 3);
    else memset(p.previous_load, 0, sizeof(p.previous_load));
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
    p.attack_phase=(uint8_t)number(io,p.attack_phase,1);
    // The legacy kind occupies the low two bits. A directional pose is
    // present only for an active strike. Straight and idle notes retain
    // their exact prior representation.
    if ((io->mode==0 || io->mode==2) && (p.attack_kind>ATTACK_KICK || p.strike_pose>STRIKE_STOMP))
        io->good=false;
    unsigned strike=number(io,p.attack_kind | (p.strike_pose << 2) | (p.walk_variant ? 32u : 0u) | (p.walking ? 64u : 0u) | (p.jump_pose_seconds!=0 ? 128u : 0u),1);
    p.jump_pose_seconds=(strike & 128u) ? real(io,p.jump_pose_seconds) : 0;
    if (p.jump_pose_seconds<0 || p.jump_pose_seconds>JUMP_POSE_DURATION) io->good=false;
    p.walking=(strike & 64u)!=0;
    p.walk_variant=(strike & 32u) ? number(io,p.walk_variant,1) : GAIT_WALK;
    if ((strike & 32u) && (!p.walk_variant || p.walk_variant>GAIT_LEFT_REST || p.walking!=(p.walk_variant<GAIT_RIGHT_REST))) io->good=false;
    bool ground_pose=p.walking || p.walk_variant>=GAIT_RIGHT_REST;
    p.walk_frame=ground_pose ? real(io,p.walk_frame) : 0;
    if (ground_pose && (p.jump_pose_seconds!=0 || p.walk_frame<0 || p.walk_frame>=gait_frame_limit(p.walk_variant))) io->good=false;
    strike &= 31u;
    p.attack_kind=strike & 3;
    p.strike_pose=strike >> 2;
    if (p.strike_pose>STRIKE_STOMP || (p.strike_pose && (!p.attack_phase || !p.attack_kind)) ||
        (p.strike_pose>=STRIKE_AIR_KICK && p.attack_kind!=ATTACK_KICK)) io->good=false;
    p.attack_spent=boolean(io,p.attack_spent); p.attack_timer=real(io,p.attack_timer);
    p.attack_serial=number(io,p.attack_serial,4); p.rope=(int16_t)number(io,(uint16_t)p.rope,2);
    p.rope_cooldown=real(io,p.rope_cooldown);
    if (p.room<0 || p.room>=state->world->room_count || p.rope < -1 || p.rope>=state->actors->rope_count ||
        p.attack_phase>2 || p.attack_kind>ATTACK_KICK || p.health<0 || p.health>1 || p.surface_rate<0)
        io->good=false;
    if (io->mode==1) *state->player=p;
}
static void enemy_counts(io_t *io,enemy_counts_t *stats) {
    stats->killed=number(io,stats->killed,4);
    stats->total=number(io,stats->total,4);
    stats->known=true;
    if (stats->total>INT32_MAX || stats->killed>INT32_MAX) io->good=false;
    // Boss Start may restore 0/0 before the placed boss is defeated, so a
    // kill on that layout can legitimately exceed the inherited total.
}

static void campaign_fields(io_t *io,snapshot_state_t *state) {
    campaign_t c=*state->campaign;
    c.lives=(int32_t)number(io,(uint32_t)c.lives,4); c.deaths=(int32_t)number(io,(uint32_t)c.deaths,4);
    c.game_over=boolean(io,c.game_over); c.seconds=real(io,c.seconds);
    if (c.time_limit) {
        c.bonus_perfect=boolean(io,c.bonus_perfect);
        c.remaining=real(io,c.remaining);
        if (c.remaining<0 || c.remaining>c.time_limit) io->good=false;
    }
    if (io->campaign_map) {
        // Older maps omit bonus records. Perfect results imply 100 percent.
        unsigned extra_percent=0;
        for (unsigned i=0;i<CAMPAIGN_MAP_STAGES;++i) {
            if (c.map.best_bonus_percent[i] && !(c.map.perfect_bonuses&(1u<<i))) extra_percent|=1u<<i;
        }
        const unsigned tag=number(io,c.map.unlocked|(extra_percent ? 0x10u : 0)|(c.map.perfect_bonuses ? 0x20u : 0)|(c.map.enemy_stats ? 0x40u : 0)|(c.map.boss_access ? 0x80u : 0),1);
        c.map.unlocked=tag&0xf;
        io->enemy_stats=c.map.enemy_stats=(tag&0x40)!=0;
        c.map.bonus_access=number(io,c.map.bonus_access,2);
        c.map.score=(int32_t)number(io,(uint32_t)c.map.score,4);
        if (c.map.unlocked>=CAMPAIGN_MAP_STAGES || c.map.score<0 ||
            (c.map.bonus_access>>(c.map.unlocked+1)))
            io->good=false;
        c.map.perfect_bonuses=tag&0x20 ? number(io,c.map.perfect_bonuses,2) : 0;
        if ((tag&0x20) && (!c.map.perfect_bonuses || (c.map.perfect_bonuses&~c.map.bonus_access)))
            io->good=false;
        const unsigned percentages=tag&0x10 ? number(io,extra_percent,2) : 0;
        if ((tag&0x10) && (!percentages || (percentages&~c.map.bonus_access) ||
                (percentages&c.map.perfect_bonuses))) io->good=false;
        for (unsigned i=0;i<CAMPAIGN_MAP_STAGES;++i) {
            const unsigned bit=1u<<i;
            c.map.best_bonus_percent[i]=percentages&bit ? number(io,c.map.best_bonus_percent[i],1) :
                                         (c.map.perfect_bonuses&bit ? 100 : 0);
            if ((percentages&bit) && (!c.map.best_bonus_percent[i] || c.map.best_bonus_percent[i]>100))
                io->good=false;
        }
        const unsigned bosses=tag&0x80 ? number(io,c.map.boss_access|(c.map.active_boss<<12),2) : 0;
        c.map.boss_access=bosses&0xfff;
        c.map.active_boss=bosses>>12;
        if (c.map.active_boss>CAMPAIGN_MAP_STAGES ||
            (c.map.active_boss && !(c.map.boss_access&(1u<<(c.map.active_boss-1))))) io->good=false;
        if ((tag&0x80) && (!c.map.boss_access || c.map.unlocked>=CAMPAIGN_MAP_STAGES ||
            (c.map.boss_access>>(c.map.unlocked+1)))) io->good=false;
        for (unsigned i=0;i<CAMPAIGN_MAP_STAGES;++i) {
            boss_checkpoint_t *boss=&c.map.boss[i];
            if (!(c.map.boss_access&(1u<<i))) { *boss=(boss_checkpoint_t){0}; continue; }
            if (io->mode<0 || io->mode==1) boss->enemies=(enemy_counts_t){0};
            boss->score=(int32_t)number(io,(uint32_t)boss->score,4);
            boss->seconds=number(io,boss->seconds,4);
            boss->treasure=number(io,boss->treasure,2);
            boss->total=number(io,boss->total,2);
            if (c.map.active_boss==i+1) {io->in_boss=true;io->boss_treasure_total=boss->total;}
            // The original cleared-stage fallback opens the alternate with six zero counters.
            if (!boss->treasure && (boss->score || boss->seconds || boss->total ||
                    (i>=c.map.unlocked && i!=CAMPAIGN_MAP_STAGES-1))) io->good=false;
            if (boss->score<0 || boss->treasure>boss->total || boss->seconds>INT32_MAX)
                io->good=false;
        }
        if (c.map.enemy_stats) {
            // Bits 0..8 identify checkpoints with known counters. Bit 9
            // describes the current level. Old notes omit this whole block.
            enemy_counts_t live=state->actors->enemies;
            unsigned mask=live.known ? 1u<<9 : 0;
            for (unsigned i=0;i<CAMPAIGN_MAP_STAGES;++i)
                if ((c.map.boss_access&(1u<<i)) && c.map.boss[i].enemies.known) mask|=1u<<i;
            mask=number(io,mask,2);
            if (mask&~(c.map.boss_access|(1u<<9))) io->good=false;
            if (mask&(1u<<9)) enemy_counts(io,&live); else live=(enemy_counts_t){0};
            if (io->mode==1) state->actors->enemies=live;
            for (unsigned i=0;i<CAMPAIGN_MAP_STAGES;++i)
                if (mask&(1u<<i)) enemy_counts(io,&c.map.boss[i].enemies);
        }
    } else c.map=(campaign_map_t){0};
    reals(io,c.spawn,3); c.yaw=real(io,c.yaw); c.pitch=real(io,c.pitch);
    if (c.lives<0 || c.deaths<0 || c.seconds<0 || (c.game_over && c.lives!=0)) io->good=false;
    if (io->mode==1) *state->campaign=c;
}
static void body_fields(io_t *io,snapshot_state_t *state) {
    bodies_t *bodies=state->world->bodies;
    for (int i=0;i<bodies->count;++i) {
        body_t b=bodies->list[i];
        if (io->packed_bodies) {
            unsigned word=b.awake | (b.enabled<<1);
            for (int k=0;k<3;++k) {
                if ((io->mode==0 || io->mode==2) && (b.dir[k]<-1 || b.dir[k]>1)) { io->good=false; return; }
                word|=((unsigned)(b.dir[k]+1)&3u)<<(5+2*k);
                word|=(unsigned)b.on[k]<<(2+k);
            }
            word=number(io,word,2);
            if (word>>11) io->good=false;
            b.awake=(word&1)!=0; b.enabled=(word&2)!=0;
            for (int k=0;k<3;++k) {
                b.on[k]=(word>>(2+k))&1;
                b.dir[k]=(int)((word>>(5+2*k))&3)-1;
                if (b.dir[k]>1) io->good=false;
            }
        } else {
            b.awake=boolean(io,b.awake); b.enabled=boolean(io,b.enabled);
            for (int k=0;k<3;++k) b.on[k]=boolean(io,b.on[k]);
            for (int k=0;k<3;++k) {
                b.dir[k]=(int8_t)number(io,(uint8_t)b.dir[k],1);
                if (b.dir[k] < -1 || b.dir[k]>1) io->good=false;
            }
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
        bool enabled=e->enabled[i],inside=e->inside[i];
        int32_t counter=e->counter[i];
        if (io->packed_events) {
            unsigned flags=number(io,enabled|(inside<<1)|((counter!=0)<<2),1);
            enabled=(flags&1)!=0;
            inside=(flags&2)!=0;
            counter=(flags&4) ? (int32_t)number(io,(uint32_t)counter,4) : 0;
            if (flags>7 || ((flags&4) && !counter)) io->good=false;
        } else {
            enabled=boolean(io,enabled);
            inside=boolean(io,inside);
            counter=(int32_t)number(io,(uint32_t)counter,4);
            if (io->mode==2) io->event_savings+=counter ? 1 : 5;
        }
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
    // For legacy regular notes, placed actors and never-reused factory slots
    // retain their full birth/death evidence. Reused slots lost earlier lives.
    enemy_counts_t legacy={.known=!io->in_boss};
    int treasure=(int)number(io,(uint32_t)actors->treasure,2);
    int capacity=io->in_boss ? io->boss_treasure_total : actors->treasure_total;
    if (io->mode==1 && io->in_boss) actors->treasure_total=io->boss_treasure_total;
    for (int i=0;actors->pickups && i<actors->pickup_count;++i)
        if ((actors->pickups[i].flags & PICKUP_TREASURE) &&
            ((actors->pickups[i].flags & PICKUP_TEMPLATE) || (io->in_boss && !io->boss_treasure_total))) ++capacity;
    if (treasure>capacity) io->good=false;
    if (io->mode==1) actors->treasure=treasure;
    if (io->packed_pickups) {
        for (int base=0;base<actors->pickup_count;base+=8) {
            int count=actors->pickup_count-base;
            if (count>8) count=8;
            unsigned bits=0;
            for (int i=0;i<count;++i) bits|=(unsigned)(actors->taken[base+i]!=0)<<i;
            bits=number(io,bits,1);
            if (bits>>count) io->good=false;
            if (io->mode==1)
                for (int i=0;i<count;++i) actors->taken[base+i]=(bits>>i)&1;
        }
    } else {
        for (int i=0;i<actors->pickup_count;++i) {
            bool taken=boolean(io,actors->taken[i]);
            if (io->mode==1) actors->taken[i]=taken;
        }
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
        if (a.area) {
            a.plan.target_x=real(io,a.plan.target_x);a.plan.target_z=real(io,a.plan.target_z);
            a.plan.last_range=real(io,a.plan.last_range);a.plan.remaining=real(io,a.plan.remaining);
            a.plan.random=number(io,a.plan.random,4);
            a.plan.valid=boolean(io,a.plan.valid);a.plan.retreat=boolean(io,a.plan.retreat);
        }
        a.death_remaining=real(io,a.death_remaining); a.death_elapsed=real(io,a.death_elapsed);
        if (a.death_remaining<0 || a.death_elapsed<0) io->good=false;
        if (a.room<0 || a.room>=state->world->room_count || a.bitten<0) io->good=false;
        if (io->mode==1) {
            actors->list[i]=a;
            if (!io->enemy_stats && a.def && !(a.def->flags&ACTOR_NOT_ENEMY)) {
                if (a.generation>1) legacy.known=false;
                legacy.total+=a.generation;
                if (a.generation && !a.alive && a.health<=0) ++legacy.killed;
            }
        }
    }
    if (io->mode==1 && !io->enemy_stats) actors->enemies=legacy;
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
        if (e.timer<0 || e.timer>fmaxf(p->defs[i].delay,p->defs[i].period) || !e.random ||
            (!p->continuous && e.produced>p->defs[i].maximum)) io->good=false;
        if (io->mode==1) p->emitters[i]=e;
    }
    if (!io->particle_state) return;
    if (!p || !p->continuous || p->capacity<1 || p->capacity>1024 || p->count<1 || p->count>32) { io->good=false;return; }
    if (number(io,(uint32_t)p->capacity,2)!=(uint32_t)p->capacity) io->good=false;
    const unsigned active=number(io,(uint32_t)p->active,2);
    if (active>(unsigned)p->capacity) { io->good=false;return; }
    const uint32_t births=number(io,p->births,4),expired=number(io,p->expired,4),rejected=number(io,p->rejected,4);
    const unsigned peak=number(io,(uint32_t)p->peak,2);
    if (peak<active || peak>(unsigned)p->capacity) io->good=false;
    bool occupied[1024]={0};unsigned per_emitter[32]={0};uint32_t light_active[32]={0};int cursor=0,extent=0;
    for (unsigned n=0;n<active;++n) {
        if (io->mode==0 || io->mode==2)
            while (cursor<p->capacity && p->list[cursor].remaining<=0) ++cursor;
        const unsigned slot=number(io,(uint32_t)cursor,2);
        if (slot>=(unsigned)p->capacity || occupied[slot]) { io->good=false;return; }
        occupied[slot]=true;cursor=(int)slot;
        particle_t x=p->list[slot];x.emitter=(uint16_t)number(io,x.emitter,2);
        if (x.emitter>=p->count || ++per_emitter[x.emitter]>p->defs[x.emitter].maximum) { io->good=false;return; }
        const particle_emitter_def_t *d=&p->defs[x.emitter];
        x.remaining=particle_real(io,x.remaining);particle_reals(io,x.scale,3);
        x.sound.active=boolean(io,x.sound.active);x.sound.pending=boolean(io,x.sound.pending);
        x.sound.elapsed=particle_real(io,x.sound.elapsed);
        if (x.sound.elapsed<0 || x.sound.elapsed>d->sound_delay ||
            (!x.sound.active && (x.sound.pending || x.sound.elapsed!=0)) ||
            (x.sound.pending && x.sound.elapsed>=d->sound_delay) ||
            (x.sound.active && !x.sound.pending && x.sound.elapsed!=d->sound_delay) ||
            (d->sound_event==0xffff && (x.sound.active || x.sound.pending || x.sound.elapsed!=0))) io->good=false;
        if (x.remaining<=0 || x.remaining>d->lifetime) io->good=false;
        for (int k=0;k<3;++k) if (x.scale[k]<=0) io->good=false;
        actor_t *a=&x.body;a->def=&d->physical;
        particle_reals(io,a->p,3);particle_reals(io,a->v,3);a->yaw=particle_real(io,a->yaw);a->health=particle_real(io,a->health);
        a->room=(int16_t)number(io,(uint16_t)a->room,2);
        a->alive=boolean(io,a->alive);a->awake=boolean(io,a->awake);a->grounded=boolean(io,a->grounded);
        a->cooldown=particle_real(io,a->cooldown);a->stun=particle_real(io,a->stun);a->clock=particle_real(io,a->clock);
        a->bitten=(int32_t)number(io,(uint32_t)a->bitten,4);a->hit_serial=number(io,a->hit_serial,4);
        particle_reals(io,a->repulsion,3);particle_reals(io,a->friction_normal,3);particle_reals(io,a->bounce_impulse,3);
        a->pitch=particle_real(io,a->pitch);a->pitch_rate=particle_real(io,a->pitch_rate);a->yaw_rate=particle_real(io,a->yaw_rate);
        a->generation=number(io,a->generation,4);a->hit_active=boolean(io,a->hit_active);
        a->pending_damage=particle_real(io,a->pending_damage);a->hit_pulse=number(io,a->hit_pulse,4);
        a->death_remaining=particle_real(io,a->death_remaining);a->death_elapsed=particle_real(io,a->death_elapsed);
        if (!a->alive || a->room<0 || a->room>=state->world->room_count || a->bitten<0 || a->pending_damage<0 ||
            a->death_remaining<0 || a->death_elapsed<0) io->good=false;
        if (io->particle_lights && d->light_event!=0xffff) {
            x.light.active=boolean(io,x.light.active);x.light.clock=particle_real(io,x.light.clock);
            particle_reals(io,x.light.color,3);particle_reals(io,x.light.position,3);
            if (!d->light_keys.count || x.light.clock<0 || x.light.clock>=d->light_keys.period) io->good=false;
            for (int k=0;k<3;++k) if (x.light.color[k]<0) io->good=false;
            if (x.light.active) light_active[slot/32]|=1u<<(slot%32);
        }
        if ((int)slot>=extent) extent=(int)slot+1;
        if (io->mode==1) p->list[slot]=x;
        ++cursor;
    }
    if (io->particle_order) {
        light_order_t *order=p->light_order;
        if (!lights_order_valid(order) || p->light_base>order->capacity || (unsigned)p->capacity>order->capacity-p->light_base) { io->good=false;return; }
        if (number(io,order->capacity,2)!=order->capacity || number(io,p->light_base,2)!=p->light_base) io->good=false;
        const unsigned count=number(io,order->count,2);
        if (count>order->capacity) { io->good=false;return; }
        uint32_t seen[LIGHT_MAX_ORDER/32]={0};
        for (unsigned i=0;i<count;++i) {
            const unsigned id=number(io,i<order->count ? order->ids[i] : 0,2);
            if (id>=order->capacity) { io->good=false;continue; }
            if (seen[id/32]>>(id%32)&1) io->good=false;
            seen[id/32]|=1u<<(id%32);
            if (io->mode==1) order->ids[i]=(uint16_t)id;
        }
        for (unsigned slot=0;slot<(unsigned)p->capacity;++slot) {
            const unsigned id=p->light_base+slot;
            if ((bool)(seen[id/32]>>(id%32)&1)!=(bool)(light_active[slot/32]>>(slot%32)&1)) io->good=false;
        }
        memcpy(io->light_order_seen,seen,sizeof seen);
        if (io->mode==1) order->count=count;
    }
    if (io->mode==1) {
        for (int i=0;i<p->capacity;++i) if (!occupied[i]) memset(&p->list[i],0,sizeof p->list[i]);
        p->active=(int)active;p->extent=extent;p->births=births;p->expired=expired;p->rejected=rejected;p->peak=(int)peak;
    }
}
static void light_source_fields(io_t *io,light_point_t *light,bool kind){
    float values[7]={light->position[0],light->position[1],light->position[2],light->intensity,
        light->direction[0],light->direction[1],light->direction[2]};
    light_reals(io,values,7);memcpy(light->position,values,12);light->intensity=values[3];memcpy(light->direction,values+4,12);
    if(kind)light->kind=number(io,light->kind,1);
    if(light->kind>LIGHT_INFINITE_DIRECTIONAL)io->good=false;
}
static void scene_light_fields(io_t *io,snapshot_state_t *state){
    if(!io->scene_lights)return;
    scene_lights_t *scene=state->world->scene_lights;particles_t *p=state->world->particles;
    if(!scene || !scene->defs || !scene->states || !scene->count || scene->count>SCENE_LIGHT_MAX ||
       scene->rooms!=(unsigned)state->world->room_count || scene->events!=(unsigned)state->events->object_count || !lights_order_valid(&scene->order)){
        io->good=false;return;
    }
    const bool shared=p && p->light_order;
    if((shared && (p->light_order!=&scene->order || p->light_base!=scene->count ||
                   scene->order.capacity!=scene->count+(unsigned)p->capacity)) ||
       (!shared && scene->order.capacity!=scene->count) || (p && p->lighting && !shared)){
        io->good=false;return;
    }
    if(number(io,scene->count,2)!=scene->count || number(io,scene->order.capacity,2)!=scene->order.capacity ||
       number(io,scene->asset_id,4)!=scene->asset_id || number(io,scene->initial_random,4)!=scene->initial_random)io->good=false;
    const uint32_t random=number(io,scene->random,4);
    light_point_t default_light=scene->default_light;light_source_fields(io,&default_light,true);
    if(!shared){
        const unsigned count=number(io,scene->order.count,2);
        if(count>scene->count){io->good=false;return;}
        for(unsigned i=0;i<count;++i){
            const unsigned id=number(io,i<scene->order.count ? scene->order.ids[i] : 0,2);
            if(id>=scene->count){io->good=false;continue;}
            if(io->light_order_seen[id/32]>>(id%32)&1)io->good=false;
            io->light_order_seen[id/32]|=1u<<(id%32);
            if(io->mode==1)scene->order.ids[i]=(uint16_t)id;
        }
        if(io->mode==1)scene->order.count=count;
    }
    for(unsigned i=0;i<scene->count;++i){
        const scene_light_def_t *d=&scene->defs[i];scene_light_state_t s=scene->states[i];
        if((io->mode==0 || io->mode==2) && (s.candidate.light.kind!=d->kind || s.candidate.home!=d->home ||
           s.candidate.affected!=d->affected || s.candidate.override_rooms!=((d->flags&SCENE_LIGHT_AFFECTED)!=0)))io->good=false;
        if(number(io,d->event,2)!=d->event)io->good=false;
        s.candidate.active=boolean(io,s.candidate.active);s.fading=boolean(io,s.fading);
        float fractions[3]={s.fraction,s.target,s.rate};light_reals(io,fractions,3);
        s.fraction=fractions[0];s.target=fractions[1];s.rate=fractions[2];
        if(s.target<0 || ((d->flags&SCENE_LIGHT_TEMPLATE) && s.candidate.active) ||
           s.candidate.active!=(bool)(io->light_order_seen[i/32]>>(i%32)&1))io->good=false;
        s.candidate.light.kind=d->kind;
        light_source_fields(io,&s.candidate.light,false);light_reals(io,s.color,3);
        s.candidate.home=d->home;s.candidate.affected=d->affected;s.candidate.override_rooms=(d->flags&SCENE_LIGHT_AFFECTED)!=0;
        if(d->flags&SCENE_LIGHT_FLICKER){s.flicker.value=real(io,s.flicker.value);s.flicker.speed=real(io,s.flicker.speed);}
        else s.flicker=(light_flicker_t){.value=1};
        light_color_state_t program;lights_color_reset(&program);
        if(d->program){
            if(!d->program->count || d->program->count>LIGHT_MAX_COLOR_NODES){io->good=false;return;}
            for(unsigned n=0;n<d->program->count;++n){
                const light_color_node_t *node=&d->program->nodes[n];light_color_state_node_t value=s.program.nodes[n];
                if(node->kind==LIGHT_COLOR_KEY || node->kind==LIGHT_COLOR_HELD_KEY){
                    value.clock=real(io,value.clock);
                    if(value.clock<0 || value.clock>=node->data.keys.period)io->good=false;
                    program.nodes[n].clock=value.clock;
                }else if(node->kind!=LIGHT_COLOR_CHANNEL && node->kind!=LIGHT_COLOR_MULTIPLY){io->good=false;return;}
                reals(io,value.color,3);memcpy(program.nodes[n].color,value.color,sizeof value.color);
                if(node->kind==LIGHT_COLOR_CHANNEL)for(unsigned k=0;k<3;++k)if(node->a>>k&1){
                    value.channels[k].value=real(io,value.channels[k].value);value.channels[k].speed=real(io,value.channels[k].speed);
                    program.nodes[n].channels[k]=value.channels[k];
                }
            }
        }
        s.program=program;
        if(io->mode==1)scene->states[i]=s;
    }
    if(io->mode==1){scene->random=random;scene->default_light=default_light;}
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
        player_t *p=state->player;
        const bool writing=io->mode==0 || io->mode==2;
        if (writing && (!isfinite(p->dizzy_elapsed) || p->dizzy_elapsed<0)) return false;
        const unsigned flags=(p->fall_view ? 1u : 0u) | (writing && p->dizzy_elapsed>0 ? 2u : 0u)
                             | (writing && p->view_settling ? 4u : 0u) | (p->spawn_fall_view ? 8u : 0u);
        const unsigned view=number(io,flags,1);
        if (view>15 || ((view&8) && !(view&1)) || ((view&4) && !(view&2)) || ((view&2) && !state->world->landing_impacts)) return false;
        const float elapsed=(view&2) ? real(io,p->dizzy_elapsed) : 0;
        if ((view&2) && (elapsed<=0 || elapsed>=3)) return false;
        if (view&4) {
            float rotation[4],norm=0;
            for (int k=0;k<4;++k) {
                rotation[k]=real(io,p->view_rotation[k]);
                norm+=rotation[k]*rotation[k];
            }
            if (!(norm>.999f && norm<1.001f)) return false;
            if (io->mode==1) memcpy(p->view_rotation,rotation,sizeof rotation);
        }
        if (io->mode==1) p->view_settling=(view&4)!=0;
        if (io->mode==1) { p->spawn_fall_view=(view&8)!=0; p->fall_view=(view&1)!=0; p->dizzy_elapsed=elapsed; }
    } else if (io->mode==1) {
        // Older records did not store a separate automatic target. Resume
        // their former stateless rule rather than inherit the live player.
        player_t *p=state->player;
        p->dizzy_elapsed=0; p->view_settling=false;
        p->spawn_fall_view=false;
        p->fall_view=!p->water_mode && p->rope<0 && !p->grounded && p->v[1]<-5;
    }
    scene_light_fields(io,state);
    if (io->throw_queues) {
        events_t *events=state->events;
        if (number(io,events->throw_controller_count,2)!=events->throw_controller_count) return false;
        for (unsigned i=0;i<events->throw_controller_count;++i) {
            throw_queue_t q=events->throw_controllers[i].queue;
            q.read=number(io,q.read,1);
            q.write=number(io,q.write,1);
            if (q.read>=THROW_QUEUE_SLOTS || q.write>=THROW_QUEUE_SLOTS) return false;
            for (unsigned j=0;j<THROW_QUEUE_SLOTS;++j) {
                q.request[j]=number(io,q.request[j],1);
                if (q.request[j]>2) return false;
            }
            if (io->mode==1) events->throw_controllers[i].queue=q;
        }
    }
    return io->good;
}
bool snapshot_accepts_asset(uint32_t current,uint32_t saved) {
    // The delivered Temple demo has the same serialized objects, actions,
    // controllers and lights. Its old script omits the named JEFFER activator.
    return current == saved || (current == 0x2c05e38fu && saved == 0xdcf7a515u);
}

static bool header(io_t *io,const snapshot_state_t *s,uint32_t *length,uint32_t *crc,uint32_t *generation) {
    static const uint8_t magic[]=SNAPSHOT_MAGIC;
    for (int i=0;i<8;++i) if (number(io,magic[i],1)!=magic[i]) io->good=false;
    *length=number(io,*length,4); *crc=number(io,*crc,4);
    const uint32_t saved_id = number(io,s->asset_id,4);
    if (!snapshot_accepts_asset(s->asset_id,saved_id)) io->good=false;
    *generation=number(io,*generation,4);
    const int counts[]={s->world->bodies->count,s->events->object_count,s->actors->count,
                        s->actors->pickup_count,s->animations->binding_count,s->world->room_count,
                        s->world->particles ? s->world->particles->count : 0};
    for (int i=0;i<7;++i) if (number(io,(uint32_t)counts[i],2)!=(uint32_t)counts[i]) io->good=false;
    const uint32_t features=number(io,(io->swimming ? 1u : 0u)|(io->inventory ? 2u : 0u)|
                                   (io->swim_orientation ? 4u : 0u)|(io->compact_paths ? 8u : 0u)|(io->fall_view ? 16u : 0u)|
                                   (io->particle_state ? 32u : 0u)|(io->particle_lights ? 64u : 0u)|(io->particle_order ? 128u : 0u)|(io->scene_lights ? 256u : 0u)|(io->compact_scene ? 512u : 0u)|(io->compact_particles ? 1024u : 0u)|(io->packed_pickups ? 2048u : 0u)|(io->packed_events ? 4096u : 0u)|(io->throw_queues ? 8192u : 0u)|(io->packed_bodies ? 16384u : 0u)|(io->campaign_map ? 32768u : 0u),2);
    if ((((features&8192)!=0)!=(s->events->throw_controller_count!=0)) || ((features&1024) && !(features&32)) || ((features&512) && !(features&256)) || (((features&256)!=0)!=(s->world->scene_lights!=NULL)) || ((features&1) && s->world->swim[SWIM_PERIOD]<=0) ||
        ((features&2) && !s->events->inventory_items) ||
        ((features&4) && (!(features&1) || s->world->swim[SWIM_TURN_MAX]<=0)) ||
        (((features&32)!=0)!=(s->world->particles && s->world->particles->continuous)) ||
        ((features&64) && !(features&32)) ||
        (((features&64)!=0)!=(s->world->particles && s->world->particles->lighting)) ||
        ((features&128) && !(features&64)) ||
        (((features&128)!=0)!=(s->world->particles && s->world->particles->light_order))) io->good=false;
    io->swimming=(features&1)!=0;io->inventory=(features&2)!=0;io->swim_orientation=(features&4)!=0;
    io->compact_paths=(features&8)!=0;io->fall_view=(features&16)!=0;
    io->particle_state=(features&32)!=0;io->particle_lights=(features&64)!=0;io->particle_order=(features&128)!=0;
    io->scene_lights=(features&256)!=0;io->compact_scene=(features&512)!=0;io->compact_particles=(features&1024)!=0;io->packed_pickups=(features&2048)!=0;io->packed_events=(features&4096)!=0;io->throw_queues=(features&8192)!=0;io->packed_bodies=(features&16384)!=0;io->campaign_map=(features&32768)!=0;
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
static io_t write_io(const snapshot_state_t *s,void *data,size_t size,int mode){
    return (io_t){.data=data,.size=size,.offset=SNAPSHOT_HEADER,.mode=mode,.good=true,
        .swimming=s->world->swim[SWIM_PERIOD]>0,.inventory=s->events->inventory_items>0,
        .swim_orientation=s->world->swim[SWIM_PERIOD]>0 && s->world->swim[SWIM_TURN_MAX]>0,.fall_view=true,
        .particle_state=s->world->particles && s->world->particles->continuous,
        .particle_lights=s->world->particles && s->world->particles->lighting,
        .particle_order=s->world->particles && s->world->particles->light_order,
        .campaign_map=s->campaign->map.perfect_bonuses || s->campaign->map.enemy_stats || s->campaign->map.unlocked || s->campaign->map.bonus_access || s->campaign->map.score || s->campaign->map.boss_access,
        .scene_lights=s->world->scene_lights!=NULL,.throw_queues=s->events->throw_controller_count!=0};
}
size_t snapshot_write(const snapshot_state_t *s,uint32_t generation,void *data,size_t capacity) {
    if (!data || capacity<SNAPSHOT_HEADER || capacity>SNAPSHOT_MAX) return 0;
    // Mode 2 measures/validates without touching a buffer or game state.
    // Choose a canonical layout independently of the caller's capacity.
    io_t measure=write_io(s,NULL,SIZE_MAX,2);
    snapshot_state_t copy=*s;
    if (!fields(&measure,&copy)) return 0;
    const bool compact=measure.offset>SNAPSHOT_DENSE_LIMIT && compact_path_savings(s->world->bodies)>0;
    // Preserve the previous byte layout whenever its final record fits. Only
    // oversized scene records opt into the separately identified zero masks.
    io_t final_measure=write_io(s,NULL,SIZE_MAX,2);final_measure.compact_paths=compact;
    if(!fields(&final_measure,&copy))return 0;
    const bool compact_scene=final_measure.scene_lights && final_measure.offset>SNAPSHOT_DENSE_LIMIT && final_measure.scene_savings>0;
    // Frozen continuous products can grow while their factories remain visible.
    // Preserve every live record; compact only exact +0 float groups, after
    // path/scene encoding has been selected. Old fitting records stay identical.
    bool compact_particles=false;
    if(final_measure.particle_state && final_measure.offset>SNAPSHOT_DENSE_LIMIT){
        io_t particle_measure=write_io(s,NULL,SIZE_MAX,2);
        particle_measure.compact_paths=compact;particle_measure.compact_scene=compact_scene;
        if(!fields(&particle_measure,&copy))return 0;
        compact_particles=particle_measure.offset>SNAPSHOT_DENSE_LIMIT && particle_measure.particle_savings>0;
    }
    io_t io=write_io(s,data,capacity,0);io.compact_paths=compact;io.compact_scene=compact_scene;io.compact_particles=compact_particles;
    const size_t previous_size=final_measure.offset
        -(compact_scene ? final_measure.scene_savings : 0)
        -(compact_particles ? final_measure.particle_savings : 0);
    const size_t pickups=s->actors->pickup_count;
    const size_t packed_size=previous_size-pickups+(pickups+7)/8;
    io.packed_pickups=previous_size>SNAPSHOT_DENSE_LIMIT && packed_size<=SNAPSHOT_DENSE_LIMIT;
    if (packed_size>SNAPSHOT_DENSE_LIMIT && packed_size-final_measure.event_savings<=SNAPSHOT_DENSE_LIMIT) {
        io.packed_events=true;
        io.packed_pickups=pickups>1;
    }
    const size_t with_events=packed_size-final_measure.event_savings;
    if (compact && with_events>SNAPSHOT_DENSE_LIMIT && with_events-6u*s->world->bodies->count<=SNAPSHOT_DENSE_LIMIT) {
        io.packed_bodies=true;
        io.packed_events=final_measure.event_savings>0;
        io.packed_pickups=pickups>1;
    }
    if (!fields(&io,&copy)) return 0;
    uint32_t size=(uint32_t)io.offset,crc=0;
    io.offset=0;
    if (!header(&io,s,&size,&crc,&generation)) return 0;
    crc=record_crc(data,size); io.offset=12; number(&io,crc,4);
    return size;
}
bool snapshot_validate(const snapshot_state_t *s,const void *data,size_t size,uint32_t *generation) {
    if (!data || size<SNAPSHOT_HEADER || size>SNAPSHOT_MAX) return false;
    io_t io={.data=(uint8_t *)data,.size=size,.mode=-1,.good=true};
    uint32_t length=0,crc=0,gen=0;
    if (!header(&io,s,&length,&crc,&gen) || length!=size || crc!=record_crc(data,size)) return false;
    snapshot_state_t copy=*s;
    if (!fields(&io,&copy) || io.offset!=size) return false;
    if (generation) *generation=gen;
    return true;
}
bool snapshot_read(snapshot_state_t *s,const void *data,size_t size,uint32_t *generation) {
    if (!snapshot_validate(s,data,size,generation)) return false;
    const uint8_t *raw=data;const unsigned flags=(unsigned)raw[38]<<8|raw[39];
    io_t io={.data=(uint8_t *)data,.size=size,.offset=SNAPSHOT_HEADER,.mode=1,.good=true,
        .swimming=(flags&1)!=0,.inventory=(flags&2)!=0,.swim_orientation=(flags&4)!=0,
        .compact_paths=(flags&8)!=0,.fall_view=(flags&16)!=0,.particle_state=(flags&32)!=0,
        .particle_lights=(flags&64)!=0,.particle_order=(flags&128)!=0,.scene_lights=(flags&256)!=0,.compact_scene=(flags&512)!=0,.compact_particles=(flags&1024)!=0,.packed_pickups=(flags&2048)!=0,.packed_events=(flags&4096)!=0,.throw_queues=(flags&8192)!=0,.packed_bodies=(flags&16384)!=0,.campaign_map=(flags&32768)!=0};
    if (!fields(&io,s)) return false;
    particles_t *p=s->world->particles;
    if (p) {
        if (!p->continuous) {
            memset(p->list,0,(size_t)p->capacity*sizeof *p->list); p->active=0; p->extent=0;
        }
        if (p->query_cache) memset(p->query_cache,0,(size_t)p->query_capacity*sizeof *p->query_cache);
    }
    bodies_refresh(s->world->bodies);
    return true;
}
