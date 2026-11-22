// Synthetic activation/visibility schedule through the production particle and
// effects paths. Audio assets are supplied privately; this is not gameplay.
#include "../particles.h"
#include "../effects.h"
#include "../music.h"
#include "../harness.h"
#include <string.h>
void actors_passive_step_cached(actor_t *a,const world_t *w,float dt,scene_empty_region_t *cache){(void)a;(void)w;(void)dt;(void)cache;}
void actors_strike_movable(actor_t *a,const player_t *p){(void)a;(void)p;}
int world_locate(const world_t *w,int room,const float p[3]){(void)w;(void)p;return room;}
void events_position(const events_t *e,int event,float out[3]){memcpy(out,e->objects[event].pos,3*sizeof(float));}
bool animations_crossed(const animation_state_t *state,const animation_cursor_t *previous,float frame){(void)state;(void)previous;(void)frame;return false;}
int main(void) {
    harness_init("particle audio lifecycle");
    dfs_init(DFS_DEFAULT_LOCATION);rdpq_init();
    if(!music_init("rom:/music.bin",2))harness_done("fail particle audio init");
    object_instance_t instance[2]={ {.scale={1,1,1}}, {.scale={1,1,1}} };
    body_t body[2]={ {.inst=&instance[0],.scale=1,.before={{1,0,0,0,1,0,0,0,1},{0,0,0}}}, {.inst=&instance[1],.scale=1} };
    bodies_t bodies={.list=body,.count=2};world_t world={.bodies=&bodies,.room_count=2};
    event_object_t object[3]={{.instance=0,.parent=-1},{.instance=1,.parent=-1},{.instance=-1,.parent=1}};
    bool enabled[3]={true,true,true},inside[3]={0};int32_t counter[3]={1,1,1};
    events_t events={.objects=object,.object_count=3,.enabled=enabled,.inside=inside,.counter=counter};
    particles_t particles;int bytes;uint8_t *raw=asset_load("rom:/particles.bin",&bytes);
    if(!particles_init(&particles,raw,bytes,&world,&events))harness_done("fail particle audio metadata");
    actors_t actors={0};objects_t objects={.actors=&actors,.particles=&particles};
    campaign_t campaign={.lives=3};player_t player={.p={0,0,10},.health=1,.rope=-1,.seen_count=1,.seen={0}};
    if(!effects_init("rom:/effects.bin",&objects,&events))harness_done("fail particle audio effects");
    effects_reset(&player,&actors);
    const uint32_t frames=(uint32_t)audio_get_frequency()*6;
    int16_t *capture=malloc(4u*frames);if(!capture)harness_done("fail particle audio capture allocation");
    music_capture(capture,frames);music_pump();
    uint32_t due=(uint32_t)get_ticks_us();
    for(int tick=0;tick<360;++tick) {
        while((int32_t)((uint32_t)get_ticks_us()-due)<0)music_pump();
        due+=16000;
        player.seen[0]=(tick>=90 && tick<100) || (tick>=240 && tick<300) ? 1 : 0;
        player.p[2]=tick>=200 && tick<240 ? 50 : 10;
        if(!particles_tick(&particles,&player,.016f))harness_done("fail particle audio step");
        effects_tick(&objects,&player,&events,&actors,&campaign,.016f);music_pump();
        if(tick==89 || tick==99 || tick==199 || tick==239 || tick==299 || tick==359)
            debugf("MR64 particle audio tick=%d pending=%d elapsed=%.9g pcm=%llu\n",tick,particles.list[0].sound.pending,
                   particles.list[0].sound.elapsed,(unsigned long long)music_frames());
    }
    particles_clear(&particles);effects_report();music_report();music_dump_capture();
    harness_done("ok particle audio lifecycle");
}
