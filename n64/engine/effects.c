#include "bumper_audio.h"
// Stream effects from original script descriptors. No game assets embedded.
#include "stage_paths.h"
#include "effects.h"
#include "music.h"
#include "factory_clock.h"
#include <libdragon.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

enum { FX_NON_SOURCED=1, FX_OVERRIDE=2, FX_LOOP=4, FX_TRIGGER=8, FX_AUTODISABLE=16 };
enum { FX_PICKUP=1, FX_POINT=2, FX_TOUCH=3, FX_BUMPER=4, VOICES=14, FIRST_CHANNEL=2 };
enum { JUMP, LAND_SOFT, LAND_MEDIUM, LAND_HARD, PUNCH, KICK, PUNCH_HIT, KICK_HIT,
       BITE, HURT, STEP_LEFT, STEP_RIGHT, DEATH_WARP, DEATH_PIC, ROPE1, ROPE2,
       SWIM, DIZZY, GASP, EXTRA_LIFE, ALL_TREASURE, PLAYER_CUES };
typedef struct {
    wav64_t wave;
    bool open, loop, event, finite;
    int cue, owner, priority, period;
    uint64_t end;
    float frequency, left, right, lifetime;
} voice_t;
static uint8_t *data;
static const uint8_t *names, *cues, *players, *objects, *animations, *factories;
static int sample_count, cue_count, player_count, object_count, animation_count, factory_count;
static int animation_bindings;
static voice_t voices[VOICES];
static bool *object_active, *object_rearmed, *taken;
static int16_t *pickup_index,*particle_cues;
static bool particle_sound(void *ctx,int command,int slot,int event,const float position[3],const player_t *player);
static float *actor_health;
static uint32_t *actor_generation;
static uint32_t *object_serial;
static events_t *source_events;
typedef struct {
    int bumper;
    bumper_audio_t hits;
} bumper_contacts_t;
static bumper_contacts_t *bumper_contacts;
static int used_contacts, contact_capacity;

static bumper_audio_t *contact_history(int bumper) {
    for (int i=0;i<used_contacts;++i)
        if (bumper_contacts[i].bumper==bumper) return &bumper_contacts[i].hits;
    return NULL;
}
static void remember_bumper_hit(int bumper,uint32_t serial,const float position[3]) {
    bumper_audio_t *history=contact_history(bumper);
    if (!history) {
        // Retain only pads actually contacted during this simulation update.
        // Distant pads otherwise take heap space from the active room models.
        if (used_contacts==contact_capacity) {
            const int capacity=contact_capacity ? contact_capacity*2 : 2;
            bumper_contacts_t *grown=realloc(bumper_contacts,(size_t)capacity*sizeof *grown);
            if (!grown) return;
            bumper_contacts=grown;
            contact_capacity=capacity;
        }
        bumper_contacts_t *entry=&bumper_contacts[used_contacts++];
        *entry=(bumper_contacts_t){.bumper=bumper};
        history=&entry->hits;
    }
    bumper_audio_hit(history,serial,position);
}
static factory_clock_t *factory_clocks;
static bool *factory_active;
static bool audit_factories;
static uint32_t lineage_resets;
static animation_cursor_t *previous_animation;
static player_t previous;
static uint32_t tick, played, stolen, rejected;
static int deaths, previous_lives, previous_treasure;
static float step_phase, rope_phase;
static bool foot_right;

static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0]<<8 | p[1]); }
static float f32(const uint8_t *p) {
    const uint32_t bits = (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
    float f; memcpy(&f, &bits, 4); return f;
}
static uint32_t u32(const uint8_t *p) { return (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3]; }
static const uint8_t *cue_at(int id) { return cues + 28 * id; }
static bool midi_cue(const uint8_t *c) {
    const char *name=(const char *)(names+16*u16(c));
    const size_t length=strnlen(name,16);
    return length>=4 && !memcmp(name+length-4,".XMI",4);
}

bool effects_init(const char *path, const objects_t *o, events_t *e) {
    int size; data = asset_load(path, &size);
    if (!data || size < 24 || memcmp(data, "MR64FX02", 8)) return false;
    sample_count=u16(data+8); cue_count=u16(data+10); player_count=u16(data+12);
    object_count=u16(data+14); animation_count=u16(data+16); factory_count=u16(data+18);
    if (size != 24 + sample_count*16 + cue_count*28 + player_count*4 +
                object_count*8 + animation_count*8 + factory_count*20) return false;
    names=data+24; cues=names+sample_count*16; players=cues+cue_count*28;
    objects=players+player_count*4; animations=objects+object_count*8;
    factories=animations+animation_count*8;
    float wav_limit=48000, midi_limit=48000;
    for (int i=0;i<cue_count;++i) {
        const uint8_t *c=cue_at(i);
        if (u16(c)>=sample_count || u16(c+2)>31) return false;
        for (int k=0;k<6;++k) if (!isfinite(f32(c+4+4*k)) || f32(c+4+4*k)<0) return false;
        const float pitch=f32(c+8);
        if (pitch<=0 || pitch>4) return false;
        // The converter resamples WAV to 22,050 Hz and XMI to 24,000 Hz.
        // Reserve extra mixer space only for the codec that needs it.
        if (midi_cue(c)) midi_limit=fmaxf(midi_limit,24000*pitch);
        else wav_limit=fmaxf(wav_limit,22050*pitch);
    }
    for (int i=0;i<player_count;++i)
        if (u16(players+4*i)>=PLAYER_CUES || u16(players+4*i+2)>=cue_count) return false;
    bool has_bumper=false;
    for (int i=0;i<object_count;++i) {
        if (u16(objects+8*i)>=e->object_count || u16(objects+8*i+2)>=cue_count ||
            u16(objects+8*i+4)<FX_PICKUP || u16(objects+8*i+4)>FX_BUMPER) return false;
        if (u16(objects+8*i+4)==FX_BUMPER) {
            if (e->objects[u16(objects+8*i)].kind!=EV_BUMPER) return false;
            has_bumper=true;
        }
    }
    for (int i=0;i<animation_count;++i)
        if (u16(animations+8*i)>=o->animations.program_definitions ||
            u16(animations+8*i+2)>=cue_count || !isfinite(f32(animations+8*i+4)) || f32(animations+8*i+4)<0) return false;
    for (int i=0;i<factory_count;++i) {
        const uint8_t *f=factories+20*i;
        if (u16(f)>=e->object_count || u16(f+2)>=cue_count) return false;
        for (int k=0;k<4;++k) if (k!=1 && (!isfinite(f32(f+4+4*k)) || f32(f+4+4*k)<0)) return false;
        if (f32(f+4)<=0) return false;
    }
    object_active=calloc((size_t)object_count+1, sizeof(bool));
    object_rearmed=calloc((size_t)object_count+1,sizeof(bool));
    object_serial=has_bumper ? calloc((size_t)object_count+1,sizeof(uint32_t)) : NULL;
    source_events=e;
    if (has_bumper && e->bumper_count) {
        e->bumper_sound=remember_bumper_hit;
    }
    pickup_index=malloc(((size_t)object_count+1)*sizeof *pickup_index);
    taken=calloc((size_t)o->actors->pickup_count+1, sizeof(bool));
    actor_health=calloc((size_t)o->actors->count+1, sizeof(float));
    actor_generation=calloc((size_t)o->actors->count+1,sizeof(uint32_t));
    factory_clocks=calloc((size_t)factory_count+1,sizeof(factory_clock_t));
    factory_active=calloc((size_t)factory_count+1,sizeof(bool));
    previous_animation=calloc((size_t)o->animations.binding_count+1,sizeof(animation_cursor_t));
    animation_bindings=o->animations.binding_count;
    if (!object_active || !object_rearmed || (has_bumper && !object_serial) || !pickup_index || !taken || !actor_health || !factory_clocks || !factory_active || !actor_generation || !previous_animation) return false;
    for (int i=0;i<object_count;++i) {
        pickup_index[i]=-1;
        if (u16(objects+8*i+4)!=FX_PICKUP) continue;
        for (int j=0;j<o->actors->pickup_count;++j) if (o->actors->pickups[j].event==u16(objects+8*i)) {
            if (pickup_index[i]>=0) return false;
            pickup_index[i]=(int16_t)j;
        }
    }
    particle_cues=NULL;
    if (o->particles) {
        bool bound=false;
        for (int i=0;i<o->particles->count;++i) bound|=o->particles->defs[i].sound_event!=0xffff;
        if (bound) {
            particle_cues=malloc((size_t)e->object_count*sizeof *particle_cues);
            if (!particle_cues) return false;
            for (int i=0;i<e->object_count;++i) particle_cues[i]=-1;
            for (int i=0;i<o->particles->count;++i) {
                const int event=o->particles->defs[i].sound_event;
                if (event==0xffff) continue;
                int cue=-1;
                for (int j=0;j<object_count;++j) if (u16(objects+8*j)==event && u16(objects+8*j+4)==FX_POINT) {
                    if (cue>=0) return false;
                    cue=u16(objects+8*j+2);
                }
                if (cue<0) return false;
                particle_cues[event]=(int16_t)cue;
            }
            particles_bind_sound(o->particles,particle_sound,NULL);
        }
    }
    for (int i=0;i<VOICES;++i) mixer_ch_set_limits(FIRST_CHANNEL+i,16,i<2 ? midi_limit : wav_limit,0);
    debugf("MR64 effects samples=%d cues=%d objects=%d animation_cues=%d factories=%d\n",
           sample_count,cue_count,object_count,animation_count,factory_count);
    return true;
}

static int loop_voice(void *ctx) {
    voice_t *v=ctx;
    if (!v->open || !v->loop) { v->event=false; return 0; }
    const int channel=FIRST_CHANNEL+(int)(v-voices);
    wav64_play(&v->wave,channel);
    mixer_ch_set_freq(channel,v->frequency);
    mixer_ch_set_vol(channel,v->left,v->right);
    return v->period;
}
static void close_voice(int i) {
    voice_t *v=&voices[i];
    if (!v->open) return;
    if (v->event) mixer_remove_event(loop_voice,v);
    mixer_ch_stop(FIRST_CHANNEL+i); wav64_close(&v->wave);
    memset(v,0,sizeof *v);
}
static void stop_voice(int i) {
    voice_t *v=&voices[i];
    if (!v->open || v->end) return;
    v->loop=false;
    if (v->event) { mixer_remove_event(loop_voice,v); v->event=false; }
    const float fade=f32(cue_at(v->cue)+24);
    if (fade>0) {
        const int frames=(int)(fade*audio_get_frequency());
        v->end=music_frames()+(uint32_t)frames;
        mixer_ch_set_vol_ramp(FIRST_CHANNEL+i,0,0,frames);
    } else close_voice(i);
}
static bool owner_loop(int owner) {
    for (int i=0;i<VOICES;++i) if (voices[i].open && voices[i].loop && !voices[i].end && voices[i].owner==owner) return true;
    return false;
}
static void stop_owner(int owner) {
    for (int i=0;i<VOICES;++i) if (voices[i].owner==owner) stop_voice(i);
}

static void gains(const uint8_t *c, const float position[3], const player_t *p, float *left, float *right) {
    float volume=fminf(1,f32(c+4)), pan=0;
    if (!(u16(c+2)&FX_NON_SOURCED) && position) {
        const float dx=position[0]-p->p[0], dy=position[1]-p->p[1], dz=position[2]-p->p[2];
        const float distance=sqrtf(dx*dx+dy*dy+dz*dz), falloff=f32(c+16);
        if (falloff>0) volume*=fmaxf(f32(c+12),1-distance/falloff);
        if (distance>.001f) pan=fmaxf(-1,fminf(1,(dx*cosf(p->yaw)+dz*sinf(p->yaw))/distance));
    }
    // Fixed headroom for N64's 16-bit mix. Original descriptor volume/pitch
    // relationships remain, while the final stereo mix is platform-specific.
    const float headroom=midi_cue(c) ? 1 : .125f; // MIDI was already rendered at -18 dB.
    *left=headroom*volume*(pan>0 ? 1-pan : 1);
    *right=headroom*volume*(pan<0 ? 1+pan : 1);
}

static int play_slot(int cue, int owner, int priority, const float position[3], const player_t *p, const char *reason) {
    if (cue<0 || cue>=cue_count) return -1;
    const uint8_t *c=cue_at(cue);
    const bool midi=midi_cue(c);
    float left,right; gains(c,position,p,&left,&right);
    if (fmaxf(left,right)<.0001f) return -1;
    int slot=-1, victim=-1;
    float quietest=2;
    for (int i=0;i<VOICES;++i) {
        // Keep block-codec and VADPCM rings on distinct channels. The pinned
        // mixer retains append margins when reconfiguring a channel's unit
        // width; a ULC -> VADPCM switch can assert before the new margin is set.
        if ((i<2)!=midi) continue;
        voice_t *v=&voices[i];
        if ((u16(c+2)&FX_OVERRIDE) && v->open && v->owner==owner) close_voice(i);
        if (!v->open && slot<0) slot=i;
        if (v->open && v->priority<=priority && fmaxf(v->left,v->right)<quietest) {
            victim=i; quietest=fmaxf(v->left,v->right);
        }
    }
    if (slot<0) { slot=victim; if (slot>=0) { ++stolen; close_voice(slot); } }
    if (slot<0) { ++rejected; return -1; }
    voice_t *v=&voices[slot];
    char path[48]; snprintf(path,sizeof path,"%seffects/s%03d.wav64",stage_rom_root(),u16(c));
    wav64_open(&v->wave,path); v->open=true; v->cue=cue; v->owner=owner; v->priority=priority;
    v->left=left; v->right=right; v->frequency=v->wave.wave.frequency*f32(c+8);
    wav64_set_loop(&v->wave,false);
    const int step=(int)(v->frequency/audio_get_frequency()*4096);
    v->period=(int)(((int64_t)v->wave.wave.len*4096+step-1)/step);
    const int channel=FIRST_CHANNEL+slot;
    wav64_play(&v->wave,channel); mixer_ch_set_freq(channel,v->frequency);
    const int fade=(int)(f32(c+20)*audio_get_frequency());
    mixer_ch_set_vol(channel,fade ? 0 : left,fade ? 0 : right);
    if (fade) mixer_ch_set_vol_ramp(channel,left,right,fade);
    v->loop=u16(c+2)&FX_LOOP;
    if (v->loop) { mixer_add_event(v->period,loop_voice,v); v->event=true; }
    ++played;
    debugf("MR64 sfx tick=%lu reason=%s owner=%d cue=%d sample=%.16s gain=%.5f,%.5f pitch=%.4f\n",
           (unsigned long)tick,reason,owner,cue,names+16*u16(c),left,right,f32(c+8));
    return slot;
}
static bool play(int cue,int owner,int priority,const float position[3],const player_t *p,const char *reason) {
    return play_slot(cue,owner,priority,position,p,reason)>=0;
}
static bool particle_sound(void *ctx,int command,int slot,int event,const float position[3],const player_t *p) {
    (void)ctx;
    const int owner=-1000-slot; // distinct from player cues, scene events and animations
    if (command==PARTICLE_SOUND_STOP) { stop_owner(owner);return false; }
    if (!particle_cues || event<0 || event>=source_events->object_count || particle_cues[event]<0) return false;
    const int cue=particle_cues[event];const uint8_t *c=cue_at(cue);
    if (command==PARTICLE_SOUND_UPDATE) {
        bool playing=false;
        for (int i=0;i<VOICES;++i) if (voices[i].open && voices[i].owner==owner && !voices[i].end) {
            voice_t *v=&voices[i];
            if (!v->loop && !mixer_ch_playing(FIRST_CHANNEL+i)) { close_voice(i);continue; }
            gains(c,position,p,&v->left,&v->right);
            if (!f32(c+20)) mixer_ch_set_vol(FIRST_CHANNEL+i,v->left,v->right);
            playing=true;
        }
        return playing;
    }
    if (command!=PARTICLE_SOUND_PLAY) return false;
    if (!(u16(c+2)&FX_NON_SOURCED)) {
        float distance=0;for (int k=0;k<3;++k) { const float d=position[k]-p->p[k];distance+=d*d; }
        const float falloff=f32(c+16);
        if (falloff>0 && distance>=falloff*falloff) return false;
    }
    const bool started=play(cue,owner,1,position,p,"particle");
    if (started) debugf("MR64 particle sound slot=%d event=%d pcm=%llu\n",slot,event,(unsigned long long)music_frames());
    return started;
}
static bool player_cue(int role,const player_t *p,const char *reason) {
    for (int i=0;i<player_count;++i)
        if (u16(players+4*i)==role) return play(u16(players+4*i+2),-1-role,3,NULL,p,reason);
    return false;
}
bool effects_probe(int player_role) { return data && player_cue(player_role,&previous,"synthetic"); }

void effects_reset(const player_t *p,const actors_t *a) {
    if (!data) return;
    for (int i=0;i<VOICES;++i) close_voice(i);
    memset(object_active,0,(size_t)object_count*sizeof(bool));
    memset(object_rearmed,0,(size_t)object_count*sizeof(bool));
    used_contacts=0;
    if (object_serial) for (int i=0;i<object_count;++i)
        object_serial[i]=(uint32_t)source_events->counter[u16(objects+8*i)];
    memset(previous_animation,0,(size_t)animation_bindings*sizeof(animation_cursor_t));
    previous=*p; step_phase=0; rope_phase=0; foot_right=false; deaths=0; lineage_resets=0;
    previous_treasure=a->treasure; previous_lives=-1;
    tick=0;
    for (int i=0;i<a->pickup_count;++i) taken[i]=a->taken[i];
    for (int i=0;i<a->count;++i) { actor_health[i]=a->list[i].health; actor_generation[i]=a->list[i].generation; }
    for (int i=0;i<factory_count;++i) {
        factory_clock_reset(&factory_clocks[i],f32(factories+20*i+12),(uint32_t)i+1);
        factory_active[i]=false;
    }
    debugf("MR64 effects reset\n");
}
static bool seen(const player_t *p,int room) {
    for (int i=0;i<p->seen_count;++i) if (p->seen[i]==room) return true;
    return false;
}

void effects_loaded(const player_t *p,const actors_t *a,const campaign_t *c) {
    effects_reset(p,a);
    deaths=c->deaths; previous_lives=c->lives;
}

static bool descendant(const events_t *e,int event,int root) {
    for (int i=event;i>=0 && i<e->object_count;i=e->objects[i].parent) if (i==root) return true;
    return false;
}
static bool tree_enabled(const events_t *e,int event) {
    for (int i=event;i>=0;i=e->objects[i].parent) if (!e->enabled[i]) return false;
    return true;
}
static int event_of_instance(const events_t *e,int instance) {
    for (int i=0;i<e->object_count;++i) if (e->objects[i].instance==instance) return i;
    return -1;
}
static void reset_lineage(const objects_t *o,const events_t *e,const actors_t *a,int actor) {
    const int root=a->list[actor].def->event; int closed=0,reset_objects=0,reset_cursors=0;
    for (int i=0;i<VOICES;++i) if (voices[i].open && voices[i].owner>=0) {
        const int owner=voices[i].owner;
        const int event=owner>=10000 ? event_of_instance(e,owner-10000) : owner;
        if (descendant(e,event,root)) { close_voice(i); ++closed; }
    }
    for (int i=0;i<object_count;++i) if (descendant(e,u16(objects+8*i),root)) {
        object_active[i]=false;object_rearmed[i]=true;
        if (object_serial) object_serial[i]=(uint32_t)e->counter[u16(objects+8*i)];
        ++reset_objects;
    }
    for (int i=0;i<a->pickup_count;++i) if (descendant(e,a->pickups[i].event,root)) taken[i]=a->taken[i];
    for (int i=0;i<factory_count;++i) if (descendant(e,u16(factories+20*i),root)) {
        factory_clock_reset(&factory_clocks[i],f32(factories+20*i+12),(uint32_t)i+1); factory_active[i]=false;
    }
    for (int i=0;i<animation_bindings;++i) {
        const int instance=u16(o->animations.data+16+20*o->animations.clip_count+16*i);
        if (descendant(e,event_of_instance(e,instance),root)) { previous_animation[i]=(animation_cursor_t){0}; ++reset_cursors; }
    }
    actor_generation[actor]=a->list[actor].generation; actor_health[actor]=a->list[actor].health;
    ++lineage_resets;
    debugf("MR64 sfx lineage tick=%lu actor=%d root=%d generation=%lu voices=%d objects=%d cursors=%d\n",
           (unsigned long)tick,actor,root,(unsigned long)actor_generation[actor],closed,reset_objects,reset_cursors);
}
void effects_audit_factories(bool enabled) { audit_factories=enabled; }

void effects_tick(const objects_t *o,const player_t *p,const events_t *e,
                  const actors_t *a,const campaign_t *campaign,float dt) {
    if (!data) return;
    ++tick;
    for (int i=0;i<a->count;++i) if (actor_generation[i]!=a->list[i].generation) reset_lineage(o,e,a,i);
    for (int i=0;i<VOICES;++i) if (voices[i].open && voices[i].finite && !voices[i].end) {
        voices[i].lifetime-=dt;
        if (voices[i].lifetime<=0) stop_voice(i);
    }
    for (int i=0;i<VOICES;++i) if (voices[i].open &&
        ((!voices[i].loop && !mixer_ch_playing(FIRST_CHANNEL+i)) ||
         (voices[i].end && music_frames()>=voices[i].end))) close_voice(i);
    if (campaign->deaths!=deaths) {
        player_cue(campaign->game_over ? DEATH_PIC : DEATH_WARP,p,
                   campaign->game_over ? "game_over" : "regeneration");
        deaths=campaign->deaths;
    }
    else {
        if (p->jump_timer>previous.jump_timer && !previous.jump_spent) player_cue(JUMP,p,"jump");
        if (p->landing_impact > 3)
            player_cue(p->landing_impact > 10 ? LAND_HARD : p->landing_impact > 7 ? LAND_MEDIUM : LAND_SOFT,p,"land");
        if (p->landing_impact > 13) player_cue(DIZZY,p,"dizzy");
        if (p->landing_impact < 0 && p->grounded && !previous.grounded && previous.v[1]<-1)
            player_cue(previous.v[1]<-10 ? LAND_HARD : previous.v[1]<-5 ? LAND_MEDIUM : LAND_SOFT,p,"land");
        const float landing_loss = p->landing_impact > 10 ? .01f*p->landing_impact : 0;
        if (previous.health-p->health-landing_loss>.005f) player_cue(HURT,p,"hurt");
        if (p->attack_serial!=previous.attack_serial) player_cue(p->attack_kind==ATTACK_KICK ? KICK : PUNCH,p,"strike");
        const float dx=p->p[0]-previous.p[0]-p->ground_v[0]*dt;
        const float dz=p->p[2]-previous.p[2]-p->ground_v[2]*dt;
        if (p->grounded && p->rope<0 && dt>0) {
            // Native first-person cadence: two contacts per forty frames,
            // 50 fps at 3.5 units/s, proportional below that speed.
            step_phase+=fminf(sqrtf(dx*dx+dz*dz),3.5f*dt)/1.4f;
            if (step_phase>=1) { player_cue(foot_right ? STEP_RIGHT : STEP_LEFT,p,"step"); foot_right=!foot_right; step_phase-=1; }
        } else step_phase=0;
        if (p->rope>=0 && previous.rope==p->rope) {
            rope_phase+=fabsf(p->p[1]-previous.p[1]);
            if (rope_phase>=1) { player_cue(foot_right ? ROPE2 : ROPE1,p,"rope"); foot_right=!foot_right; rope_phase-=1; }
        } else rope_phase=0;
    }
    for (int i=0;i<a->count;++i) {
        if (a->list[i].health<actor_health[i] && a->list[i].hit_serial==p->attack_serial && p->attack_serial)
            player_cue(p->attack_kind==ATTACK_KICK ? KICK_HIT : PUNCH_HIT,p,"impact");
        actor_health[i]=a->list[i].health;
    }
    for (int i=0;i<object_count;++i) {
        const uint8_t *b=objects+8*i;
        const int event=u16(b), cue=u16(b+2), kind=u16(b+4);
        if (particle_cues && particle_cues[event]>=0) continue; // template; live slots own playback
        if (kind==FX_PICKUP) {
            const int j=pickup_index[i];
            if (j>=0 && a->taken[j] && !taken[j]) {
                float position[3]; events_position(e,event,position);
                play(cue,event,3,position,p,"pickup");
            }
            // Pickup playback follows the collection edge. Only lineage diagnostics
            // read visibility for this immutable kind of sound binding.
            if (!object_rearmed[i]) continue;
        }
        bool active=tree_enabled(e,event) && seen(p,e->objects[event].room),latched=active;
        if (kind==FX_BUMPER) {
            const uint32_t serial=(uint32_t)e->counter[event];
            uint32_t count=serial-object_serial[i];
            if (count>PLAYER_SUBSTEPS) { ++rejected;count=PLAYER_SUBSTEPS; }
            if (count) {
                int index=0;
                while (index<e->bumper_count && e->bumpers[index].event!=event) ++index;
                const bumper_audio_t *history=contact_history(index);
                for (uint32_t offset=0;offset<count;++offset) {
                    const uint32_t sequence=serial-count+1+offset;
                    const float *origin=history ? bumper_audio_origin(history,sequence) : NULL;
                    play(cue,event,2,origin ? origin : p->p,p,"bumper");
                }
            }
            object_serial[i]=serial;latched=false;
        } else if (kind!=FX_PICKUP) {
            if (kind==FX_TOUCH) active=active && e->inside[event];
            float position[3]; events_position(e,event,position);
            const bool looping=kind==FX_POINT && (u16(cue_at(cue)+2)&FX_LOOP);
            const bool needs=!object_active[i] || (looping && !owner_loop(event));
            latched=active;
            if (active && needs && !play(cue,event,kind==FX_POINT ? 1 : 2,position,p,"object") && looping) latched=false;
            if (!active && object_active[i]) stop_owner(event);
            for (int j=0;j<VOICES;++j) if (voices[j].open && voices[j].owner==event && !voices[j].end) {
                gains(cue_at(cue),position,p,&voices[j].left,&voices[j].right);
                if (!f32(cue_at(cue)+20)) mixer_ch_set_vol(FIRST_CHANNEL+j,voices[j].left,voices[j].right);
            }
        }
        object_active[i]=latched;
        if (object_rearmed[i]) {
            debugf("MR64 sfx rearm tick=%lu event=%d active=%d ready=%d loop=%d\n",(unsigned long)tick,event,active,latched,owner_loop(event));
            object_rearmed[i]=false;
        }
    }
    memcpy(taken,a->taken,(size_t)a->pickup_count*sizeof(bool));
    if (a->treasure_total>0 && a->treasure==a->treasure_total && previous_treasure<a->treasure)
        player_cue(ALL_TREASURE,p,"all_treasure");
    if (previous_lives>=0 && campaign->lives>previous_lives) player_cue(EXTRA_LIFE,p,"extra_life");
    previous_lives=campaign->lives; previous_treasure=a->treasure;
    for (int i=0;i<factory_count;++i) {
        const uint8_t *f=factories+20*i;
        const int event=u16(f);
        const bool active=e->counter[event] && tree_enabled(e,event) && seen(p,e->objects[event].room);
        if (audit_factories && active!=factory_active[i]) debugf("MR64SA %lu %d %d\n",(unsigned long)tick,i,active);
        factory_active[i]=active;
        factory_clock_t *clock=&factory_clocks[i]; const uint32_t before=clock->attempts;
        const uint32_t made=factory_clock_tick(clock,f32(f+4),u32(f+8),dt,active);
        for (uint32_t j=0;j<made;++j) {
            float position[3]; events_position(e,event,position);
            const int slot=play_slot(u16(f+2),event,0,position,p,"factory");
            if (slot>=0 && f32(f+16)>0) { voices[slot].finite=true; voices[slot].lifetime=f32(f+16); }
        }
        if (audit_factories && before!=clock->attempts)
            debugf("MR64SF %lu %d %lu %lu %lu %.6f\n",(unsigned long)tick,i,(unsigned long)clock->attempts,
                   (unsigned long)clock->products,(unsigned long)clock->random,clock->remaining);
    }
    for (int i=0;i<o->animations.binding_count;++i) {
        const animation_state_t *s=&o->animations.states[i];
        animation_cursor_t *old=&previous_animation[i];
        const int instance=u16(o->animations.data+16+20*o->animations.clip_count+16*i);
        const int actor=o->actor_of ? o->actor_of[instance] : -1;
        const int room=actor>=0 ? a->list[actor].room : o->bodies->list[instance].inst->room;
        if (seen(p,room) && s->definition!=0xffff) {
            for (int j=0;j<animation_count;++j) {
                const uint8_t *b=animations+8*j;
                const float frame=f32(b+4);
                if (u16(b)!=s->definition || !animations_crossed(s,old,frame)) continue;
                const float *position=actor>=0 ? a->list[actor].p : o->bodies->list[instance].now.t;
                play(u16(b+2),10000+instance,2,position,p,"animation");
            }
        }
        *old=(animation_cursor_t){s->revision,s->loops,s->frame};
    }
    previous=*p;
    used_contacts=0;
}
void effects_report(void) {
    uint32_t attempts=0,products=0;
    for (int i=0;i<factory_count;++i) { attempts+=factory_clocks[i].attempts; products+=factory_clocks[i].products; }
    debugf("MR64 sound factories attempts=%lu products=%lu lineage_resets=%lu\n",(unsigned long)attempts,(unsigned long)products,(unsigned long)lineage_resets);
    debugf("MR64 effects played=%lu stolen=%lu rejected=%lu\n",(unsigned long)played,(unsigned long)stolen,(unsigned long)rejected);
}

#ifdef MR64_ASSEMBLED
void effects_stage_close(void) {
    for (int i=0;i<VOICES;++i) close_voice(i);
    free(data); data=NULL;
    free(object_active); free(object_rearmed); free(object_serial);
    free(pickup_index); free(taken); free(actor_health); free(actor_generation);
    free(factory_clocks); free(factory_active); free(previous_animation); free(particle_cues);
    if (source_events) source_events->bumper_sound=NULL;
    free(bumper_contacts);bumper_contacts=NULL;used_contacts=contact_capacity=0;source_events=NULL;
}
#endif
