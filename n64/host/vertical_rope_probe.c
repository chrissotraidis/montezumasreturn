// Synthetic constraints and native-derived axial stopping observations.
#include "../engine/player.h"
#include <math.h>
#include <stdio.h>
#ifdef MR64_VERTICAL_ROPE_ROM
#include "../engine/harness.h"
#endif
static unsigned failures;
#define CHECK(x) do { if (!(x)) { ++failures;printf("FAIL vertical rope line=%d\n",__LINE__); } } while (0)
typedef struct { rope_sample_t rope;float elapsed; } context_t;
static bool sample(void *ctx,int rope,float fraction,float dt,rope_sample_t *out) {
    if (rope!=0) return false;
    const context_t *c=ctx;*out=c->rope;
    for (int k=0;k<3;++k) {
        const float displacement=out->velocity[k]*(c->elapsed+fraction*dt);
        out->line.a[k]+=displacement;out->line.b[k]+=displacement;
    }
    return true;
}
static void tick(player_t *p,world_t *w,context_t *c,const input_t *input) {
    player_tick(p,w,input);c->elapsed+=input->dt;
}
static int checks(void) {
    uint8_t data[16]={0};
    level_room_t room={.min={-1000,-1000,-1000},.max={1000,1000,1000},.links={-1,-1,-1,-1,-1,-1}};
    context_t c={.rope={.line={.room=0,.a={0,0,0},.b={0,60,0},.capture=.5f,.orbit=.3f},
        .flags=ROPE_VERTICAL|ROPE_NO_GRAVITY,.across_damping=1500,.along_damping=800}};
    world_t w={.data=data,.rooms=&room,.room_count=1,.ropes=&c.rope.line,.rope_count=1,.rope_ctx=&c,.rope_sample=sample};
    player_t p;player_spawn(&p,&w,(float[]){0,10,.3f},0,0);p.rope=0;p.v[1]=3.331504f;
    const player_t initial=p;input_t input={.dt=.024f};
    for (int i=0;i<50;++i) {
        tick(&p,&w,&c,&input);
        if (i==0) CHECK(fabsf(p.p[1]-10-.0717735f)<.00002f);
        if (i==2) CHECK(fabsf(p.p[1]-10-.1788979f)<.00003f);
    }
    CHECK(p.rope==0 && fabsf(p.p[1]-10-.4020195f)<.0004f && fabsf(p.v[1])<.001f);
    const float stopped=p.p[1];
    p=initial;c.elapsed=0;c.rope.along_damping=400;
    for (int i=0;i<50;++i) tick(&p,&w,&c,&input);
    CHECK(p.p[1]-10>(stopped-10)*1.8f);
    c.rope.along_damping=800;c.elapsed=0;p=initial;p.v[1]=0;input.move=1;
    for (int i=0;i<100;++i) tick(&p,&w,&c,&input);
    CHECK(fabsf(p.v[1]-3.3315f)<.003f);
    p=initial;p.v[1]=0;c.elapsed=0;input.move=-1;
    for (int i=0;i<100;++i) tick(&p,&w,&c,&input);
    CHECK(fabsf(p.v[1]+3.3315f)<.003f);
    p=initial;p.p[1]=59.49f;c.elapsed=0;input.move=1;
    for (int i=0;i<50;++i) tick(&p,&w,&c,&input);
    CHECK(p.p[1]==59.5f && p.v[1]==0);
    p=initial;p.p[1]=.51f;p.v[1]=-3.3315f;c.elapsed=0;input.move=-1;
    for (int i=0;i<50;++i) tick(&p,&w,&c,&input);
    CHECK(p.p[1]==.5f && p.v[1]==0);
    p=initial;p.v[1]=0;c.elapsed=0;input.move=0;c.rope.flags=ROPE_VERTICAL;
    for (int i=0;i<50;++i) tick(&p,&w,&c,&input);
    CHECK(p.p[1]<9 && p.v[1]<-1.1f && p.v[1]>-1.3f);
    c.rope.flags|=ROPE_NO_GRAVITY;c.rope.velocity[1]=1;c.elapsed=0;p=initial;p.v[1]=1;
    for (int i=0;i<50;++i) tick(&p,&w,&c,&input);
    CHECK(fabsf(p.p[1]-11.2f)<.02f && fabsf(p.v[1]-1)<.02f);
    c.rope.velocity[1]=0;c.elapsed=0;p=initial;input.held=ACT_JUMP;
    tick(&p,&w,&c,&input);
    CHECK(p.rope==-1 && p.v[1]==0 && fabsf(p.v[2]+3.8f)<.00001f);
    // Existing AC05 movement stays exact and does not acquire momentum.
    w.rope_sample=NULL;p=initial;input.held=0;input.move=1;
    tick(&p,&w,&c,&input);CHECK(p.p[1]==10+3.33f*.024f);
    input.move=0;tick(&p,&w,&c,&input);CHECK(p.v[1]==0);
    printf("vertical rope failures=%u\n",failures);return failures?1:0;
}
#ifndef MR64_VERTICAL_ROPE_ROM
int main(void) { int result=checks();printf("{\"passed\":%s}\n",result?"false":"true");return result; }
#else
int main(void) { harness_init("vertical rope dynamics");int result=checks();harness_done(result?"fail vertical rope dynamics":"ok vertical rope dynamics"); }
#endif
