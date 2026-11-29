// Large synthetic state: compact/dense compatibility and atomic validation.
#include "snapshot.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void bodies_refresh(bodies_t *b) { (void)b; }
static int failed;
static void expect(bool value,const char *message) {
    if (!value) { fprintf(stderr,"FAIL %s\n",message);++failed; }
}
static void word(uint8_t *p,uint32_t value) {
    for (int k=0;k<4;++k) p[k]=(uint8_t)(value>>(24-8*k));
}
static void crc(uint8_t *p,size_t size) {
    memset(p+12,0,4);word(p+12,snapshot_crc(p,size));
}
static size_t changed_float(const uint8_t *a,const uint8_t *b,size_t size) {
    for (size_t i=SNAPSHOT_HEADER;i+4<=size;++i) if (a[i]!=b[i]) return i;
    return size;
}
int main(void) {
    enum { COUNT=512 };
    body_t *list=calloc(COUNT,sizeof *list);
    object_instance_t *instances=calloc(COUNT,sizeof *instances);
    if (!list || !instances) return 2;
    for (int i=0;i<COUNT;++i) {
        instances[i].path_count=(uint32_t)i%4;
        list[i].inst=&instances[i];list[i].awake=i%2;list[i].enabled=true;
        for (int k=0;k<3;++k) {
            list[i].dir[k]=(int8_t)(k-1);list[i].on[k]=(i+k)%2;
            if ((uint32_t)k<instances[i].path_count) {
                list[i].theta[k]=(i+1)*.125f+k;list[i].linear[k]=(i+1)*.25f+k;
            }
        }
    }
    bodies_t bodies={.list=list,.count=COUNT};world_t world={.bodies=&bodies,.room_count=1};
    uint32_t stock[2]={1,3};
    events_t events={.points=42,.checkpoint=true,.inventory_items=2,.inventory_counts=stock};
    actors_t actors={0};animations_t animations={0};
    campaign_t campaign={.lives=2,.deaths=1,.seconds=123};
    player_t player={.p={1,2,3},.room=0,.health=.7f,.air=1,.rope=-1,.seen_count=1,.seen={0}};
    world.swim[SWIM_PERIOD]=1;world.swim[SWIM_TURN_MAX]=1;world.swim[SWIM_PITCH_LIMIT]=1.5f;
    player.air=.6f;player.swim_clock=.2f;player.pitch_rate=.4f;player.water_mode=2;player.swim_pitch=-.8f;
    snapshot_state_t state={&world,&events,&actors,&animations,&campaign,&player,0x2468ace0};
    uint8_t data[SNAPSHOT_MAX],again[SNAPSHOT_MAX],legacy[SNAPSHOT_MAX],other[SNAPSHOT_MAX];
    const size_t length=snapshot_write(&state,7,data,SNAPSHOT_DENSE_LIMIT);
    expect(length>SNAPSHOT_HEADER && length<=SNAPSHOT_DENSE_LIMIT && data[39]==31,"large compact record fits Pak cap");
    expect(snapshot_write(&state,7,again,sizeof again)==length && !memcmp(data,again,length),"canonical layout independent of buffer capacity");
    uint32_t generation=0;
    expect(snapshot_validate(&state,data,length,&generation) && generation==7,"compact validation");
    list[1].theta[0]=999;list[2].linear[1]=999;list[0].on[2]=!list[0].on[2];events.points=0;stock[0]=stock[1]=0;player.air=1;player.swim_pitch=0;
    expect(snapshot_read(&state,data,length,NULL),"compact read");
    expect(stock[0]==1 && stock[1]==3 && player.air==.6f && player.swim_pitch==-.8f,"compact inventory and swimming extensions restored");
    expect(snapshot_write(&state,7,again,sizeof again)==length && !memcmp(data,again,length),"authored floats and all flags restored");
    expect(!snapshot_write(&state,7,again,length-1),"compact capacity enforced");

    // A signed-zero tail must not be silently erased by a compact encoding.
    list[0].theta[2]=-0.0f;
    const size_t dense=snapshot_write(&state,7,legacy,sizeof legacy);
    expect(dense>SNAPSHOT_DENSE_LIMIT && !(legacy[39]&8) && dense-length==6144,"noncanonical tail retains dense layout");
    expect(snapshot_read(&state,legacy,dense,NULL) && signbit(list[0].theta[2]),"dense signed-zero compatibility");
    expect(snapshot_write(&state,7,again,sizeof again)==dense && !memcmp(legacy,again,dense),"dense legacy byte identity");
    expect(!snapshot_write(&state,7,again,SNAPSHOT_DENSE_LIMIT),"nonzero tail cannot be discarded to fit");
    list[0].theta[2]=1;
    expect(snapshot_write(&state,7,other,sizeof other)==dense,"comparison dense state");
    const size_t tail=changed_float(legacy,other,dense);
    expect(tail+4<=dense && legacy[tail]==0x80 && legacy[tail+1]==0 && legacy[tail+2]==0 && legacy[tail+3]==0,"locate legacy tail field");
    if (tail+4>dense) return 2;
    // This is the former all-zero dense layout, with a valid updated CRC.
    memset(legacy+tail,0,4);crc(legacy,dense);list[0].theta[2]=0;
    expect(snapshot_read(&state,legacy,dense,NULL),"old large zero-tail dense record readable");
    expect(snapshot_write(&state,7,again,SNAPSHOT_DENSE_LIMIT)==length && !memcmp(data,again,length),"old large dense state canonicalizes to compact");

    // Authored signed zero is meaningful serialized state and remains intact.
    list[1].theta[0]=-0.0f;
    expect(snapshot_write(&state,7,other,sizeof other)==length && (other[39]&8),"authored signed zero remains compact");
    list[1].theta[0]=1;
    expect(snapshot_read(&state,other,length,NULL) && signbit(list[1].theta[0]),"authored signed zero preserved");
    expect(snapshot_write(&state,7,again,sizeof again)==length && !memcmp(other,again,length),"authored signed-zero byte identity");
    const size_t used=changed_float(data,other,length);
    expect(used+4<=length,"locate authored float");
    expect(snapshot_read(&state,data,length,NULL),"restore baseline");
    if (used+4>length) return 2;
    word(other+used,0x7fc00000);crc(other,length);
    expect(!snapshot_read(&state,other,length,NULL),"valid-CRC compact NaN rejected");
    expect(snapshot_write(&state,7,again,sizeof again)==length && !memcmp(data,again,length),"compact semantic rejection atomicity");
    memcpy(other,data,length);other[39]|=32;crc(other,length);
    expect(!snapshot_read(&state,other,length,NULL),"unknown feature rejected");
    expect(snapshot_write(&state,7,again,sizeof again)==length && !memcmp(data,again,length),"feature rejection atomicity");
    instances[1].path_count=4;
    expect(!snapshot_validate(&state,data,length,NULL),"invalid loaded path metadata rejected");
    instances[1].path_count=1;
    expect(snapshot_write(&state,7,again,sizeof again)==length && !memcmp(data,again,length),"metadata rejection did not apply state");
    // Cross the Pak boundary by adding independent pickup flags, including
    // a partially occupied final byte. A CRC-valid nonzero padding bit fails.
    actors.pickup_count=(int)(SNAPSHOT_DENSE_LIMIT-length)+9;
    actors.pickup_count|=1;
    actors.taken=calloc(actors.pickup_count,sizeof *actors.taken);
    if (!actors.taken) return 2;
    for (int i=0;i<actors.pickup_count;++i) actors.taken[i]=i%3==1;
    const size_t packed=snapshot_write(&state,9,other,SNAPSHOT_DENSE_LIMIT);
    expect(packed==length+(actors.pickup_count+7u)/8 && (other[38]&8),"over-limit pickup flags pack");
    memset(actors.taken,0,actors.pickup_count*sizeof *actors.taken);
    expect(snapshot_read(&state,other,packed,NULL),"restore packed flags");
    for (int i=0;i<actors.pickup_count;++i) expect(actors.taken[i]==(i%3==1),"pickup flag restored");
    actors.taken[actors.pickup_count-1]=!actors.taken[actors.pickup_count-1];
    expect(snapshot_write(&state,9,again,sizeof again)==packed,"repack changed final pickup");
    const size_t last_bitmap=changed_float(again,other,packed);
    if (last_bitmap>=packed) return 2;
    other[last_bitmap]|=0x80;crc(other,packed);
    expect(!snapshot_read(&state,other,packed,NULL),"reject set pickup padding");
    expect(snapshot_write(&state,9,legacy,sizeof legacy)==packed && !memcmp(again,legacy,packed),"invalid pickup record preserves state");
    free(actors.taken);actors.taken=NULL;actors.pickup_count=0;
    enum { OBJECTS=740 };
    bool enabled[OBJECTS]={0},inside[OBJECTS]={0};
    int32_t counters[OBJECTS]={0};
    events.object_count=OBJECTS;events.enabled=enabled;events.inside=inside;events.counter=counters;
    for (int i=0;i<OBJECTS;++i) { enabled[i]=i%2;inside[i]=i%3==0; }
    counters[3]=-17;counters[4]=INT32_MAX;
    const size_t sparse=snapshot_write(&state,11,other,SNAPSHOT_DENSE_LIMIT);
    expect(sparse && (other[38]&16),"over-limit events compact");
    counters[3]=0;counters[4]=0;enabled[1]=false;inside[0]=false;
    expect(snapshot_read(&state,other,sparse,NULL) && counters[3]==-17 && counters[4]==INT32_MAX &&
           enabled[1] && inside[0],"signed counters and event flags restored");
    enabled[1]=false;
    expect(snapshot_write(&state,11,again,sizeof again)==sparse,"repack changed event");
    const size_t event_flag=changed_float(again,other,sparse);
    if (event_flag>=sparse) return 2;
    other[event_flag]|=8;crc(other,sparse);
    expect(!snapshot_read(&state,other,sparse,NULL),"unknown event flag rejected");
    expect(snapshot_write(&state,11,legacy,sizeof legacy)==sparse && !memcmp(again,legacy,sparse),
           "failed event validation preserves progress");
    for (int i=0;i<OBJECTS;++i) counters[i]=i+1;
    const size_t packed_bodies=snapshot_write(&state,12,other,SNAPSHOT_DENSE_LIMIT);
    expect(packed_bodies && (other[38]&64),"body flags compact before rejecting an oversized stage");
    list[0].dir[0]=1;list[0].on[1]=false;list[0].awake=true;list[0].enabled=false;
    expect(snapshot_read(&state,other,packed_bodies,NULL) && list[0].dir[0]==-1 &&
           list[0].on[1] && !list[0].awake && list[0].enabled,"packed body state restored");
    list[0].dir[0]=0;
    expect(snapshot_write(&state,12,again,sizeof again)==packed_bodies,"repack changed body direction");
    const size_t direction_byte=changed_float(again,other,packed_bodies);
    if (direction_byte>=packed_bodies) return 2;
    other[direction_byte]|=3u<<5;crc(other,packed_bodies);
    expect(!snapshot_read(&state,other,packed_bodies,NULL) && list[0].dir[0]==0,
           "reserved direction rejected atomically");
    events.object_count=0;
    list[1].theta[0]=NAN;
    expect(!snapshot_write(&state,7,again,sizeof again),"authored nonfinite state rejected");
    list[1].theta[0]=.25f;list[0].linear[2]=NAN;
    expect(!snapshot_write(&state,7,again,sizeof again),"unused nonfinite state rejected");
    printf("{\"passed\":%s,\"bodies\":%d,\"compact_bytes\":%zu,\"dense_bytes\":%zu,\"saved_bytes\":%zu}\n",
           failed ? "false" : "true",COUNT,length,dense,dense-length);
    free(instances);free(list);return failed ? 1 : 0;
}
