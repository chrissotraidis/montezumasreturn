// Synthetic snapshot protocol tests; no disc data or gameplay evidence.
#include "snapshot.h"
#include "particles.h"
#include <stdio.h>
#include <math.h>
#include <string.h>

// Derived-transform behavior is covered separately using real private assets.
void bodies_refresh(bodies_t *b) { (void)b; }

static int check(bool condition,const char *what) {
    if (!condition) fprintf(stderr,"FAIL %s\n",what);
    return condition ? 0 : 1;
}
int main(void) {
    body_t body={.awake=true,.enabled=true,.on={true,false,true},.dir={1,-1,0},
                 .theta={1,2,3},.linear={4,5,6}};
    bodies_t bodies={.list=&body,.count=1};
    particle_emitter_def_t emitter_def={.period=.01f,.delay=.01f,.maximum=20};
    particle_emitter_t emitter={.timer=.007f,.random=0xdeadbeef,.produced=7};
    particle_t transient={.remaining=1};
    scene_empty_region_t query_cache={.valid=true};
    particles_t particles={.defs=&emitter_def,.emitters=&emitter,.list=&transient,.count=1,.capacity=1,.active=1,.extent=1,
                           .query_cache=&query_cache,.query_capacity=1};
    world_t world={.bodies=&bodies,.room_count=2,.particles=&particles};
    bool enabled[1]={true},inside[1]={true},taken[2]={true,false};
    int32_t counter[1]={-17};
    events_t events={.object_count=1,.action_count=3,.enabled=enabled,.inside=inside,
                     .counter=counter,.pending_count=1,.pending={{2,.375f}},
                     .points=1234,.checkpoint=true,.fired=987};
    actor_t actor={.p={3,4,5},.v={6,7,8},.yaw=.5f,.health=2.5f,.room=1,
                   .alive=true,.awake=true,.grounded=true,.cooldown=.7f,.stun=.1f,
                   .repulsion={1,2,3},.friction_normal={0,1,0},.bounce_impulse={4,5,6},.pitch=.2f,.pitch_rate=5,.yaw_rate=6,.clock=23,.bitten=2,.hit_serial=0xfedcba98,.generation=7,.death_remaining=.375f,.death_elapsed=1.325f};
    actors_t actors={.list=&actor,.count=1,.taken=taken,.pickup_count=2,.treasure=1,.treasure_total=2,.rope_count=1};
    animation_state_t animation={.clip=1,.role=ANIM_HIT,.seconds=.375f,.definition=1,
                                 .choice=2,.frame=13,.fps=27,.duration=4,.random=0xf1234567,
                                 .pulse=9,.revision=7,.loops=3,.finished=false};
    animations_t animations={.states=&animation,.binding_count=1,.clip_count=2,.program_definitions=3};
    campaign_t campaign={.lives=2,.deaths=1,.seconds=123,.spawn={8,9,10},.yaw=1,.pitch=.5f,
                         .initial_lives=3,.regen_count=4};
    player_t player={.p={1,2,3},.v={4,5,6},.yaw=.75f,.yaw_rate=.25f,.pitch=-.3f,
                     .jump_timer=.12f,.jump_spent=true,.room=1,.grounded=true,
                     .ground_v={.1f,.2f,.3f},.contact_count=1,
                     .contacts={{.n={0,1,0},.depth=.05f,.v={1,0,0},.texture=9}},
                     .seen={1,0},.seen_count=2,.health=.6f,.surface_rate=.25f,
                     .attack_phase=2,.attack_kind=ATTACK_KICK,.attack_spent=true,.attack_timer=.1f,
                     .attack_serial=0x12345678,.rope=0,.rope_cooldown=.5f};
    snapshot_state_t state={&world,&events,&actors,&animations,&campaign,&player,0x2468ace0};
    uint8_t data[SNAPSHOT_MAX],again[SNAPSHOT_MAX],corrupt[SNAPSHOT_MAX];
    size_t length=snapshot_write(&state,19,data,sizeof data);
    int failed=check(length>SNAPSHOT_HEADER,"write");
    uint32_t generation=0;
    failed+=check(snapshot_validate(&state,data,length,&generation) && generation==19,"validate");
    failed+=check(snapshot_crc("123456789",9)==0xcbf43926,"standard CRC32 vector");
    const float slide_load[3] = {-4.25f, -978.5f, 1.5f};
    memcpy(player.previous_load,slide_load,sizeof slide_load);
    size_t sliding=snapshot_write(&state,19,again,sizeof again);
    memset(player.previous_load,0,sizeof slide_load);
    failed+=check(sliding==length+12 && snapshot_read(&state,again,sliding,NULL) &&
                  !memcmp(player.previous_load,slide_load,sizeof slide_load),
                  "cold restore resumes with the previous slide load");
    failed+=check(snapshot_read(&state,data,length,NULL) &&
                  !memcmp(player.previous_load,(float[3]){0},sizeof slide_load),
                  "legacy note clears the previous slide load");
    for (unsigned variant=STRIKE_TURN_LEFT;variant<=STRIKE_AIR_KICK;++variant) {
        player.strike_pose=variant;
        size_t n=snapshot_write(&state,19,again,sizeof again);
        player.strike_pose=STRIKE_STRAIGHT;
        failed+=check(n==length && snapshot_read(&state,again,n,NULL) &&
                      player.strike_pose==variant && player.attack_kind==ATTACK_KICK,
                      "directional pose survives cold restore");
    }
    player.strike_pose=STRIKE_STOMP;
    player.attack_phase=1;
    player.attack_timer=-.24f;
    size_t held_size=snapshot_write(&state,19,again,sizeof again);
    player.attack_timer=0;
    player.strike_pose=STRIKE_STRAIGHT;
    failed+=check(held_size==length && snapshot_read(&state,again,held_size,NULL) &&
                  player.strike_pose==STRIKE_STOMP && player.attack_phase==1 && player.attack_timer==-.24f,
                  "held stomp restores its elapsed extension time");
    failed+=check(snapshot_read(&state,data,length,NULL) && player.strike_pose==STRIKE_STRAIGHT &&
                  snapshot_write(&state,19,again,sizeof again)==length && !memcmp(data,again,length),
                  "old straight strike restores and reserializes identically");
    player.walking=true;
    player.walk_frame=17.75f;
    size_t walk_size=snapshot_write(&state,19,again,sizeof again);
    player.walking=false;
    player.walk_frame=0;
    failed+=check(walk_size==length+4 && snapshot_read(&state,again,walk_size,NULL) &&
                  player.walking && player.walk_frame==17.75f,"walk frame restored");
    player.walk_variant=GAIT_LEFT_SHUFFLE;
    size_t turn_size=snapshot_write(&state,19,again,sizeof again);
    player.walk_variant=GAIT_WALK;
    failed+=check(turn_size==walk_size+1 && snapshot_read(&state,again,turn_size,NULL) &&
                  player.walk_variant==GAIT_LEFT_SHUFFLE && player.walk_frame==17.75f,"turn restored");
    player.walk_frame=SHUFFLE_FRAMES;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"reject out-of-range shuffle frame");
    player.walk_variant=GAIT_WALK;
    player.walk_frame=WALK_FRAMES;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"reject out-of-range walk frame");
    failed+=check(snapshot_read(&state,data,length,NULL) && !player.walking && player.walk_frame==0,
                  "legacy snapshot clears active walk");
    for (unsigned foot=GAIT_RIGHT_REST;foot<=GAIT_LEFT_REST;++foot) {
        player.walk_variant=foot;
        player.walk_frame=3.84f;
        size_t rest_size=snapshot_write(&state,19,again,sizeof again);
        player.walk_variant=GAIT_WALK;
        player.walk_frame=0;
        failed+=check(rest_size==length+5 && snapshot_read(&state,again,rest_size,NULL) &&
                      !player.walking && player.walk_variant==foot && player.walk_frame==3.84f,
                      "resting foot and frame restored");
    }
    player.walk_frame=10.f;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"reject invalid resting frame");
    failed+=check(snapshot_read(&state,data,length,NULL) && player.walk_variant==GAIT_WALK &&
                  player.walk_frame==0,"old snapshot clears resting foot");
    player.strike_pose=STRIKE_AIR_KICK;player.attack_kind=ATTACK_PUNCH;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"reject side kick on a punch");
    player.strike_pose=STRIKE_STRAIGHT;player.attack_kind=ATTACK_KICK;
    campaign.map=(campaign_map_t){.unlocked=8,.bonus_access=0x181,.score=31500};
    const size_t map_size=snapshot_write(&state,19,again,sizeof again);
    failed+=check(map_size==length+7,"campaign map costs seven bytes");
    campaign.map=(campaign_map_t){0};
    failed+=check(snapshot_read(&state,again,map_size,NULL) && campaign.map.unlocked==8 &&
                  campaign.map.bonus_access==0x181 && campaign.map.score==31500,"cold restore of campaign map");
    campaign.map.perfect_bonuses=0x100;
    size_t perfect_size=snapshot_write(&state,19,again,sizeof again);
    campaign.map=(campaign_map_t){0};
    failed+=check(perfect_size==map_size+2 && snapshot_read(&state,again,perfect_size,NULL) &&
                  campaign.map.perfect_bonuses==0x100 && campaign.map.bonus_access==0x181,"restore earned perfect bonus");
    campaign.map.best_bonus_percent[0]=18;
    const size_t partial_size=snapshot_write(&state,19,again,sizeof again);
    campaign.map=(campaign_map_t){0};
    failed+=check(partial_size==perfect_size+3 && snapshot_read(&state,again,partial_size,NULL) &&
                  campaign.map.best_bonus_percent[0]==18 && campaign.map.best_bonus_percent[8]==100,
                  "restore partial and perfect bonus records");
    campaign.map.best_bonus_percent[0]=101;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"reject impossible percentage");
    memset(campaign.map.best_bonus_percent,0,sizeof campaign.map.best_bonus_percent);
    campaign.map.perfect_bonuses=2;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"reject perfect bonus without access");
    campaign.map.perfect_bonuses=0;
    campaign.map.boss_access=0x101;
    campaign.map.active_boss=9;
    campaign.map.boss[0]=(boss_checkpoint_t){6700,359,7,84,{0}};
    campaign.map.boss[8]=(boss_checkpoint_t){20500,564,17,69,{0}};
    const size_t boss_size=snapshot_write(&state,19,again,sizeof again);
    failed+=check(boss_size==map_size+26,"two sparse checkpoints");
    campaign.map=(campaign_map_t){0};
    // The alternate initially describes only its own pickups. A cold load
    // must also restore the total from the original earned level.
    actors.treasure_total=1;
    failed+=check(snapshot_read(&state,again,boss_size,NULL) && campaign.map.boss_access==0x101 &&
                  campaign.map.boss[0].score==6700 && campaign.map.boss[8].seconds==564 &&
                  campaign.map.boss[8].treasure==17 && campaign.map.boss[8].total==69 && actors.treasure_total==69 &&
                  campaign.map.active_boss==9,"restore earned Boss Starts");
    campaign.map.enemy_stats=true;
    campaign.map.boss[0].enemies=(enemy_counts_t){3,7,true};
    actors.enemies=(enemy_counts_t){4,9,true};
    size_t counts_size=snapshot_write(&state,19,again,sizeof again);
    failed+=check(counts_size==boss_size+18,"store two known enemy counter pairs");
    actors.enemies=(enemy_counts_t){0};campaign.map=(campaign_map_t){0};
    failed+=check(snapshot_read(&state,again,counts_size,NULL) && actors.enemies.known &&
                  actors.enemies.killed==4 && actors.enemies.total==9 && campaign.map.boss[0].enemies.known &&
                  campaign.map.boss[0].enemies.killed==3 && campaign.map.boss[0].enemies.total==7 &&
                  !campaign.map.boss[8].enemies.known,"restore live and independently known checkpoint counts");
    campaign.map.enemy_stats=false;
    campaign.map.active_boss=8;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"reject active layout without a checkpoint");
    campaign.map.active_boss=9;
    actors.treasure_total=2;
    campaign.map.boss[8].total=16;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"invalid checkpoint count rejected");
    campaign.map.boss[8].total=69;
    boss_checkpoint_t halls=campaign.map.boss[8];
    campaign.map.boss[8]=(boss_checkpoint_t){0};
    actors.treasure=0;
    const size_t cleared_size=snapshot_write(&state,19,again,sizeof again);
    actors.treasure_total=3;
    failed+=check(cleared_size && snapshot_read(&state,again,cleared_size,NULL) &&
                  !actors.treasure_total && campaign.map.active_boss==9,"restore cleared stage with zero total");
    campaign.map.boss[8].seconds=1;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"reject partial empty checkpoint");
    campaign.map.boss[8]=halls;actors.treasure=1;actors.treasure_total=2;
    campaign.map.bonus_access=0x201;
    failed+=check(!snapshot_write(&state,19,again,sizeof again),"out-of-range bonus rejected");
    failed+=check(snapshot_read(&state,data,length,NULL) && !campaign.map.bonus_access &&
                  !campaign.map.unlocked && !campaign.map.score && !campaign.map.boss_access,"legacy record clears optional map state");
    // Change every mutable category, retaining only static ownership pointers.
    player.health=.1f; player.p[0]=999; player.contacts[0].depth=5; player.attack_serial=9;player.fall_view=true;
    campaign.lives=1; campaign.spawn[2]=999; body.theta[0]=99; body.enabled=false;
    events.points=0; events.pending_count=0; counter[0]=99; enabled[0]=false;
    actors.treasure=0; taken[0]=false; actor.health=-9; actor.p[0]=999; actor.pitch=0; actor.pitch_rate=0; actor.yaw_rate=0; actor.generation=0; actor.death_remaining=0; actor.death_elapsed=0;
    memset(actor.repulsion,0,sizeof actor.repulsion); memset(actor.friction_normal,0,sizeof actor.friction_normal); memset(actor.bounce_impulse,0,sizeof actor.bounce_impulse);
    emitter=(particle_emitter_t){0};
    animation.frame=90; animation.random=0;
    failed+=check(snapshot_read(&state,data,length,&generation),"read");
    failed+=check(!player.fall_view,"level automatic target replaces live falling target");
    failed+=check(particles.active==0 && particles.extent==0 && transient.remaining==0 && !query_cache.valid,"transient particles and cache cleared");
    failed+=check(snapshot_write(&state,19,again,sizeof again)==length && !memcmp(data,again,length),"all fields round-trip");
    failed+=check(campaign.initial_lives==3 && campaign.regen_count==4,"static metadata retained");
    // Every single-byte fault must fail validation and leave the entire
    // serialized game state unchanged, including header/generation faults.
    for (size_t i=0;i<length;++i) {
        memcpy(corrupt,data,length); corrupt[i]^=0x80;
        if (snapshot_read(&state,corrupt,length,NULL) ||
            snapshot_write(&state,19,again,sizeof again)!=length || memcmp(data,again,length)) {
            failed+=check(false,"corruption atomicity"); break;
        }
    }
    failed+=check(!snapshot_read(&state,data,length-1,NULL),"truncation rejected");
    memcpy(corrupt,data,length);
    // Version-one player room field: reject a semantically invalid record
    // even when its CRC is valid, without partially applying earlier fields.
    corrupt[SNAPSHOT_HEADER+41]=0xff; corrupt[SNAPSHOT_HEADER+42]=0xff;
    memset(corrupt+12,0,4);
    uint32_t crc=snapshot_crc(corrupt,length);
    for (int i=0;i<4;++i) corrupt[12+i]=(uint8_t)(crc>>(24-8*i));
    failed+=check(!snapshot_read(&state,corrupt,length,NULL),"invalid room with valid CRC rejected");
    failed+=check(snapshot_write(&state,19,again,sizeof again)==length && !memcmp(data,again,length),"semantic rejection atomicity");
    state.asset_id^=1;
    failed+=check(!snapshot_read(&state,data,length,NULL),"wrong asset set rejected");
    state.asset_id^=1;
    failed+=check(!snapshot_write(&state,0,again,length-1),"capacity checked");
    player.health=NAN;
    failed+=check(!snapshot_write(&state,0,again,sizeof again),"non-finite state rejected");
    failed+=check(snapshot_read(&state,data,length,NULL),"legacy dry save remains readable");
    world.landing_impacts=true;
    player.dizzy_elapsed=.625f;
    const size_t dizzy_length=snapshot_write(&state,20,again,sizeof again);
    player.dizzy_elapsed=0;
    failed+=check(dizzy_length==length+4 && snapshot_read(&state,again,dizzy_length,NULL) &&
                  player.dizzy_elapsed==.625f,"restore exact recovery clock");
    player.view_settling=true;
    const float camera_rotation[4]={.5f,-.5f,-.5f,.5f};
    memcpy(player.view_rotation,camera_rotation,sizeof camera_rotation);
    const size_t transition_length=snapshot_write(&state,20,corrupt,sizeof corrupt);
    player.view_settling=false;
    memset(player.view_rotation,0,sizeof player.view_rotation);
    failed+=check(transition_length==dizzy_length+16 && snapshot_read(&state,corrupt,transition_length,NULL)
                  && player.view_settling && !memcmp(player.view_rotation,camera_rotation,sizeof camera_rotation),
                  "restore the displayed camera rotation during the landing transition");
    player.view_rotation[0]=NAN;
    failed+=check(!snapshot_write(&state,20,corrupt,sizeof corrupt),"reject invalid camera rotation");
    failed+=check(snapshot_read(&state,again,dizzy_length,NULL) && !player.view_settling,
                  "older recovery note clears the camera transition");
    world.landing_impacts=false;
    failed+=check(!snapshot_read(&state,again,dizzy_length,NULL) && player.dizzy_elapsed==.625f,
                  "reject unsupported recovery before modifying player");
    player.dizzy_elapsed=NAN;
    failed+=check(!snapshot_write(&state,20,again,sizeof again),"reject corrupt recovery clock");
    failed+=check(snapshot_read(&state,data,length,NULL) && player.dizzy_elapsed==0,
                  "ordinary legacy note clears live recovery");
    world.swim[SWIM_PERIOD]=1;
    player.air=.6f;player.swim_clock=.2f;player.pitch_rate=.4f;player.water_mode=2;
    const size_t wet_length=snapshot_write(&state,20,again,sizeof again);
    failed+=check(wet_length==length+13 && again[38]==0 && again[39]==17,"optional swimming extension");
    player.air=1;player.swim_clock=0;player.pitch_rate=0;player.water_mode=0;
    failed+=check(snapshot_read(&state,again,wet_length,NULL) && player.air==.6f &&
                  player.swim_clock==.2f && player.pitch_rate==.4f && player.water_mode==2,"wet state round trip");
    world.swim[SWIM_TURN_MAX]=1;world.swim[SWIM_PITCH_LIMIT]=1.5f;
    player.swim_pitch=-.8f;player.pitch=-.1f;
    const size_t oriented_length=snapshot_write(&state,23,corrupt,sizeof corrupt);
    failed+=check(oriented_length==wet_length+4 && corrupt[39]==21,"optional body orientation extension");
    player.swim_pitch=.2f;player.pitch=.3f;
    failed+=check(snapshot_read(&state,corrupt,oriented_length,NULL) && player.swim_pitch==-.8f &&
                  player.pitch==-.1f,"different camera and body angles round trip");
    world.swim[SWIM_TURN_MAX]=0;
    failed+=check(!snapshot_read(&state,corrupt,oriented_length,NULL) && player.swim_pitch==-.8f,
                  "body orientation requires compatible swimming assets");
    world.swim[SWIM_TURN_MAX]=1;
    corrupt[39]=20; // Body orientation cannot exist without the swimming extension.
    memset(corrupt+12,0,4);crc=snapshot_crc(corrupt,oriented_length);
    for (int i=0;i<4;++i) corrupt[12+i]=(uint8_t)(crc>>(24-8*i));
    failed+=check(!snapshot_read(&state,corrupt,oriented_length,NULL) && player.swim_pitch==-.8f,
                  "orphan orientation feature rejected atomically");
    corrupt[39]=21;
    memcpy(corrupt+oriented_length-5,(uint8_t[]){0x40,0,0,0},4); // finite pitch 2
    memset(corrupt+12,0,4);crc=snapshot_crc(corrupt,oriented_length);
    for (int i=0;i<4;++i) corrupt[12+i]=(uint8_t)(crc>>(24-8*i));
    failed+=check(!snapshot_read(&state,corrupt,oriented_length,NULL) && player.swim_pitch==-.8f &&
                  player.pitch==-.1f,"invalid body angle with valid CRC rejected atomically");
    failed+=check(snapshot_read(&state,again,wet_length,NULL) && player.swim_pitch==player.pitch,
                  "legacy wet save derives body orientation from camera");
    player.swim_pitch=2;
    failed+=check(!snapshot_write(&state,23,corrupt,sizeof corrupt),"out of range body pitch rejected");
    world.swim[SWIM_TURN_MAX]=0;
    failed+=check(snapshot_read(&state,data,length,NULL) && player.air==1 &&
                  player.swim_clock==0 && player.pitch_rate==0 && player.water_mode==0 &&
                  player.swim_pitch==0,"legacy defaults reset swimming state");
    world.swim[SWIM_PERIOD]=0;
    failed+=check(!snapshot_read(&state,again,wet_length,NULL),"wet save requires swimming assets");
    failed+=check(snapshot_write(&state,19,again,sizeof again)==length && !memcmp(data,again,length),"dry save layout unchanged");
    uint32_t stock[2]={1,37};events.inventory_items=2;events.inventory_counts=stock;
    const size_t inv_length=snapshot_write(&state,21,again,sizeof again);
    failed+=check(inv_length==length+10 && again[39]==18,"inventory-only extension");
    stock[0]=0;stock[1]=0;
    failed+=check(snapshot_read(&state,again,inv_length,NULL) && stock[0]==1 && stock[1]==37,"inventory round trip");
    failed+=check(snapshot_read(&state,data,length,NULL) && !stock[0] && !stock[1],"legacy inventory defaults");
    world.swim[SWIM_PERIOD]=1;stock[0]=3;
    const size_t both_length=snapshot_write(&state,22,again,sizeof again);
    failed+=check(both_length==length+23 && again[39]==19,"combined feature flags");
    stock[0]=0;player.air=.1f;
    failed+=check(snapshot_read(&state,again,both_length,NULL) && stock[0]==3 && player.air==1,"combined round trip");
    events.inventory_items=1;
    failed+=check(!snapshot_read(&state,again,both_length,NULL) && stock[0]==3,"inventory count mismatch rejected atomically");
    events.inventory_items=0;
    failed+=check(!snapshot_read(&state,again,both_length,NULL),"inventory feature requires configured items");
    // The target is independent of the current camera: a held Up glance
    // during a slow fall must still return down after load and release.
    events.inventory_items=0;world.swim[SWIM_PERIOD]=0;
    player.pitch=.5f;player.v[1]=-2;player.grounded=false;player.rope=-1;
    player.fall_view=true;
    const size_t falling=snapshot_write(&state,24,again,sizeof again);
    player.fall_view=false;player.pitch=0;
    failed+=check(snapshot_read(&state,again,falling,NULL) && player.fall_view && player.pitch==.5f,
                  "automatic target distinct from glance survives load");
    memcpy(corrupt,again,falling);corrupt[falling-1]=2;
    memset(corrupt+12,0,4);crc=snapshot_crc(corrupt,falling);
    for (int i=0;i<4;++i) corrupt[12+i]=(uint8_t)(crc>>(24-8*i));
    failed+=check(!snapshot_read(&state,corrupt,falling,NULL) && player.fall_view,
                  "invalid automatic target rejected atomically");
    // Recreate the previous layout by removing its new final byte/feature.
    memcpy(corrupt,again,falling);corrupt[39]&=~16;
    const size_t old_length=falling-1;
    for (int i=0;i<4;++i) corrupt[8+i]=(uint8_t)(old_length>>(24-8*i));
    memset(corrupt+12,0,4);crc=snapshot_crc(corrupt,old_length);
    for (int i=0;i<4;++i) corrupt[12+i]=(uint8_t)(crc>>(24-8*i));
    failed+=check(snapshot_read(&state,corrupt,old_length,NULL) && !player.fall_view,
                  "old slow-fall save uses former level target");
    player.v[1]=-6;player.fall_view=false;
    const size_t fast=snapshot_write(&state,25,again,sizeof again);
    again[39]&=~16;
    for (int i=0;i<4;++i) again[8+i]=(uint8_t)((fast-1)>>(24-8*i));
    memset(again+12,0,4);crc=snapshot_crc(again,fast-1);
    for (int i=0;i<4;++i) again[12+i]=(uint8_t)(crc>>(24-8*i));
    failed+=check(snapshot_read(&state,again,fast-1,NULL) && player.fall_view,
                  "old fast-fall save reconstructs downward target");
    walker_area_t walker_area={0};
    actor.area=&walker_area;
    actor.plan=(walker_plan_t){.target_x=4,.target_z=-2,.remaining=8,.last_range=3,.random=0xe1234567,.valid=true,.retreat=true};
    const size_t navigation=snapshot_write(&state,24,again,sizeof again);
    memset(&actor.plan,0,sizeof actor.plan);
    failed+=check(navigation && snapshot_read(&state,again,navigation,NULL) && actor.area==&walker_area &&
                  actor.plan.valid && actor.plan.retreat && actor.plan.remaining==8 && actor.plan.last_range==3 &&
                  actor.plan.random==0xe1234567 && actor.plan.target_x==4 && actor.plan.target_z==-2,
                  "walker navigation target, timer and random state round trip");
    event_throw_controller_t boss={.queue={.read=5,.write=1,.request={0,0,0,0,0,1}}};
    events.throw_controllers=&boss;
    events.throw_controller_count=1;
    const size_t queued=snapshot_write(&state,26,again,sizeof again);
    boss.queue=(throw_queue_t){0};
    failed+=check(queued==navigation+10 && snapshot_read(&state,again,queued,NULL) &&
                  throw_queue_release(&boss.queue)==1 && throw_queue_release(&boss.queue)==0 &&
                  throw_queue_front(&boss.queue)==-1,"wrapped boss queue restores both throws in order");
    if (queued) {
        again[queued-1]=3;
        memset(again+12,0,4);crc=snapshot_crc(again,queued);
        for (int i=0;i<4;++i) again[12+i]=(uint8_t)(crc>>(24-8*i));
        failed+=check(!snapshot_read(&state,again,queued,NULL) && throw_queue_front(&boss.queue)==-1,
                      "invalid throw rejected before mutation");
    }
    printf("{\"passed\":%s,\"synthetic\":true,\"bytes\":%zu,\"faults\":%zu}\n",failed ? "false" : "true",length,length);
    return failed ? 1 : 0;
}
