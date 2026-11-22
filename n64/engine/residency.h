// Bounded immutable payload cache. Portable; the backend supplies ROM or host I/O.
#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef struct {
    uint32_t offset,size,used;
    uint8_t *data;
    bool keep,gpu;
} residency_entry_t;
typedef struct {
    residency_entry_t *entries;
    int count;
    size_t limit,bytes,peak;
    uint32_t clock,loads,evictions,read_bytes;
    bool strict_keep;
    void *ctx;
    bool (*read)(void *ctx,uint32_t offset,void *data,uint32_t size);
    void (*flush)(void *ctx);
    void (*evicted)(void *ctx,int index);
} residency_cache_t;

bool residency_init(residency_cache_t *cache,int count,size_t limit,bool strict_keep,
                    void *ctx,bool (*read)(void *,uint32_t,void *,uint32_t));
// Returned bytes remain valid until another get/trim on this cache. GPU-marked
// entries require the backend's flush before eviction. The caller owns no bytes.
const uint8_t *residency_get(residency_cache_t *cache,int index,bool gpu);
// Load an entire immutable catalogue only if its aligned payloads fit. Budget
// refusal performs no reads/evictions and leaves keep/GPU ownership unchanged.
// An I/O/allocation failure may leave a bounded, usable partial cache.
bool residency_prewarm(residency_cache_t *cache);
bool residency_trim(residency_cache_t *cache);
void residency_clear_gpu(residency_cache_t *cache);
// Refuses to release GPU bytes when no completion callback is available.
bool residency_destroy(residency_cache_t *cache);
