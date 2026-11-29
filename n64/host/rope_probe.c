// Synthetic rope geometry/lifecycle checks; no retail input embedded.
#include "actors.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int failures;
static void check(bool value,const char *name) { if (!value) { fprintf(stderr,"FAIL %s\n",name);++failures; } }
typedef struct { bool enabled;unsigned enter,exit,queries;rope_sample_t sample; } context_t;
static bool sample(void *ctx,int rope,float fraction,float dt,rope_sample_t *out) {
    (void)fraction;(void)dt;context_t *c=ctx;
    ++c->queries;
    if (rope!=0 || !c->enabled) return false;
    *out=c->sample;return true;
}
static void transition(void *ctx,int rope,bool attached) {
    context_t *c=ctx;if (rope!=0) { ++failures;return; }
    if (attached) ++c->enter;else ++c->exit;
}
static float damage(void *ctx,const float p[3],float dt) { (void)ctx;(void)p;(void)dt;return 1; }
static void geometry(void) {
    uint8_t bytes[16+48]={0};memcpy(bytes,"MR64AC06",8);bytes[13]=1;
    level_rope_t line={.room=0,.a={-.9f,-.5f,0},.b={.9f,-.5f,0},.capture=1,.orbit=.7f};
    memcpy(bytes+16,&line,sizeof line);
    int16_t event=1;memcpy(bytes+52,&event,2);
    float across=200,along=800;memcpy(bytes+56,&across,4);memcpy(bytes+60,&along,4);
    object_instance_t instance={0};
    body_t body={.inst=&instance,.scale=.5f,
        .before={.r={.5f,0,0,0,.5f,0,0,0,.5f},.t={10,20,30}},
        .now={.r={.5f,0,0,0,.5f,0,0,0,.5f},.t={10,21,30}}};
    bodies_t bodies={.list=&body,.count=1};
    level_room_t rooms[3]={
        {.links={-1,-1,-1,-1,-1,-1}}, {.links={-1,0,-1,-1,-1,-1}}, {.links={-1,-1,-1,-1,-1,-1}}
    };
    world_t world={.rooms=rooms,.room_count=3,.bodies=&bodies};
    event_object_t objects[2]={{.parent=-1,.instance=0},{.parent=0,.instance=-1}};
    objects[1].lists[EV_ENTER][0]=0;objects[1].lists[EV_ENTER][1]=1;
    objects[1].lists[EV_EXIT][0]=1;objects[1].lists[EV_EXIT][1]=1;
    event_action_t actions[2]={{.kind=17,.value=7},{.kind=17,.value=11}};
    bool enabled[2]={true,true},inside[2]={0};
    events_t events={.objects=objects,.object_count=2,.actions=actions,.action_count=2,
        .enabled=enabled,.inside=inside,.bodies=&bodies};
    actors_t actors;
    check(!actors_init(&actors,bytes,sizeof bytes-1,&world),"truncated AC06 rejected");
    check(actors_init(&actors,bytes,sizeof bytes,&world),"AC06 loads");
    actors_bind_events(&actors,&events);
    check(actors_bind_ropes(&actors,&world),"AC06 binds events");
    check(world.rope_kinds && world.rope_kinds[0]==ROPE_CATCH_HORIZONTAL &&
          world.rope_kinds[1]==ROPE_CATCH_HORIZONTAL && !world.rope_kinds[2],"one-way neighbor and distant rope");
    rope_sample_t out;
    check(world.rope_sample(world.rope_ctx,0,.5f,.016f,&out),"parented sample");
    check(fabsf(out.line.a[0]-9.1f)<1e-5f && fabsf(out.line.b[0]-10.9f)<1e-5f &&
          out.line.a[1]==20 && out.line.a[2]==30,"unscaled parent endpoints and interpolation");
    check(fabsf(out.velocity[1]-62.5f)<1e-4f && out.across_damping==200 && out.along_damping==800,"parent velocity and damping");
    enabled[0]=false;
    check(!world.rope_sample(world.rope_ctx,0,1,.016f,&out),"disabled parent excludes capture");
    enabled[0]=true;enabled[1]=false;
    check(!world.rope_sample(world.rope_ctx,0,1,.016f,&out),"disabled rope excludes capture");
    enabled[1]=true;
    world.rope_transition(world.rope_ctx,0,true);
    check(events.points==7 && inside[1],"entry action fires");
    world.rope_transition(world.rope_ctx,0,false);
    check(events.points==18 && !inside[1],"exit action fires");
    uint16_t flags=ROPE_VERTICAL;memcpy(bytes+54,&flags,2);
    check(actors_bind_ropes(&actors,&world) && world.rope_kinds[0]==ROPE_CATCH_VERTICAL &&
          world.rope_kinds[1]==ROPE_CATCH_VERTICAL && !world.rope_kinds[2],"vertical catches after rebinding");
    flags=4;memcpy(bytes+54,&flags,2);
    check(!actors_bind_ropes(&actors,&world),"unknown rope flags rejected");
    free(actors.list);free(actors.taken);free(actors.owned_ropes);
    memcpy(bytes,"MR64AC05",8);
    check(actors_init(&actors,bytes,16+36,&world) && !actors.rope_records && !actors.owned_ropes,"legacy AC05 retained");
    actors_bind_events(&actors,&events);
    check(actors_bind_ropes(&actors,&world) && !world.rope_sample && !world.rope_transition,"legacy callbacks absent");
    free(actors.list);free(actors.taken);
}
int main(void) {
    geometry();
    uint8_t data[16]={0};
    level_room_t rooms[2]={{.min={-100,-100,-100},.max={100,100,100},.links={-1,-1,-1,-1,-1,-1}},
                         {.min={200,200,200},.max={300,300,300},.links={-1,-1,-1,-1,-1,-1}}};
    context_t context={.enabled=false,.sample={.line={.room=0,.a={-2,0,0},.b={2,0,0},.capture=1,.orbit=.7f},
        .across_damping=200,.along_damping=800}};
    world_t world={.data=data,.rooms=rooms,.room_count=2,.ropes=&context.sample.line,.rope_count=1,.rope_ctx=&context,
        .rope_sample=sample,.rope_transition=transition};
    player_t player;input_t input={.dt=.016f};
    const float start[3]={0,0,-1.1f};
    player_spawn(&player,&world,start,(float)M_PI,0);player.v[2]=4;
    player_tick(&player,&world,&input);
    check(player.rope==-1 && !context.enter,"disabled rope cannot catch");
    context.sample.line.room=1;context.enabled=true;context.queries=0;
    player_spawn(&player,&world,start,(float)M_PI,0);player.v[2]=4;
    player_tick(&player,&world,&input);
    check(player.rope==-1 && context.queries==0,"distant rope skipped before geometry query");
    rooms[0].links[0]=1;
    context.enabled=true;player_spawn(&player,&world,start,(float)M_PI,0);player.v[2]=4;
    for (int i=0;i<8 && player.rope<0;++i) player_tick(&player,&world,&input);
    check(player.rope==0 && context.enter==1,"neighbor-room approach catches horizontal rope");
    context.sample.line.room=0;rooms[0].links[0]=-1;
    for (int i=0;i<500;++i) player_tick(&player,&world,&input);
    check(player.rope==0 && fabsf(player.p[1]+.7f)<.0001f && fabsf(player.p[2])<.001f,"gravity swing settles at authored orbit");
    const player_t settled=player;
    input.move=.05f;player_tick(&player,&world,&input);
    const float slow=fabsf(player.v[2]);
    player=settled;input.move=1;player_tick(&player,&world,&input);
    check(slow>0 && slow<fabsf(player.v[2])*.5f,"partial analog input retains its strength");
    player=settled;input.move=0;player.v[2]=100;player_tick(&player,&world,&input);
    check(isfinite(player.p[1]) && isfinite(player.p[2]) &&
          player.v[0]*player.v[0]+player.v[1]*player.v[1]+player.v[2]*player.v[2]<=625.001f,"horizontal physics keeps player speed cap");
    player=settled;
    world.zone_damage=damage;
    player_tick(&player,&world,&input);
    check(fabsf(player.health-.984f)<2e-6f,"attached damage charged once per substep");
    input.held=ACT_JUMP;player_tick(&player,&world,&input);
    check(fabsf(player.health-.968f)<2e-6f,"release charges attached and free substeps once");
    world.zone_damage=NULL;
    check(player.rope==-1 && context.exit==1 && player.v[1]<-1 && fabsf(player.v[2])<.1f && player.rope_cooldown>0,"radial release and cooldown");
    for (int i=0;i<5;++i) player_tick(&player,&world,&input);
    check(player.rope==-1 && context.enter==1 && context.exit==1,"held jump does not recapture");
    // Existing fixed vertical rope remains a separate accepted controller.
    level_rope_t legacy={.room=0,.a={0,0,0},.b={0,4,0},.capture=.5f,.orbit=.3f};
    world.rope_sample=NULL;world.rope_transition=NULL;world.ropes=&legacy;
    player_spawn(&player,&world,(float[]){0,1,-.3f},(float)M_PI,0);player.rope=0;
    input.held=0;player_tick(&player,&world,&input);
    check(player.p[1]==1 && player.v[1]==0,"legacy vertical gravity suspension");
    input.held=ACT_JUMP;player_tick(&player,&world,&input);
    check(player.rope==-1 && fabsf(player.v[2]-3.8f)<1e-5f && player.v[1]==0,"legacy vertical push retained");
    printf("{\"passed\":%s,\"synthetic\":true}\n",failures ? "false":"true");
    return failures ? 1:0;
}
