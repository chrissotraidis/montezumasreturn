// Synthetic PT02 clocks, independent visibility, recycling and fail-closed budget.
#include "../engine/particles.h"
#include "../engine/snapshot.h"
#include "../engine/scene_lights.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
void actors_passive_step_cached(actor_t *a,const world_t *w,float dt,scene_empty_region_t *cache) {
    (void)w;(void)cache;for(int k=0;k<3;++k)a->p[k]+=a->v[k]*dt;
}
void actors_bubble_step(actor_t *a,const world_t *w,float dt,scene_empty_region_t *cache,
                       float lift,const float impulse[3]) {
    for (int k=0;k<3;++k) a->v[k]+=impulse[k];
    a->v[1]+=lift*dt;
    actors_passive_step_cached(a,w,dt,cache);
}
void actors_strike_movable(actor_t *a,const player_t *p){(void)a;(void)p;}
int world_locate(const world_t *w,int room,const float p[3]){(void)w;(void)p;return room;}
void bodies_refresh(bodies_t *b){(void)b;}
static int failures;
#define CHECK(x) do{if(!(x)){++failures;printf("FAIL continuous line=%d\n",__LINE__);}}while(0)
static void integer(uint8_t *p,uint32_t v,int n){for(int k=0;k<n;++k)p[k]=(uint8_t)(v>>(8*(n-k-1)));}
static void real(uint8_t *p,float f){uint32_t v;memcpy(&v,&f,4);integer(p,v,4);}
static void checksum(uint8_t *p,size_t size){memset(p+12,0,4);integer(p+12,snapshot_crc(p,size),4);}
typedef struct { bool playing[2];int plays,stops,updates;float position[3]; } sound_capture_t;
static bool sound_capture(void *ctx,int command,int slot,int event,const float position[3],const player_t *player) {
    sound_capture_t *capture=ctx;(void)event;(void)player;
    CHECK(slot>=0 && slot<2);
    if(command==PARTICLE_SOUND_STOP) { capture->playing[slot]=false;++capture->stops;return false; }
    memcpy(capture->position,position,sizeof capture->position);
    if(command==PARTICLE_SOUND_PLAY) { capture->playing[slot]=true;++capture->plays; }
    else ++capture->updates;
    return capture->playing[slot];
}
int main(void){
    uint8_t raw[276]={0};memcpy(raw,"MR64PT02",8);integer(raw+8,1,2);integer(raw+10,2,2);real(raw+12,.1f);
    uint8_t *r=raw+16;integer(r+2,1,2);integer(r+6,2,2);real(r+8,.05f);real(r+20,.06f);real(r+24,1);real(r+36,2);
    for(int k=0;k<6;++k)real(r+72+4*k,1);
    integer(r+112,1,2);r[116]=ACTOR_MOVABLE;real(r+140,.1f);real(r+144,20);
    integer(r+220,PARTICLE_CONTINUOUS,4);integer(r+224,0xffff,2);integer(r+226,0xffff,2);
    object_instance_t instance[2]={ {.scale={1,1,1}}, {.scale={1,1,1}} };
    body_t body[2]={ {.inst=&instance[0],.scale=1,.also=1ull<<1,.before={{1,0,0,0,1,0,0,0,1},{3,4,5}}},
                     {.inst=&instance[1],.scale=1,.also=1ull<<2} };
    bodies_t bodies={.list=body,.count=2};world_t world={.bodies=&bodies,.room_count=4};
    event_object_t object[3]={{.instance=0,.parent=-1},{.instance=1,.parent=-1},{.instance=-1,.parent=1}};
    bool enabled[3]={true,true,true},inside[3]={0};int32_t counter[3]={1,1,1};
    events_t events={.objects=object,.object_count=3,.enabled=enabled,.inside=inside,.counter=counter};
    particles_t particles;CHECK(particles_init(&particles,raw,sizeof raw,&world,&events));
    player_t player={.seen={1},.seen_count=1};
    particle_emitter_t bubble_clock={0};
    actor_t bubble={0};
    particles_bubble_step(&bubble,&bubble_clock,&world,.02f,NULL);
    CHECK(bubble_clock.random==3596950572u && fabsf(bubble.v[0]-.3103427f)<1e-6f &&
          fabsf(bubble.v[1]-.10f)<1e-6f && fabsf(bubble.v[2]-.3499557f)<1e-6f);
    bubble.v[1]=1.0f;
    particles_bubble_step(&bubble,&bubble_clock,&world,.02f,NULL);
    CHECK(bubble.v[1]==1.0f);
    // Both factories may consume the same live pool. Keeping one factory out
    // of view must not reserve half the storage away from the other one.
    uint8_t shared_raw[536];memcpy(shared_raw,raw,sizeof raw);memcpy(shared_raw+276,raw+16,260);
    integer(shared_raw+8,2,2);integer(shared_raw+276,1,2);
    particles_t shared;CHECK(particles_init(&shared,shared_raw,sizeof shared_raw,&world,&events));
    bool shared_room=true;for(int tick=0;tick<20 && shared_room;++tick)shared_room=particles_tick(&shared,&player,.016f);
    CHECK(!shared_room && shared.active==2 && shared.emitters[0].produced==2 && !shared.emitters[1].produced && shared.rejected==1);
    world.particles=&particles;
    CHECK(particles_tick(&particles,&player,.016f) && particles.births==1 && particles.active==1);
    CHECK(particles.list[0].body.p[0]==4 && particles.list[0].remaining==.06f);
    const float timer=particles.emitters[0].timer;
    player.seen[0]=2;CHECK(particles_tick(&particles,&player,.016f));
    CHECK(particles.list[0].body.p[0]>4 && particles.list[0].remaining<.06f && particles.emitters[0].timer==timer);
    const particle_t frozen=particles.list[0];player.seen[0]=3;
    CHECK(particles_tick(&particles,&player,.05f) && !memcmp(&frozen,&particles.list[0],sizeof frozen) && particles.emitters[0].timer==timer);
    // More total births than the configured simultaneous budget must work.
    particles_reset(&particles);player.seen[0]=0;
    for(int tick=0;tick<200;++tick)CHECK(particles_tick(&particles,&player,.016f));
    CHECK(particles.births>50 && particles.peak<=2 && particles.expired>50 && particles.rejected==0);
    player.rope=-1;player.health=1;
    actors_t actors={0};animations_t animations={0};campaign_t campaign={.lives=3,.initial_lives=3};
    snapshot_state_t state={&world,&events,&actors,&animations,&campaign,&player,0x12345678};
    static uint8_t saved[SNAPSHOT_MAX],expected[SNAPSHOT_MAX],actual[SNAPSHOT_MAX];
    int first=0;while(first<particles.capacity && particles.list[first].remaining<=0)++first;
    CHECK(first<particles.capacity);
    const size_t size=snapshot_write(&state,41,saved,sizeof saved);CHECK(size>SNAPSHOT_HEADER && (saved[39]&32));
    for(int tick=0;tick<20;++tick)CHECK(particles_tick(&particles,&player,.016f));
    const size_t later=snapshot_write(&state,41,expected,sizeof expected);CHECK(later>SNAPSHOT_HEADER);
    particles_clear(&particles);particles.emitters[0].timer=.01f;particles.emitters[0].produced=0;
    particles.query_cache[0].valid=true;uint32_t generation=0;
    CHECK(snapshot_read(&state,saved,size,&generation) && generation==41);
    CHECK(particles.active>0 && particles.emitters[0].produced>particles.defs[0].maximum && !particles.query_cache[0].valid);
    CHECK(!particles.list[first].sound.active && particles.list[first].body.def==&particles.defs[0].physical);
    CHECK(snapshot_write(&state,41,actual,sizeof actual)==size && !memcmp(saved,actual,size));
    for(int tick=0;tick<20;++tick)CHECK(particles_tick(&particles,&player,.016f));
    CHECK(snapshot_write(&state,41,actual,sizeof actual)==later && !memcmp(expected,actual,later));
    // Checksum-valid malformed sparse records must fail without changing state.
    particles_clear(&particles);const size_t empty=snapshot_write(&state,41,actual,sizeof actual);
    CHECK(size>empty && (size-empty)%152==0);
    const size_t first_record=empty-1; // sparse records precede the final fall-view byte
    CHECK(snapshot_read(&state,saved,size,NULL));
    const size_t current=snapshot_write(&state,41,expected,sizeof expected);
    for(int fault=0;fault<16;++fault) {
        memcpy(actual,saved,size);
        switch(fault) {
        case 0: integer(actual+first_record,particles.capacity,2);break;
        case 1: integer(actual+first_record+2,particles.count,2);break;
        case 2: real(actual+first_record+4,0);break;
        case 3: real(actual+first_record+4,particles.defs[0].lifetime+1);break;
        case 4: integer(actual+first_record+4,0x7fc00000,4);break; // quiet NaN
        case 5: real(actual+first_record+8,0);break;
        case 6: actual[first_record+20]=2;break; // invalid boolean
        case 7: actual[first_record+60]=0;break; // dead body in live slot
        case 8: integer(actual+first_record+58,world.room_count,2);break;
        case 9: actual[39]&=(uint8_t)~32u;break;
        case 10: integer(actual+first_record-16,particles.capacity+1,2);break; // active
        case 11: integer(actual+first_record-2,0,2);break; // peak below active
        case 12: integer(actual+first_record+4,0x7f800001,4);break; // signaling NaN
        case 13: integer(actual+first_record+4,0x7f800000,4);break; // infinity
        case 14: actual[first_record+21]=1;break; // orphan pending request
        case 15: real(actual+first_record+22,.01f);break; // inactive clock
        }
        checksum(actual,size);
        CHECK(!snapshot_read(&state,actual,size,NULL));
        CHECK(snapshot_write(&state,41,actual,sizeof actual)==current && !memcmp(expected,actual,current));
    }
    if(particles.active>1) {
        memcpy(actual,saved,size);memcpy(actual+first_record+152,actual+first_record,2);
        checksum(actual,size);CHECK(!snapshot_read(&state,actual,size,NULL));
        CHECK(snapshot_write(&state,41,actual,sizeof actual)==current && !memcmp(expected,actual,current));
    }
    // Independent masks can retain hidden products indefinitely. Budget
    // exhaustion must be explicit and must never overwrite a live product.
    particles.defs[0].lifetime=1;particles_reset(&particles);player.seen[0]=1;
    bool accepted=true;for(int tick=0;tick<20 && accepted;++tick)accepted=particles_tick(&particles,&player,.016f);
    CHECK(!accepted && particles.rejected==1 && particles.births==2 && particles.active==2);
    CHECK(particles.list[0].body.p[0]==4 && particles.list[0].remaining==1);
    // Sprite frames face the view instead of inheriting physical spin.
    const particle_t sprite={.body={.p={3,4,5},.yaw=2,.pitch=1},.scale={2,2,2}};
    xform_t frame;const float view[3]={0,0,-1};
    sprite_axes_t axes; sprite_set_axes(&axes,view);
    CHECK(particles_sprite_frame_with_axes(&sprite,&axes,&frame));
    const float identity[9]={2,0,0,0,2,0,0,0,2};
    for(int k=0;k<9;++k)CHECK(fabsf(frame.r[k]-identity[k])<.000001f);
    CHECK(!memcmp(frame.t,sprite.body.p,sizeof frame.t));
    for(int yaw=0;yaw<32;++yaw) for(int pitch=-7;pitch<=7;++pitch) {
        const float y=yaw*.2f,p=pitch*.2f;
        const float direction[3]={sinf(y)*cosf(p),sinf(p),-cosf(y)*cosf(p)};
        sprite_set_axes(&axes,direction);
        CHECK(particles_sprite_frame_with_axes(&sprite,&axes,&frame));
        xform_t direct;
        CHECK(particles_sprite_frame(&sprite,direction,&direct));
        CHECK(!memcmp(&direct,&frame,sizeof frame));
        for(int row=0;row<3;++row) for(int col=0;col<3;++col) {
            float dot=0;for(int k=0;k<3;++k)dot+=frame.r[3*k+row]*frame.r[3*k+col];
            CHECK(fabsf(dot-(row==col ? 4 : 0))<.00001f);
        }
        for(int k=0;k<3;++k)CHECK(fabsf(frame.r[3*k+2]+2*direction[k])<.000001f);
    }
    particle_t invalid_sprite=sprite;invalid_sprite.scale[1]=1;
    CHECK(!particles_sprite_frame_with_axes(&invalid_sprite,&axes,&frame));
    const float singular[3]={0,1,0};sprite_set_axes(&axes,singular);
    CHECK(!particles_sprite_frame_with_axes(&sprite,&axes,&frame));
    integer(r+220,PARTICLE_CONTINUOUS|PARTICLE_SPRITE,4);
    particles_t sprite_pool;CHECK(particles_init(&sprite_pool,raw,sizeof raw,&world,&events));
    real(r+76,2);particles_t uneven;CHECK(!particles_init(&uneven,raw,sizeof raw,&world,&events));real(r+76,1);
    // Child-effect bindings remain rejected until scene hooks are integrated.
    integer(r+224,0,2);particles_t invalid;CHECK(!particles_init(&invalid,raw,sizeof raw,&world,&events));
    // Delayed child sound: own each live slot, queue on activation, cancel on
    // hiding, and restore an in-flight request without starting a fresh delay.
    integer(r+224,2,2);real(r+228,.05f);real(r+8,5);real(r+20,.2f);
    particles_t sounds;CHECK(particles_init(&sounds,raw,sizeof raw,&world,&events));
    player.seen[0]=0;CHECK(!particles_tick(&sounds,&player,.016f)); // explicit missing backend
    sound_capture_t capture={0};particles_bind_sound(&sounds,sound_capture,&capture);
    CHECK(particles_tick(&sounds,&player,.016f) && sounds.active==1 && !sounds.list[0].sound.active);
    for(int tick=0;tick<2;++tick)CHECK(particles_tick(&sounds,&player,.016f));
    CHECK(sounds.list[0].sound.pending && capture.plays==0);
    const size_t queued=snapshot_write(&state,49,saved,sizeof saved);CHECK(queued>SNAPSHOT_HEADER);
    for(int tick=0;tick<2;++tick)CHECK(particles_tick(&sounds,&player,.016f));
    CHECK(!sounds.list[0].sound.pending && sounds.list[0].sound.elapsed==.05f && capture.plays==1);
    CHECK(fabsf(capture.position[0]-(sounds.list[0].body.p[0]-.032f))<.00001f); // preceding physical pose
    const size_t mature=snapshot_write(&state,49,expected,sizeof expected);CHECK(mature>SNAPSHOT_HEADER);
    particles_clear(&sounds);CHECK(capture.stops==1 && !capture.playing[0]);
    CHECK(snapshot_read(&state,saved,queued,NULL) && sounds.list[0].sound.pending);
    for(int tick=0;tick<2;++tick)CHECK(particles_tick(&sounds,&player,.016f));
    CHECK(capture.plays==2);
    CHECK(snapshot_write(&state,49,actual,sizeof actual)==mature && !memcmp(expected,actual,mature));
    CHECK(particles_tick(&sounds,&player,.016f) && capture.plays==2); // existing voice
    capture.playing[0]=false;CHECK(particles_tick(&sounds,&player,.016f) && capture.plays==3);
    const float remaining=sounds.list[0].remaining;player.seen[0]=3;
    CHECK(particles_tick(&sounds,&player,.05f) && !sounds.list[0].sound.active && !capture.playing[0]);
    CHECK(sounds.list[0].remaining==remaining && capture.stops==2);
    player.seen[0]=0;CHECK(particles_tick(&sounds,&player,.016f) && sounds.list[0].sound.pending && capture.plays==3);
    for(int tick=0;tick<3;++tick)CHECK(particles_tick(&sounds,&player,.016f));
    CHECK(capture.plays==4);
    for(int tick=0;tick<5;++tick)CHECK(particles_tick(&sounds,&player,.016f));
    CHECK(sounds.active==0 && !capture.playing[0] && capture.stops==3);
    integer(r+226,2,2);particles_t light_missing;CHECK(!particles_init(&light_missing,raw,sizeof raw,&world,&events));
    // Live child light: white/inactive birth, preceding physical pose, hidden
    // freeze, home-only affected room and exact sparse-save continuation.
    integer(r+224,0xffff,2);real(r+20,1);real(r+232,100);real(r+252,-1);
    particles_t lights;CHECK(particles_init(&lights,raw,sizeof raw,&world,&events) && lights.lighting);
    const particle_emitter_t unbound=lights.emitters[0];
    CHECK(!particles_tick(&lights,&player,.016f) && !lights.births && !memcmp(&unbound,lights.emitters,sizeof unbound));
    light_keys_t keys={.period=.064f,.count=2,.colors={{1,0,0},{0,1,0}}};
    light_keys_t invalid_keys=keys;invalid_keys.period=0;
    CHECK(!particles_bind_light(&lights,0,&invalid_keys) && !lights.defs[0].light_keys.count);
    uint8_t light_table[124]={0};memcpy(light_table,"MR64PL01",8);integer(light_table+8,1,2);
    integer(light_table+16,2,2);integer(light_table+20,2,4);real(light_table+24,.064f);
    real(light_table+28,1);real(light_table+44,1);
    for(int fault=0;fault<10;++fault){
        uint8_t malformed[124];memcpy(malformed,light_table,sizeof malformed);
        switch(fault){
        case 0: malformed[10]=1;break;
        case 1: integer(malformed+16,0,2);break; // unused event
        case 2: malformed[18]=1;break;
        case 3: integer(malformed+20,0,4);break;
        case 4: integer(malformed+20,9,4);break;
        case 5: real(malformed+24,0);break;
        case 6: integer(malformed+24,0x7f800001u,4);break;
        case 7: real(malformed+28,-1);break;
        case 8: integer(malformed+28,0x7fc00000u,4);break;
        case 9: real(malformed+52,1);break; // unused key must be zero
        }
        CHECK(!particles_bind_light_table(&lights,malformed,sizeof malformed) && !lights.defs[0].light_keys.count);
    }
    CHECK(!particles_bind_light_table(&lights,light_table,sizeof light_table-1));
    uint8_t duplicate[232];memcpy(duplicate,light_table,sizeof light_table);
    memcpy(duplicate+124,light_table+16,108);integer(duplicate+8,2,2);
    CHECK(!particles_bind_light_table(&lights,duplicate,sizeof duplicate) && !lights.defs[0].light_keys.count);
    integer(duplicate+124,0,2); // valid but unreferenced second descriptor
    CHECK(!particles_bind_light_table(&lights,duplicate,sizeof duplicate) && !lights.defs[0].light_keys.count);
    integer(duplicate+132,0x7f800001u,4); // invalid final descriptor, no partial bind
    CHECK(!particles_bind_light_table(&lights,duplicate,sizeof duplicate) && !lights.defs[0].light_keys.count);
    CHECK(particles_bind_light_table(&lights,light_table,sizeof light_table));player.seen[0]=0;
    CHECK(!memcmp(&lights.defs[0].light_keys,&keys,sizeof keys));
    CHECK(particles_tick(&lights,&player,.016f) && lights.active==1);
    particle_t *lit=&lights.list[0];light_point_t point={0};
    CHECK(!lit->light.active && lit->light.clock==0 && lit->light.color[0]==1 && lit->light.color[1]==1 && lit->light.color[2]==1);
    CHECK(lit->light.position[0]==4 && lit->light.position[1]==3 && lit->light.position[2]==5);
    CHECK(!particles_light_point(&lights,0,0,&point));
    CHECK(!particles_bind_light(&lights,0,&keys)); // no controller replacement while live
    CHECK(particles_tick(&lights,&player,.016f) && lit->light.active && lit->light.clock==.016f);
    CHECK(lit->light.color[0]==.5f && lit->light.color[1]==.5f && lit->light.color[2]==0);
    CHECK(fabsf(lit->light.position[0]-(lit->body.p[0]-.032f))<.00001f);
    CHECK(particles_light_point(&lights,0,0,&point) && point.intensity==100 && point.position[1]==3);
    CHECK(!particles_light_point(&lights,0,2,&point)); // product additional room does not extend light influence
    light_candidate_t pooled_candidate;CHECK(particles_light_candidate(&lights,0,&pooled_candidate));
    CHECK(pooled_candidate.active && pooled_candidate.home==0 && pooled_candidate.affected==1 && !pooled_candidate.override_rooms);
    lights.defs[0].light_intensity=0;
    CHECK(particles_light_candidate(&lights,0,&pooled_candidate) && pooled_candidate.light.intensity==0);
    CHECK(!particles_light_point(&lights,0,0,&point));lights.defs[0].light_intensity=100;
    const particle_light_t before_hidden=lit->light;player.seen[0]=3;
    CHECK(particles_tick(&lights,&player,.05f) && !lit->light.active);
    CHECK(lit->light.clock==before_hidden.clock && !memcmp(lit->light.position,before_hidden.position,12) && !memcmp(lit->light.color,before_hidden.color,12));
    CHECK(!particles_light_point(&lights,0,0,&point));
    const size_t lit_size=snapshot_write(&state,61,saved,sizeof saved);CHECK(lit_size>SNAPSHOT_HEADER && (saved[39]&64));
    player.seen[0]=0;for(int tick=0;tick<8;++tick)CHECK(particles_tick(&lights,&player,.016f));
    const size_t lit_later=snapshot_write(&state,61,expected,sizeof expected);CHECK(lit_later==lit_size);
    particles_clear(&lights);CHECK(!particles_light_point(&lights,0,0,&point));
    const size_t lit_empty=snapshot_write(&state,61,actual,sizeof actual);CHECK(lit_size-lit_empty==181);
    CHECK(snapshot_read(&state,saved,lit_size,NULL));
    CHECK(snapshot_write(&state,61,actual,sizeof actual)==lit_size && !memcmp(actual,saved,lit_size));
    player.seen[0]=0;for(int tick=0;tick<8;++tick)CHECK(particles_tick(&lights,&player,.016f));
    CHECK(snapshot_write(&state,61,actual,sizeof actual)==lit_later && !memcmp(actual,expected,lit_later));
    const size_t lit_record=lit_empty-1;
    for(int fault=0;fault<9;++fault){
        memcpy(actual,saved,lit_size);
        switch(fault){
        case 0: actual[39]&=(uint8_t)~64u;break;
        case 1: actual[lit_record+152]=2;break;
        case 2: real(actual+lit_record+153,keys.period);break;
        case 3: real(actual+lit_record+153,-.01f);break;
        case 4: integer(actual+lit_record+153,0x7f800001u,4);break;
        case 5: real(actual+lit_record+157,-1);break;
        case 6: integer(actual+lit_record+157,0x7fc00000u,4);break;
        case 7: integer(actual+lit_record+169,0x7f800001u,4);break;
        case 8: integer(actual+lit_record+169,0x7f800000u,4);break;
        }
        checksum(actual,lit_size);CHECK(!snapshot_read(&state,actual,lit_size,NULL));
        CHECK(snapshot_write(&state,61,actual,sizeof actual)==lit_later && !memcmp(actual,expected,lit_later));
    }
    // Shared ordering interleaves static IDs 0/1 with reserved pool IDs 2/3.
    particles_clear(&lights);uint16_t order_storage[4];light_order_t order;
    CHECK(lights_order_init(&order,order_storage,4));
    CHECK(lights_order_set(&order,1,true) && lights_order_set(&order,0,true));
    CHECK(!particles_bind_light_order(&lights,&order,3));
    CHECK(particles_bind_light_order(&lights,&order,2));
    particles_reset(&lights);player.seen[0]=0;
    CHECK(order.count==2 && order.ids[0]==1 && order.ids[1]==0);
    CHECK(particles_tick(&lights,&player,.016f) && order.count==2); // inactive birth
    CHECK(particles_tick(&lights,&player,.016f) && order.count==3 && order.ids[2]==2);
    CHECK(lights_order_set(&order,2,false));const particle_t ordered_before=lights.list[0];
    CHECK(!particles_tick(&lights,&player,.016f) && !memcmp(&ordered_before,&lights.list[0],sizeof ordered_before));
    CHECK(lights_order_set(&order,2,true));
    player.seen[0]=3;CHECK(particles_tick(&lights,&player,.016f) && order.count==2);
    player.seen[0]=0;CHECK(particles_tick(&lights,&player,.016f) && order.count==3 && order.ids[2]==2);
    CHECK(lights_order_set(&order,1,false) && lights_order_set(&order,1,true));
    CHECK(order.ids[0]==0 && order.ids[1]==2 && order.ids[2]==1);
    const size_t ordered_size=snapshot_write(&state,71,saved,sizeof saved);CHECK(ordered_size>SNAPSHOT_HEADER && (saved[39]&128));
    for(int tick=0;tick<8;++tick)CHECK(particles_tick(&lights,&player,.016f));
    const size_t ordered_later=snapshot_write(&state,71,expected,sizeof expected);CHECK(ordered_later==ordered_size);
    particles_clear(&lights);CHECK(order.count==2 && order.ids[0]==0 && order.ids[1]==1);
    CHECK(lights_order_set(&order,0,false));
    CHECK(snapshot_read(&state,saved,ordered_size,NULL));
    CHECK(order.count==3 && order.ids[0]==0 && order.ids[1]==2 && order.ids[2]==1);
    CHECK(snapshot_write(&state,71,actual,sizeof actual)==ordered_size && !memcmp(saved,actual,ordered_size));
    for(int tick=0;tick<8;++tick)CHECK(particles_tick(&lights,&player,.016f));
    CHECK(snapshot_write(&state,71,actual,sizeof actual)==ordered_later && !memcmp(expected,actual,ordered_later));
    const size_t order_record=ordered_size-13; // six-byte header + three u16 IDs + final fall-view byte
    for(int fault=0;fault<8;++fault){
        memcpy(actual,saved,ordered_size);
        switch(fault){
        case 0: actual[39]&=(uint8_t)~128u;break;
        case 1: integer(actual+order_record,5,2);break;
        case 2: integer(actual+order_record+2,1,2);break;
        case 3: integer(actual+order_record+4,5,2);break;
        case 4: integer(actual+order_record+6,4,2);break;
        case 5: integer(actual+order_record+8,0,2);break; // duplicate, missing active particle
        case 6: integer(actual+order_record+8,3,2);break; // inactive reserved slot
        case 7: integer(actual+order_record+6,3,2);break; // active plus unoccupied reserved slot
        }
        checksum(actual,ordered_size);CHECK(!snapshot_read(&state,actual,ordered_size,NULL));
        CHECK(snapshot_write(&state,71,actual,sizeof actual)==ordered_later && !memcmp(expected,actual,ordered_later));
    }
    for(int tick=0;tick<80;++tick)CHECK(particles_tick(&lights,&player,.016f));
    CHECK(!lights.active && order.count==2 && order.ids[0]==0 && order.ids[1]==1);
    // Save static controllers and pooled lights against ONE shared order.
    scene_light_def_t scene_defs[2]={ {.event=0,.home=0,.affected=1,.fraction=1,.intensity=3}, {.event=1,.home=1,.affected=2,.fraction=1,.intensity=4} };
    scene_light_state_t scene_states[2]={0};
    for(unsigned i=0;i<2;++i){
        scene_states[i].candidate=(light_candidate_t){.home=(int)i,.affected=1ull<<i,.active=true,.light={.intensity=3+i}};
        scene_states[i].fraction=1;scene_states[i].target=1;scene_states[i].flicker.value=1;
        for(unsigned k=0;k<3;++k)scene_states[i].color[k]=1;
        lights_color_reset(&scene_states[i].program);
    }
    scene_lights_t scene={.defs=scene_defs,.states=scene_states,.count=2,.rooms=4,.events=3,
        .order=order,.asset_id=0x31415926,.random=27,.initial_random=1};
    lights.light_order=&scene.order;world.scene_lights=&scene;
    particles_reset(&lights);player.seen[0]=0;
    CHECK(particles_tick(&lights,&player,.016f) && particles_tick(&lights,&player,.016f));
    CHECK(lights.active==1 && scene.order.count==3);
    scene_states[0].fraction=.5f;scene_states[0].target=0;scene_states[0].rate=-.5f;scene_states[0].fading=true;
    scene_states[0].candidate.light.position[0]=13;
    const size_t combined=snapshot_write(&state,81,saved,sizeof saved);CHECK(combined>SNAPSHOT_HEADER && saved[38]==1 && (saved[39]&128));
    world.scene_lights=NULL;const size_t before_scene=snapshot_write(&state,81,actual,sizeof actual);world.scene_lights=&scene;
    CHECK(before_scene && combined>before_scene);
    const scene_light_state_t remembered=scene_states[0];
    particles_clear(&lights);scene_states[0].fraction=99;scene_states[0].candidate.active=false;scene.random=91;
    CHECK(lights_order_set(&scene.order,0,false));
    CHECK(snapshot_read(&state,saved,combined,NULL) && scene.random==27 && lights.active==1 && scene.order.count==3);
    CHECK(!memcmp(&remembered,&scene_states[0],sizeof remembered));
    CHECK(snapshot_write(&state,81,actual,sizeof actual)==combined && !memcmp(saved,actual,combined));
    memcpy(expected,saved,combined);
    // Shared-order IDs were validated in the particle section; the scene
    // section must reject a contradictory static activation bit too.
    const size_t scene_record=before_scene+45;
    expected[scene_record+2]=0;checksum(expected,combined);
    CHECK(!snapshot_read(&state,expected,combined,NULL));
    CHECK(snapshot_write(&state,81,actual,sizeof actual)==combined && !memcmp(saved,actual,combined));
    printf("MR64 shared scene snapshot bytes=%u extra=%u\n",(unsigned)combined,(unsigned)(combined-before_scene));
    // Native Cat Caves can accumulate 82 hidden live products in three minutes.
    // This synthetic visibility fixture exercises that count without injecting
    // saved poses or claiming a full-level native/ROM comparison.
    world.scene_lights=NULL;integer(raw+10,128,2);integer(r+6,128,2);real(r+8,.05f);
    particles_t accumulated;CHECK(particles_init(&accumulated,raw,sizeof raw,&world,&events));
    CHECK(particles_bind_light(&accumulated,0,&keys));player.seen[0]=1;
    const size_t accumulated_empty=snapshot_write(&state,91,actual,sizeof actual);
    for(int tick=0;tick<300 && accumulated.active<82;++tick)CHECK(particles_tick(&accumulated,&player,.016f));
    CHECK(accumulated.active==82 && accumulated.births==82 && !accumulated.expired);
    for(int slot=0;slot<82;++slot)CHECK(accumulated.list[slot].remaining==1 && accumulated.list[slot].body.p[0]==4);
    accumulated.list[0].body.pitch=-0.0f; // signed zero is stored, never omitted
    accumulated.list[81].body.yaw=0x1p-140f; // subnormal bits also survive
    const size_t accumulated_size=snapshot_write(&state,91,saved,sizeof saved);
    CHECK(accumulated_size>SNAPSHOT_HEADER && accumulated_size<SNAPSHOT_DENSE_LIMIT && (saved[38]&4));
#ifdef CONTINUOUS_CHECKPOINT
    CHECK(CONTINUOUS_CHECKPOINT(&state,saved,accumulated_size));
#endif
    CHECK(!snapshot_write(&state,91,actual,accumulated_size-1));
    for(int tick=0;tick<20;++tick)CHECK(particles_tick(&accumulated,&player,.016f));
    const size_t accumulated_later=snapshot_write(&state,91,expected,sizeof expected);
    particles_clear(&accumulated);CHECK(snapshot_read(&state,saved,accumulated_size,NULL));
    CHECK(accumulated.active==82 && accumulated.extent==82 && accumulated.births==82);
    uint32_t signed_zero;memcpy(&signed_zero,&accumulated.list[0].body.pitch,4);CHECK(signed_zero==0x80000000u);
    uint32_t subnormal;memcpy(&subnormal,&accumulated.list[81].body.yaw,4);CHECK(subnormal==0x200u);
    CHECK(snapshot_write(&state,91,actual,sizeof actual)==accumulated_size && !memcmp(saved,actual,accumulated_size));
    for(int tick=0;tick<20;++tick)CHECK(particles_tick(&accumulated,&player,.016f));
    CHECK(snapshot_write(&state,91,actual,sizeof actual)==accumulated_later && !memcmp(expected,actual,accumulated_later));
    size_t path_bytes=0;
    if(saved[39]&8)for(int i=0;i<bodies.count;++i)path_bytes+=(3-body[i].inst->path_count)*8;
    const size_t first_mask=accumulated_empty-1-path_bytes+4;
    for(int fault=0;fault<5;++fault){
        memcpy(actual,saved,accumulated_size);
        switch(fault){
        case 0: actual[first_mask]=0x80;break; // unknown mask bit
        case 1: real(actual+first_mask+1,0);break; // explicitly stored +0
        case 2: integer(actual+first_mask+1,0x7f800001u,4);break;
        case 3: actual[38]&=(uint8_t)~4u;break; // missing codec feature
        case 4: actual[39]&=(uint8_t)~32u;break; // compact requires continuous state
        }
        checksum(actual,accumulated_size);CHECK(!snapshot_read(&state,actual,accumulated_size,NULL));
        CHECK(snapshot_write(&state,91,actual,sizeof actual)==accumulated_later && !memcmp(expected,actual,accumulated_later));
    }
    // The storage budget is explicit: reaching it never overwrites a live slot.
    bool room_left=true;for(int tick=0;tick<500 && room_left;++tick)room_left=particles_tick(&accumulated,&player,.016f);
    CHECK(!room_left && accumulated.active==128 && accumulated.births==128 && accumulated.rejected==1);
    CHECK(accumulated.list[0].remaining==1 && accumulated.list[0].body.p[0]==4);
    printf("MR64 hidden accumulation snapshot products=82 bytes=%u dense=%u pool_bytes=%u\n",
        (unsigned)accumulated_size,(unsigned)(accumulated_empty+82*181),(unsigned)(128*sizeof(particle_t)));
    // Select path, scene and particle compaction together, sharing one light order.
    particles_clear(&accumulated);world.scene_lights=&scene;
    uint16_t large_order[130];CHECK(lights_order_init(&scene.order,large_order,130));
    CHECK(lights_order_set(&scene.order,0,true) && lights_order_set(&scene.order,1,true));
    CHECK(particles_bind_light_order(&accumulated,&scene.order,2));
    for(int tick=0;tick<300 && accumulated.active<82;++tick)CHECK(particles_tick(&accumulated,&player,.016f));
    const size_t all_compact=snapshot_write(&state,101,saved,sizeof saved);
    CHECK(all_compact>SNAPSHOT_HEADER && all_compact<SNAPSHOT_DENSE_LIMIT);
    CHECK((saved[38]&7)==7 && (saved[39]&136)==136);
    const scene_light_state_t large_scene=scene_states[0];
    particles_clear(&accumulated);scene_states[0].fraction=99;scene.random=99;
    CHECK(snapshot_read(&state,saved,all_compact,NULL) && accumulated.active==82 && scene.order.count==2);
    CHECK(!memcmp(&large_scene,&scene_states[0],sizeof large_scene));
    CHECK(snapshot_write(&state,101,actual,sizeof actual)==all_compact && !memcmp(saved,actual,all_compact));
    printf("MR64 combined compact products=82 bytes=%u features=%u\n",(unsigned)all_compact,(unsigned)saved[38]*256+saved[39]);
    puts(failures ? "FAIL continuous particles" : "ok continuous particles");return failures?1:0;
}
