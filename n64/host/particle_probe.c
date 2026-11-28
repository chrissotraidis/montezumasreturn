// Synthetic emitter clock, capacity and restart checks. No game data.
#include "particles.h"
#include <stdio.h>
#include <string.h>
#include <math.h>

void actors_passive_step(actor_t *a,const world_t *w,float dt) { (void)w; for (int k=0;k<3;++k) a->p[k]+=a->v[k]*dt; }
void actors_passive_step_cached(actor_t *a,const world_t *w,float dt,scene_empty_region_t *cache) {
    (void)cache;actors_passive_step(a,w,dt);
}
void actors_bubble_step(actor_t *a,const world_t *w,float dt,scene_empty_region_t *cache,
                       float lift,const float impulse[3]) {
    for (int k=0;k<3;++k) a->v[k]+=impulse[k];
    a->v[1]+=lift*dt;
    actors_passive_step_cached(a,w,dt,cache);
}
void actors_strike_movable(actor_t *a,const player_t *p) { (void)a;(void)p; }
int world_locate(const world_t *w,int r,const float p[3]) { (void)w;(void)p;return r; }
static void integer(uint8_t *p,uint32_t value,int bytes) { for (int i=0;i<bytes;++i) p[i]=(uint8_t)(value>>(8*(bytes-i-1))); }
static void real(uint8_t *p,float f) { uint32_t v;memcpy(&v,&f,4);integer(p,v,4); }
static int check(bool yes,const char *label) { if (!yes) fprintf(stderr,"FAIL %s\n",label);return !yes; }
static bool extent_valid(const particles_t *p) {
    int extent=0,active=0;
    for (int i=0;i<p->capacity;++i) if (p->list[i].remaining>0) {extent=i+1;++active;}
    return extent==p->extent && active==p->active;
}
int main(void) {
    uint8_t raw[236]={0}; memcpy(raw,"MR64PT01",8);integer(raw+8,1,2);integer(raw+10,4,2);real(raw+12,.1f);
    uint8_t *r=raw+16;integer(r+6,4,2);real(r+8,.01f);real(r+12,.01f);integer(r+16,1,4);real(r+20,.025f);
    real(r+24,1);real(r+36,2);
    for (int i=0;i<6;++i) real(r+72+4*i,1);
    r[96+20]=ACTOR_MOVABLE;real(r+96+44,.1f);real(r+96+48,20);
    object_instance_t instance={.scale={1,1,1}};
    body_t body={.inst=&instance,.scale=1,.before={{1,0,0,0,1,0,0,0,1},{3,4,5}}};
    bodies_t bodies={.list=&body,.count=1};world_t world={.bodies=&bodies,.room_count=1};
    event_object_t object={.parent=-1,.instance=0};bool enabled=true;int32_t counter=0;
    events_t events={.objects=&object,.object_count=1,.enabled=&enabled,.counter=&counter};
    player_t player={.seen={0},.seen_count=1};particles_t p;
    int failed=check(particles_init(&p,raw,sizeof raw,&world,&events),"initialize");
    failed+=check(particles_tick(&p,&player,.09f) && !p.births && p.emitters[0].timer==.01f,"OFF freezes countdown");
    counter=1;failed+=check(particles_tick(&p,&player,.035f) && p.births==3 && extent_valid(&p),"one production per period");
    failed+=check(p.list[0].body.p[0]>=4 && p.list[0].body.p[0]<4.1f,"normalized factory frame");
    counter=0;failed+=check(particles_tick(&p,&player,.1f) && p.active==0 && p.expired==3 && p.extent==0,"finite lifetime while emitter OFF");
    counter=1;failed+=check(!particles_tick(&p,&player,.025f) && p.rejected==1 && p.births==4,"capacity proof fails closed");
    particles_reset(&p);p.defs[0].chance=16;
    failed+=check(particles_tick(&p,&player,.09f),"random schedule");
    const uint32_t rng=p.emitters[0].random,births=p.births;const float timer=p.emitters[0].timer;
    particles_reset(&p);failed+=check(particles_tick(&p,&player,.09f) && p.births==births && p.emitters[0].random==rng && p.emitters[0].timer==timer,"deterministic restart");
    failed+=check(!particles_tick(&p,&player,.101f) && !particles_tick(&p,&player,NAN),"oversize/nonfinite tick rejected");
    particles_t empty={.max_tick=.1f};
    failed+=check(particles_tick(&empty,&player,.2f) && !particles_tick(&empty,&player,NAN),
                  "emitter-free retail recording accepts a finite 200 ms step");
    // A large sparse pool must retain occupied slots across holes, expiration
    // and lowest-slot reuse. Tail bounds are derived and clear on reset.
    integer(raw+10,1024,2);integer(r+6,501,2);real(r+8,.013f);real(r+20,.055f);
    particles_t wide;failed+=check(particles_init(&wide,raw,sizeof raw,&world,&events),"sparse initialize");
    failed+=check(wide.query_cache && wide.query_capacity==32,"bounded query cache");
    int shrink=0,holes=0;
    for (int t=0;t<200;++t) {
        counter=t%70<45;const int previous=wide.extent;
        failed+=check(particles_tick(&wide,&player,(float)(16+t%25)/1000) && extent_valid(&wide),"sparse expiry and reuse");
        shrink+=wide.extent<previous;
        for (int i=0;i<wide.extent;++i) holes+=wide.list[i].remaining<=0;
    }
    failed+=check(shrink && holes,"sparse holes and shrinking tail exercised");
    wide.query_cache[0].valid=true;
    particles_clear(&wide);failed+=check(wide.extent==0 && extent_valid(&wide) && !wide.query_cache[0].valid,"clear tail and cache");
    particles_reset(&wide);failed+=check(wide.extent==0 && extent_valid(&wide) && wide.births==0,"restart tail");
    printf("{\"passed\":%s,\"synthetic\":true}\n",failed ? "false" : "true");return failed ? 1 : 0;
}
