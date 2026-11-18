// Immutable DragonFS slices, read through PI DMA into bounded aligned caches.
#pragma once
#include "residency.h"
typedef struct { uint32_t address,size; residency_cache_t cache; void *owner; } stream_t;
bool stream_open(stream_t *stream,const char *path);
bool stream_read(void *stream,uint32_t offset,void *data,uint32_t size);
void *stream_header(stream_t *stream,uint32_t size);
bool stream_cache(stream_t *stream,int count,size_t limit,bool strict_keep);
const uint8_t *stream_get(stream_t *stream,int index,bool gpu);
