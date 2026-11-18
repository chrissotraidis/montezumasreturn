#include "stream.h"
#include <libdragon.h>
#include <stdlib.h>
#include <malloc.h>
#include <string.h>

bool stream_open(stream_t *s,const char *path) {
    memset(s,0,sizeof *s);
    if (strncmp(path,"rom:/",5)) return false;
    const int size=dfs_rom_size(path+5);
    if (size<=0) return false;
    s->address=dfs_rom_addr(path+5);s->size=(uint32_t)size;
    return s->address!=0;
}
bool stream_read(void *ctx,uint32_t offset,void *data,uint32_t size) {
    stream_t *s=ctx;
    if (offset>s->size || size>s->size-offset) return false;
    data_cache_hit_writeback_invalidate(data,(size+15)&~15u);
    dma_read(data,s->address+offset,size);
    return true;
}
void *stream_header(stream_t *s,uint32_t size) {
    void *data=memalign(16,(size+15)&~15u);
    if (!data || !stream_read(s,0,data,size)) { free(data);return NULL; }
    return data;
}
static void flush(void *ctx) { (void)ctx;rspq_wait(); }
bool stream_cache(stream_t *s,int count,size_t limit,bool strict_keep) {
    if (!residency_init(&s->cache,count,limit,strict_keep,s,stream_read)) return false;
    s->cache.flush=flush;return true;
}
const uint8_t *stream_get(stream_t *s,int index,bool gpu) {
    const uint8_t *data=residency_get(&s->cache,index,gpu);
    assertf(data,"stream: cache exhausted entry %d, used %u / %u",index,
            (unsigned)s->cache.bytes,(unsigned)s->cache.limit);
    return data;
}
