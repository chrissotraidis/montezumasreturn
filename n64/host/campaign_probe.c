// Synthetic fixture: contact damage is not multiplied by duplicate triangles;
// regeneration loses one hat, refills health, preserves time and ends at zero.
#include "campaign.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

static void put16(uint8_t *p, unsigned v) { p[0] = (uint8_t)(v >> 8); p[1] = (uint8_t)v; }
static void put_float(uint8_t *p, float f) {
    uint32_t v; memcpy(&v, &f, 4);
    for (int i = 0; i < 4; ++i) p[i] = (uint8_t)(v >> (24 - 8 * i));
}

int main(void) {
    level_room_t room = {0};
    for (int i = 0; i < 3; ++i) room.min[i] = -100, room.max[i] = 100;
    for (int i = 0; i < 6; ++i) room.links[i] = -1;
    level_tri_t triangles[2] = {
        {.v={{-10,0,-10},{10,0,10},{10,0,-10}}, .n={0,1,0}, .texture=1},
        {.v={{-10,0,-10},{-10,0,10},{10,0,10}}, .n={0,1,0}, .texture=1},
    };
    room.collision_count = 2;
    float rates[2] = {0, .25f};
    world_t world = {.data=(uint8_t *)triangles, .room_count=1, .texture_count=2,
                     .rooms=&room, .surface_damage=rates};
    player_t player;
    player_spawn(&player, &world, (float[3]){0,.4873f,0}, 0, 0);
    const input_t input = {.dt=.016f};
    player_tick(&player, &world, &input);
    assert(fabsf(player.health - .996f) < .000002f);
#ifdef MR64_PLAYER_OPENING
    for (int step=1;step<=2;++step) {
        player_t turning=player;
        input_t stick={.dt=.032f/step};
        for (int tick=1;tick<=150*step;++tick) {
            int t=(tick-1)/step;
            stick.turn=(t<35 || (t>=140 && t<145)) ? -1.f :
                      ((t>=70 && t<105) || t>=145) ? 1.f : 0.f;
            player_tick(&turning,&world,&stick);
            if (!stick.turn) { assert(!turning.walking); continue; }
            int start=t<35 ? 0 : t<105 ? 70 : 140;
            float expected=fmodf((tick-start*step)*.96f/step,SHUFFLE_FRAMES);
            assert(turning.walking && fabsf(turning.walk_frame-expected)<.001f);
            assert(turning.walk_variant==(start==70 ? GAIT_LEFT_SHUFFLE : GAIT_RIGHT_SHUFFLE));
        }
    }
    // Native 32 ms cave samples before the wall changes the supporting surface.
    const float side_frames[]={.268f,.797f,1.587f,2.547f,3.507f,4.467f,5.427f,6.387f,7.283f,8.086f,8.796f};
    for (int dir=0;dir<2;++dir) {
        player_t strafing=player;
        input_t slide={.dt=.032f,.held=dir ? ACT_SLIDE_LEFT : ACT_SLIDE_RIGHT};
        for (int i=0;i<11;++i) {
            if (i==7) slide.held=0;
            player_tick(&strafing,&world,&slide);
            assert(strafing.walking && strafing.walk_variant==(dir ? GAIT_LEFT_SHUFFLE : GAIT_RIGHT_SHUFFLE));
            // The synthetic contact patch gives a slightly different push-off speed.
            assert(fabsf(strafing.walk_frame-side_frames[i])<.03f);
        }
    }
    for (int move=-1;move<=1;move+=2) for (int side=-1;side<=1;side+=2) {
        player_t diagonal=player;
        input_t controls={.dt=.032f,.move=move,.held=side<0 ? ACT_SLIDE_LEFT : ACT_SLIDE_RIGHT};
        float expected=10.f;
        for (int i=0;i<15;++i) {
            if (i==8) { controls.move=0; controls.held=0; }
            player_tick(&diagonal,&world,&controls);
            float speed=sqrtf(diagonal.v[0]*diagonal.v[0]+diagonal.v[2]*diagonal.v[2]);
            expected=fmodf(expected+move*fminf(50.f,speed/.07f)*controls.dt+WALK_FRAMES,WALK_FRAMES);
            assert(diagonal.walking && diagonal.walk_variant==GAIT_WALK);
            assert(fabsf(diagonal.walk_frame-expected)<.002f);
        }
    }
    const float release_phases[]={3.149f,16.851f,29.808f,30.055f};
    const uint8_t resting_feet[]={GAIT_LEFT_REST,GAIT_RIGHT_REST,GAIT_RIGHT_REST,GAIT_LEFT_REST};
    for (int i=0;i<4;++i) {
        player_t stopping=player;
        stopping.walking=true;
        stopping.walk_frame=release_phases[i];
        for (int tick=0;tick<20;++tick) {
            player_tick(&stopping,&world,&input);
            assert(!stopping.walking && stopping.walk_variant==resting_feet[i]);
            assert(fabsf(stopping.walk_frame-fminf(9.6f,tick*.96f))<.001f);
        }
    }
    player_t jumping=player;
    input_t jump_press={.dt=.016f,.held=ACT_JUMP};
    player_tick(&jumping,&world,&jump_press);
    assert(fabsf(jumping.jump_pose_seconds-.016f)<1e-5f);
    player_t landing=jumping;
    for (int i=0;i<160;++i) player_tick(&landing,&world,&input);
    assert(landing.grounded && landing.jump_pose_seconds==0);
    jump_press.held=ACT_PUNCH;
    player_tick(&jumping,&world,&jump_press);
    assert(fabsf(jumping.jump_pose_seconds-.032f)<1e-5f);
    jumping=player;
    jump_press.held=ACT_JUMP;
    player_tick(&jumping,&world,&jump_press);
    jump_press.held=ACT_KICK;
    player_tick(&jumping,&world,&jump_press);
    assert(jumping.strike_pose==STRIKE_AIR_KICK && jumping.jump_pose_seconds==0);
    for (int air=0;air<=1;++air) for (int kick=0;kick<=1;++kick) {
        player_t angled=player;
        angled.pitch=-.001f;
        angled.grounded=!air;
        input_t press={.dt=.016f,.held=ACT_RIGHT|(kick ? ACT_KICK : ACT_PUNCH)};
        player_tick(&angled,&world,&press);
        assert(angled.attack_phase==(air && kick));
        if (angled.attack_phase) assert(angled.strike_pose==STRIKE_STOMP);
    }
    // Match the retail cave trace at both native simulation steps. Start
    // each stomp just after takeoff, where the floor cannot shorten it.
    for (int step=1;step<=2;++step) {
        const float dt=.032f/step;
        const int holds[]={1,2,4,12,24,40};
        const int active[]={2*step,2*step,4*step,12*step,step==1 ? 18 : 37,step==1 ? 18 : 37};
        for (int sample=0;sample<6;++sample) {
            player_t stomping=player;
            input_t buttons={.dt=dt,.held=ACT_JUMP};
            for (int tick=0;tick<8*step;++tick) player_tick(&stomping,&world,&buttons);
            stomping.pitch=-1.5f;
            int extending=0, recovering=0;
            for (int i=0;i<55*step;++i) {
                buttons.held=i<holds[sample]*step ? ACT_KICK : 0;
                if (i<6*step) buttons.held |= ACT_JUMP;
                player_tick(&stomping,&world,&buttons);
                if (i==0) {
                    float frame=(ATTACK_ACTIVE-stomping.attack_timer)*66.67f;
                    assert(fabsf(frame-1.92f/step)<.001f);
                }
                if (i==active[sample]) {
                    float frame=4.9999f+(ATTACK_RECOVER-stomping.attack_timer)*73.64f;
                    float released=step==1 ? 6.178f : 5.236f;
                    float extended=step==1 ? 7.121f : 6.060f;
                    assert(fabsf(frame-(sample<2 ? released : extended))<.001f);
                }
                extending+=stomping.attack_phase==1;
                recovering+=stomping.attack_phase==2;
            }
            assert(extending==active[sample]);
            assert(recovering==8*step);
            assert(stomping.attack_serial==1);
        }
    }
    // Two supporting substeps during a 32 ms jump, as in the recorded cave takeoff.
    world_t floor_world=world;
    floor_world.authored_contacts=true;
    player_t takeoff;
    player_spawn(&takeoff,&floor_world,(float[3]){1,.485f,0},0,0);
    player_tick(&takeoff,&floor_world,&input);
    input_t launch={.dt=.032f,.held=ACT_JUMP};
    player_tick(&takeoff,&floor_world,&launch);
    assert(fabsf(takeoff.v[1]-2.817046f)<.00001f);
    // A late held stomp retracts during the update that first touches the floor.
    player_t descending=player;
    descending.p[1]=.56f;
    descending.v[1]=-4.f;
    descending.grounded=false;
    descending.contact_count=0;
    descending.attack_phase=1;
    descending.attack_spent=true;
    descending.attack_kind=ATTACK_KICK;
    descending.strike_pose=STRIKE_STOMP;
    descending.attack_timer=ATTACK_ACTIVE-.15f;
    input_t hold_stomp={.dt=.032f,.held=ACT_KICK};
    player_tick(&descending,&world,&hold_stomp);
    assert(descending.grounded && descending.attack_phase==2);
    assert(descending.attack_timer<ATTACK_RECOVER && descending.attack_timer>ATTACK_RECOVER-hold_stomp.dt);
    // A floor contact on the last substep starts recovery at frame five.
    // Sixteen more 16 ms updates reach frame 23.85; the next finishes it.
    player_t retracting=descending;
    retracting.attack_timer=ATTACK_RECOVER;
    for (int i=0;i<16;++i) player_tick(&retracting,&world,&input);
    assert(retracting.attack_phase==2);
    assert(fabsf(strike_recovery_frame(retracting.attack_timer)-23.852f)<.002f);
    player_tick(&retracting,&world,&input);
    assert(retracting.attack_phase==0);
    // Opposite angular momentum must not choose or replace a latched hook.
    for (int air=0;air<=1;++air) for (int kick=0;kick<=1;++kick) {
        for (int turn=-1;turn<=1;++turn) {
            player_t striking=player;
            striking.grounded=!air;
            striking.yaw_rate=turn>0 ? -2 : 2;
            input_t press={.dt=.016f,.turn=turn,.held=(kick ? ACT_KICK : ACT_PUNCH) |
                (turn<0 ? ACT_LEFT : turn>0 ? ACT_RIGHT : 0)};
            player_tick(&striking,&world,&press);
            const unsigned pose=turn<0 ? STRIKE_TURN_LEFT : turn>0 ? STRIKE_TURN_RIGHT :
                kick && air ? STRIKE_AIR_KICK : STRIKE_STRAIGHT;
            assert(striking.attack_phase==1 && striking.strike_pose==pose);
            press.held=turn>0 ? ACT_LEFT : ACT_RIGHT;
            press.turn=-turn;
            player_tick(&striking,&world,&press);
            assert(striking.attack_phase==1 && striking.strike_pose==pose);
            for (int i=0;i<30;++i) player_tick(&striking,&world,&input);
            assert(!striking.attack_phase && striking.strike_pose==STRIKE_STRAIGHT);
        }
    }
#endif

    // Duplicate floor triangles produce one impact. Signed safe surfaces
    // suppress the cue and landing damage and do not restore health.
    world.landing_impacts = true;
    for (int safe = 0; safe < 2; ++safe) {
        rates[1] = safe ? -1 : 0;
        player_spawn(&player, &world, (float[3]){0,.53f,0}, 0, 0);
        player.v[1] = -14;
        player_tick(&player, &world, &input);
        if (safe) assert(player.landing_impact == 0 && player.health == 1 && !player.dizzy_elapsed);
        else {
            assert(player.landing_impact > 14 && player.landing_impact < 14.1f);
            assert(fabsf(player.health - (1 - player.landing_impact*.01f)) < 1e-6f);
        }
        const float health = player.health;
        player_tick(&player, &world, &input);
        assert(player.health == health && player.landing_impact < 3);
        if (!safe) {
            const input_t held={.dt=.016f,.turn=1,.held=ACT_JUMP|ACT_PUNCH|ACT_GLANCE_UP};
            assert(PLAYER_LOCOMOTION(&player)==6);
            for (int i=0;i<185;++i) {
                player_tick(&player,&world,&held);
                assert(fabsf(player.pitch)<.18f && player.p[1]<.51f && !player.attack_phase);
            }
            assert(player.yaw!=0 && player.dizzy_elapsed>2.9f);
            for (int i=0;i<5;++i) player_tick(&player,&world,&held);
            assert(PLAYER_LOCOMOTION(&player)==1 && player.pitch>0 && !player.attack_phase && player.p[1]<.51f);
            player_tick(&player,&world,&input);
            player_tick(&player,&world,&held);
            assert(player.attack_phase==1 && player.v[1]>0);
        }
    }
    rates[1] = .25f;
    player_spawn(&player, &world, (float[3]){0,.4873f,0}, 0, 0);
    player_tick(&player, &world, &input);

    body_t body = {0};
    bodies_t bodies = {.list=&body, .count=1};
    world.bodies = &bodies;
    uint8_t data[16 + 12 + 44] = {0};
    memcpy(data, "MR64GP01", 8);
    put16(data+8, 2); put16(data+10, 1); put16(data+12, 1);
    put_float(data+20, .25f); put_float(data+24, .5f);
    uint8_t *r = data + 28;
    for (int k = 0; k < 3; ++k) { put_float(r+4+4*k, -1); put_float(r+16+4*k, 1); }
    for (int k = 0; k < 3; ++k) put_float(r+28+4*k, (float)(5+k));
    put_float(r+40, .5f);
    campaign_t campaign;
    assert(campaign_init(&campaign, &world, &player, 3, data, sizeof data));
    assert(!world.frictionless);
    assert(world.surface_damage[1] == .25f && body.damage == .5f);
    player.health = 0;
    campaign_tick(&campaign, &player, &world, .25f,0,0);
    assert(campaign.lives == 2 && campaign.deaths == 1 && !campaign.game_over);
    assert(player.health == 1 && player.yaw == .5f);
    assert(player.p[0] == 5 && player.p[1] == 6 && player.p[2] == 7);
    assert(campaign.seconds == .25f);
    player.health = 0;
    campaign_tick(&campaign, &player, &world, .25f,0,0);
    assert(campaign.lives == 1 && campaign.deaths == 2 && player.health == 1);
    player.health = 0;
    campaign_tick(&campaign, &player, &world, .25f,0,0);
    assert(campaign.lives == 0 && campaign.deaths == 3 && campaign.game_over);
    campaign_tick(&campaign, &player, &world, .25f,0,0);
    assert(campaign.lives == 0 && campaign.deaths == 3 && campaign.seconds == .75f);
    put16(data+14,2);
    assert(campaign_init(&campaign,&world,&player,3,data,sizeof data));
    campaign_reset(&campaign,&player,&world);
    assert(campaign.lives==1 && campaign.remaining==2);
    campaign_tick(&campaign,&player,&world,1.5f,0,0);
    assert(!campaign_finished(&campaign) && campaign.remaining==.5f);
    campaign_tick(&campaign,&player,&world,.75f,0,0);
    assert(campaign_timed_out(&campaign) && campaign.remaining==0 && campaign.lives==1);
    campaign_tick(&campaign,&player,&world,.25f,0,0);
    assert(campaign.seconds==2.25f && !campaign.game_over && !campaign.deaths);
    campaign_reset(&campaign,&player,&world);
    assert(!campaign_finished(&campaign) && campaign.remaining==2);
    // Bonus objectives can precede the packed material flags.
    static const uint8_t labels[] = "MSG1" "Collect all" "\0" "Find the exit";
    uint8_t extended[sizeof data + sizeof labels + 5];
    memcpy(extended, data, sizeof data);
    memcpy(extended + sizeof data, labels, sizeof labels);
    uint8_t *table=extended+sizeof data+sizeof labels;
    memcpy(table,"ICE1",4);
    table[4]=1;
    assert(campaign_init(&campaign,&world,&player,3,extended,sizeof extended));
    assert(!strcmp(campaign.objective[1],"Find the exit") && world.frictionless[0]==1);
    assert(!campaign_init(&campaign,&world,&player,3,extended,sizeof extended-1));
    uint8_t friction[sizeof extended + 20];
    memcpy(friction, extended, sizeof extended);
    uint8_t *pairs = friction + sizeof extended;
    memcpy(pairs, "FRI1", 4);
    for (int i = 0; i < 4; ++i) put_float(pairs + 4 + 4 * i, .25f * i);
    assert(campaign_init(&campaign, &world, &player, 3, friction, sizeof friction));
    assert(world.surface_friction[1] == .25f && world.surface_friction[3] == .75f);
    assert(!campaign_init(&campaign, &world, &player, 3, friction, sizeof friction - 1));
    put_float(pairs + 4, NAN);
    assert(!campaign_init(&campaign, &world, &player, 3, friction, sizeof friction));
    table[0]='?';
    assert(!campaign_init(&campaign,&world,&player,3,extended,sizeof extended));
    puts("ok synthetic contact damage, regeneration, hat loss and game over");
    return 0;
}
