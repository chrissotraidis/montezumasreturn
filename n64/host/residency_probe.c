// Synthetic cache lifecycle/eviction; no original game data.
#include "residency.h"
#include <stdio.h>
#include <string.h>
static int failures,reads,flushes,drops;
#define CHECK(x) do { if (!(x)) { fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);++failures; } } while(0)
typedef struct { const uint8_t *data;uint32_t offset,size; } gpu_read_t;
static gpu_read_t queued[128];
static unsigned queued_count;
static void queue_read(const uint8_t *data,uint32_t offset,uint32_t size) {
    CHECK(data && queued_count<128);
    if (data && queued_count<128) queued[queued_count++]=(gpu_read_t){data,offset,size};
}
static bool read_data(void *ctx,uint32_t off,void *data,uint32_t size) {
    (void)ctx;++reads;for (uint32_t i=0;i<size;++i) ((uint8_t *)data)[i]=(uint8_t)((off+i)*13+7);return true;
}
static void flush(void *ctx) {
    (void)ctx;++flushes;
    // A deferred consumer reads the original bytes only when its fence drains.
    // Eviction before this point would invalidate pointers across render frames.
    for (unsigned n=0;n<queued_count;++n)
        for (uint32_t i=0;i<queued[n].size;++i)
            CHECK(queued[n].data[i]==(uint8_t)((queued[n].offset+i)*13+7));
    queued_count=0;
}
static void evicted(void *ctx,int index) {
    ++drops;
    if (ctx) {
        const residency_cache_t *c=ctx;
        for (unsigned i=0;i<queued_count;++i) CHECK(queued[i].data!=c->entries[index].data);
    }
}
int main(void) {
    residency_cache_t c;
    CHECK(residency_init(&c,4,64,true,NULL,read_data));c.flush=flush;c.evicted=evicted;
    for (int i=0;i<4;++i) c.entries[i]=(residency_entry_t){.offset=(uint32_t)(31*i),.size=23};
    c.entries[0].keep=true;
    const uint8_t *a=residency_get(&c,0,true);CHECK(a && a[7]==(uint8_t)(7*13+7));
    CHECK(residency_get(&c,1,true)!=NULL && c.bytes==64 && c.peak==64);
    CHECK(residency_get(&c,2,false)!=NULL && c.entries[0].data && !c.entries[1].data);
    CHECK(reads==3 && flushes==1 && drops==1 && c.bytes==64);
    c.entries[2].keep=true;CHECK(residency_get(&c,3,false)==NULL);
    c.entries[0].keep=false;CHECK(residency_trim(&c) && c.bytes==32 && !c.entries[0].data);
    CHECK(residency_get(&c,2,false)!=NULL && reads==3);
    c.strict_keep=false;CHECK(residency_get(&c,3,false)!=NULL);
    CHECK(residency_get(&c,0,false)!=NULL && !c.entries[2].data);
    CHECK(c.bytes<=c.limit);CHECK(residency_destroy(&c) && c.entries==NULL);
    CHECK(residency_init(&c,1,32,true,NULL,read_data));
    c.entries[0].size=16;CHECK(residency_get(&c,0,true)!=NULL);
    CHECK(!residency_trim(&c) && !residency_destroy(&c) && c.entries[0].data);
    c.flush=flush;CHECK(residency_destroy(&c) && !c.entries);
    // Reuse unkept payloads over multiple frames, then force bounded eviction.
    // Protected entries must survive and deferred GPU readers must drain first.
    CHECK(residency_init(&c,8,64,true,&c,read_data));c.flush=flush;c.evicted=evicted;
    for (int i=0;i<8;++i) c.entries[i]=(residency_entry_t){.offset=(uint32_t)(31*i),.size=16};
    c.entries[0].keep=c.entries[1].keep=true;
    for (int i=0;i<4;++i) queue_read(residency_get(&c,i,true),c.entries[i].offset,16);
    const uint8_t *protected0=c.entries[0].data,*protected1=c.entries[1].data;
    const int warm_reads=reads,previous_flushes=flushes;
    for (int frame=0;frame<20;++frame) {
        queue_read(residency_get(&c,0,true),0,16);
        queue_read(residency_get(&c,2,true),62,16);
    }
    CHECK(reads==warm_reads && c.bytes==64);
    queue_read(residency_get(&c,4,true),124,16);
    CHECK(!c.entries[3].data && flushes>previous_flushes);
    for (int frame=0;frame<80;++frame) {
        const int id=2+frame%6;
        queue_read(residency_get(&c,id,true),c.entries[id].offset,16);
        queue_read(residency_get(&c,0,true),0,16);
        queue_read(residency_get(&c,1,true),31,16);
        CHECK(c.bytes<=c.limit && c.entries[0].data==protected0 && c.entries[1].data==protected1);
    }
    CHECK(residency_destroy(&c) && !c.entries && !queued_count);
    // Exact fit includes allocator padding and preserves existing GPU readers.
    CHECK(residency_init(&c,2,80,true,&c,read_data));c.flush=flush;c.evicted=evicted;
    c.entries[0]=(residency_entry_t){.offset=11,.size=17,.keep=true};
    c.entries[1]=(residency_entry_t){.offset=41,.size=33};
    queue_read(residency_get(&c,0,true),11,17);
    const uint8_t *warm0=c.entries[0].data;
    const int before_prewarm=reads;
    CHECK(residency_prewarm(&c) && c.bytes==80 && reads==before_prewarm+1);
    CHECK(c.entries[0].data==warm0 && c.entries[0].keep && c.entries[0].gpu);
    CHECK(!c.entries[1].keep && !c.entries[1].gpu);
    CHECK(c.entries[1].data && c.entries[1].data[32]==(uint8_t)((41+32)*13+7));
    CHECK(residency_prewarm(&c) && reads==before_prewarm+1);
    CHECK(residency_destroy(&c) && !queued_count);
    // Oversized/invalid catalogues must decline before any mutation or I/O,
    // even when another entry is already protected and has pending GPU users.
    CHECK(residency_init(&c,2,80,true,&c,read_data));c.flush=flush;c.evicted=evicted;
    c.entries[0]=(residency_entry_t){.offset=11,.size=17,.keep=true};
    c.entries[1]=(residency_entry_t){.offset=41,.size=49};
    queue_read(residency_get(&c,0,true),11,17);
    warm0=c.entries[0].data;
    const int before_decline=reads,decline_flushes=flushes,decline_drops=drops;
    CHECK(!residency_prewarm(&c) && reads==before_decline && c.bytes==32);
    c.entries[1].size=UINT32_MAX;
    CHECK(!residency_prewarm(&c) && reads==before_decline);
    c.entries[1].size=0;
    CHECK(!residency_prewarm(&c) && reads==before_decline);
    CHECK(c.entries[0].data==warm0 && c.entries[0].keep && c.entries[0].gpu);
    CHECK(!c.entries[1].data && flushes==decline_flushes && drops==decline_drops && queued_count==1);
    CHECK(residency_destroy(&c) && !queued_count);
    puts(failures ? "FAIL synthetic residency" : "ok synthetic residency");return failures ? 1 : 0;
}
