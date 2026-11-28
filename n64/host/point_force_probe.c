// Production event-bound force queries; synthetic cases and optional native CSV.
#include "../engine/events.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#ifdef MR64_POINT_FORCE_ROM
#include "../engine/harness.h"
#endif
static int failures;
#define CHECK(x) do { if (!(x)) { ++failures;printf("FAIL point field line=%d\n",__LINE__); } } while (0)
static void put_float(uint8_t *p,float f) {
    uint32_t bits;memcpy(&bits,&f,4);
    for (int k=0;k<4;++k) p[k]=(uint8_t)(bits>>(24-8*k));
}
static object_instance_t instance;
static body_t body;
static bodies_t bodies;
static world_t world;
static events_t events;
static event_object_t object;
static bool enabled;
static uint8_t data[36];
static void configure(const float origin[3],float magnitude,unsigned falloff) {
    memcpy(data,"MR64FZ01",8);data[9]=1;data[11]=20;data[19]=(uint8_t)falloff;
    for (int k=0;k<3;++k)put_float(data+20+4*k,origin[k]);
    put_float(data+32,magnitude);
    CHECK(events_forces(&events,data,sizeof data));events_bind_world(&events,&world);
}
static void setup(void) {
    instance=(object_instance_t){0};body=(body_t){.inst=&instance,.scale=1};
    body.now=(xform_t){{1,0,0,0,1,0,0,0,1},{0,0,0}};
    bodies=(bodies_t){.list=&body,.count=1};world=(world_t){.bodies=&bodies};
    object=(event_object_t){.kind=EV_FORCE,.parent=-1,.instance=0,.flags=EV_HAS_ZONE,
                           .box={-4,-4,-4,4,4,4}};
    enabled=true;events=(events_t){.objects=&object,.object_count=1,.enabled=&enabled,.bodies=&bodies};
}
static void check_sample(const float p[3],const float expected[3]) {
    float result[3]={999,999,999};world.zone_acceleration(world.zone_acceleration_ctx,p,result);
    for(int k=0;k<3;++k)CHECK(fabsf(result[k]-expected[k])<.0001f);
}
static int synthetic(void) {
    setup();const float zero[3]={0};configure(zero,10,0);
    check_sample((float[3]){0,0,0},zero);
    check_sample((float[3]){.3f,0,0},zero);
    check_sample((float[3]){.4f,0,0},(float[3]){10,0,0});
    check_sample((float[3]){3,4,0},(float[3]){6,8,0});
    check_sample((float[3]){4.001f,0,0},zero);
    configure(zero,-10,1);check_sample((float[3]){3,4,0},(float[3]){-1.2f,-1.6f,0});
    enabled=false;check_sample((float[3]){1,0,0},zero);enabled=true;
    configure((float[3]){0,-1,0},100,1);body.now.t[0]=12;
    check_sample((float[3]){13,0,0},(float[3]){50,50,0});
    // A rotated local origin follows the body frame.
    body.now=(xform_t){{0,-1,0,1,0,0,0,0,1},{0,0,0}};
    check_sample((float[3]){2,0,0},(float[3]){100,0,0});
    data[19]=2;CHECK(!events_forces(&events,data,sizeof data));data[19]=1;
    CHECK(!events_forces(&events,data,sizeof data-1));
    CHECK(!events_forces(&events,NULL,0));
    put_float(data+32,INFINITY);CHECK(!events_forces(&events,data,sizeof data));
    free(events.forces);events.forces=NULL;
    // Static directional fields retain their arithmetic and query order, but
    // their authored event can disable and re-enable the field.
    memset(data,0,sizeof data);memcpy(data,"MR64FZ02",8);data[9]=1;data[11]=20;
    data[19]=FORCE_GATE;data[21]=2;data[23]=3;
    object.kind=EV_FORCE_GATE;object.room=2;
    CHECK(events_forces(&events,data,sizeof data));events_bind_world(&events,&world);
    CHECK(world.zone_enabled && !world.zone_acceleration);
    CHECK(world.zone_enabled(world.zone_enabled_ctx,2,3));
    uint8_t sphere[56];
    memcpy(sphere,data,sizeof data);memset(sphere+36,0,20);
    memcpy(sphere,"MR64FZ04",8);sphere[15]=1;sphere[37]=2;sphere[39]=3;
    put_float(sphere+40,1);put_float(sphere+44,2);put_float(sphere+48,3);put_float(sphere+52,21);
    CHECK(events_forces(&events,sphere,sizeof sphere));events_bind_world(&events,&world);
    CHECK(world.zone_weight);
    CHECK(world.zone_weight(world.zone_enabled_ctx,2,3,(float[3]){1,2,3})==1);
    CHECK(fabsf(world.zone_weight(world.zone_enabled_ctx,2,3,(float[3]){4,6,3})-16.f/21)<1e-6f);
    CHECK(world.zone_weight(world.zone_enabled_ctx,2,3,(float[3]){1,12.5f,3})==.5f);
    CHECK(world.zone_weight(world.zone_enabled_ctx,2,3,(float[3]){1,23,3})==0);
    CHECK(world.zone_weight(world.zone_enabled_ctx,2,3,(float[3]){1,24,3})==0);
    CHECK(world.zone_weight(world.zone_enabled_ctx,2,4,(float[3]){1,24,3})==1);
    sphere[39]=4;CHECK(!events_forces(&events,sphere,sizeof sphere));sphere[39]=3;
    put_float(sphere+52,0);CHECK(!events_forces(&events,sphere,sizeof sphere));
    CHECK(!events_forces(&events,sphere,sizeof sphere-1));
    enabled=false;CHECK(!world.zone_enabled(world.zone_enabled_ctx,2,3));
    CHECK(world.zone_enabled(world.zone_enabled_ctx,2,4));
    enabled=true;CHECK(world.zone_enabled(world.zone_enabled_ctx,2,3));
    data[21]=3;CHECK(!events_forces(&events,data,sizeof data));data[21]=2;
    data[24]=1;CHECK(!events_forces(&events,data,sizeof data));data[24]=0;
    data[19]=3;CHECK(!events_forces(&events,data,sizeof data));data[19]=FORCE_GATE;
    data[7]='1';CHECK(!events_forces(&events,data,sizeof data));data[7]='2';
    CHECK(!events_forces(&events,data,sizeof data-1));CHECK(!events_forces(&events,NULL,0));
    // The same object controls its home room and the declared extra room.
    uint8_t extra[56]={0};
    memcpy(extra,data,sizeof data);extra[7]='3';extra[9]=2;
    extra[39]=FORCE_ADDITIONAL_ROOM;extra[41]=1;extra[43]=7;
    bodies.room_count=3;
    CHECK(events_forces(&events,extra,sizeof extra));events_bind_world(&events,&world);
    enabled=false;
    CHECK(!world.zone_enabled(world.zone_enabled_ctx,2,3));
    CHECK(!world.zone_enabled(world.zone_enabled_ctx,1,7));
    enabled=true;CHECK(world.zone_enabled(world.zone_enabled_ctx,1,7));
    extra[41]=3;CHECK(!events_forces(&events,extra,sizeof extra));extra[41]=1;
    extra[41]=2;CHECK(!events_forces(&events,extra,sizeof extra));extra[41]=1;
    extra[7]='2';CHECK(!events_forces(&events,extra,sizeof extra));extra[7]='3';
    free(events.forces);events.forces=NULL;
    printf("point force synthetic failures=%d\n",failures);return failures?1:0;
}
#ifndef MR64_POINT_FORCE_ROM
static int native_csv(const char *path) {
    FILE *input=fopen(path,"r");if(!input)return 2;
    setup();char line[4096];unsigned count=0;float worst=0;
    if(!fgets(line,sizeof line,input)){fclose(input);return 2;}
    while(fgets(line,sizeof line,input)) {
        float fields[34];int n=0;
        for(char *word=strtok(line,",");word && n<34;word=strtok(NULL,","))fields[n++]=strtof(word,NULL);
        if(n!=34){++failures;break;}
        CHECK(fields[3]==1);
        const float origin[3]={fields[11],fields[12],fields[13]};configure(origin,fields[14],(unsigned)fields[15]);
        for(int k=0;k<9;++k)body.now.r[k]=fields[22+k];
        for(int k=0;k<3;++k)body.now.t[k]=fields[31+k];
        float acceleration[3];world.zone_acceleration(world.zone_acceleration_ctx,fields+5,acceleration);
        for(int k=0;k<3;++k){const float error=fabsf(acceleration[k]*fields[4]-fields[16+k]);worst=fmaxf(worst,error);CHECK(error<.002f);CHECK(fields[19+k]==0);}
        ++count;
    }
    fclose(input);free(events.forces);CHECK(count>0);
    printf("native point force samples=%u worst_error=%.9g failures=%d\n",count,worst,failures);return failures?1:0;
}
int main(int argc,char **argv){return argc==2?native_csv(argv[1]):synthetic();}
#else
int main(void){harness_init("point force differential");int result=synthetic();harness_done(result?"fail point force synthetic":"ok point force synthetic");}
#endif
