#include "residency.h"
#include <stdlib.h>
#include <string.h>
#ifdef N64
#include <malloc.h>
#endif

static size_t allocation(const residency_entry_t *entry) { return ((size_t)entry->size+15)&~(size_t)15; }
bool residency_init(residency_cache_t *c,int count,size_t limit,bool strict_keep,
                    void *ctx,bool (*read)(void *,uint32_t,void *,uint32_t)) {
    if (count<0 || !limit || !read) return false;
    *c=(residency_cache_t){.count=count,.limit=limit,.strict_keep=strict_keep,.ctx=ctx,.read=read};
    c->entries=calloc((size_t)(count ? count : 1),sizeof *c->entries);
    return c->entries!=NULL;
}
void residency_clear_gpu(residency_cache_t *c) { for (int i=0;i<c->count;++i) c->entries[i].gpu=false; }
static bool drop(residency_cache_t *c,int index) {
    residency_entry_t *e=&c->entries[index];
    if (!e->data) return true;
    if (e->gpu) {
        if (!c->flush) return false;
        c->flush(c->ctx);residency_clear_gpu(c);
    }
    if (c->evicted) c->evicted(c->ctx,index);
    free(e->data);e->data=NULL;e->gpu=false;c->bytes-=allocation(e);++c->evictions;
    return true;
}
const uint8_t *residency_get(residency_cache_t *c,int index,bool gpu) {
    if (index<0 || index>=c->count) return NULL;
    residency_entry_t *e=&c->entries[index];e->used=++c->clock;
    if (e->data) { e->gpu|=gpu;return e->data; }
    const size_t bytes=allocation(e);
    if (!bytes || bytes>c->limit) return NULL;
    while (c->bytes+bytes>c->limit) {
        int oldest=-1;
        for (int i=0;i<c->count;++i) {
            const residency_entry_t *p=&c->entries[i];
            if (!p->data || (c->strict_keep && p->keep) || (p->gpu && !c->flush)) continue;
            if (oldest<0 || (int32_t)(p->used-c->entries[oldest].used)<0) oldest=i;
        }
        if (oldest<0 || !drop(c,oldest)) return NULL;
    }
#ifdef N64
    uint8_t *data=memalign(16,bytes);
#else
    uint8_t *data=aligned_alloc(16,bytes);
#endif
    if (!data) return NULL;
    if (!c->read(c->ctx,e->offset,data,e->size)) { free(data);return NULL; }
    e->data=data;e->gpu=gpu;c->bytes+=bytes;if (c->bytes>c->peak) c->peak=c->bytes;
    ++c->loads;c->read_bytes+=e->size;return data;
}
bool residency_prewarm(residency_cache_t *c) {
    size_t total=0;
    for (int i=0;i<c->count;++i) {
        const size_t bytes=allocation(&c->entries[i]);
        if (!bytes || bytes>c->limit-total) return false;
        total+=bytes;
    }
    for (int i=0;i<c->count;++i)
        if (!residency_get(c,i,false)) return false;
    return true;
}
bool residency_trim(residency_cache_t *c) {
    for (int i=0;i<c->count;++i) if (!c->entries[i].keep && !drop(c,i)) return false;
    return true;
}
bool residency_destroy(residency_cache_t *c) {
    if (!c || !c->entries) return true;
    for (int i=0;i<c->count;++i) if (!drop(c,i)) return false;
    free(c->entries);memset(c,0,sizeof *c);return true;
}
