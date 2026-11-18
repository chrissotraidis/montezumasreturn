// Synthetic cache lifecycle/eviction; no original game data.
#include "residency.h"
#include <stdio.h>
#include <string.h>
static int failures,reads,flushes,drops;
#define CHECK(x) do { if (!(x)) { fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);++failures; } } while(0)
static bool read_data(void *ctx,uint32_t off,void *data,uint32_t size) {
    (void)ctx;++reads;for (uint32_t i=0;i<size;++i) ((uint8_t *)data)[i]=(uint8_t)((off+i)*13+7);return true;
}
static void flush(void *ctx) { (void)ctx;++flushes; }
static void evicted(void *ctx,int index) { (void)ctx;(void)index;++drops; }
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
    puts(failures ? "FAIL synthetic residency" : "ok synthetic residency");return failures ? 1 : 0;
}
