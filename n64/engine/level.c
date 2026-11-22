#include "level.h"
#include "camera.h"
#include "objects.h"
#include <string.h>
#include <stdlib.h>

static const uint8_t *room_payload(void *ctx,int room) {
    level_t *level=ctx;return stream_get(&level->room_stream,room,false);
}
static void evicted_room(void *ctx,int room) {
    stream_t *s=ctx;level_t *level=s->owner;
    // The stream has drained GPU users before releasing this payload.
    if (level->blocks && level->blocks[room]) {
        rspq_block_free(level->blocks[room]);level->blocks[room]=NULL;
    }
    world_drop_room_grid(&level->world,room);
}
bool level_load(level_t *level,const char *path) {
    memset(level,0,sizeof *level);
    stream_t *s=&level->room_stream;
    if (!stream_open(s,path)) return false;
    uint8_t *data=stream_header(s,16);if (!data) return false;
    const int rooms=data[8]<<8|data[9],textures=data[10]<<8|data[11];free(data);
    const int header=12+12*textures+108*rooms;
    data=stream_header(s,header);
    if (!world_init(&level->world,data,header) || !stream_cache(s,rooms,192*1024,true)) return false;
    s->owner=level;s->cache.evicted=evicted_room;
    world_t *w=&level->world;
    w->room_ctx=level;w->room_payload=room_payload;w->resident_room=level_resident;
    for (int r=0;r<rooms;++r) {
        const uint32_t start=w->rooms[r].offset,end=r+1<rooms ? w->rooms[r+1].offset : s->size;
        if (end<start || end>s->size) return false;
        s->cache.entries[r].offset=start;s->cache.entries[r].size=end-start;
    }
    level->sprites=calloc(textures,sizeof(sprite_t *));
    level->sprite_sizes=calloc(textures,sizeof(uint32_t));
    level->sprite_used=calloc(textures,sizeof(uint32_t));
    level->sprite_keep=calloc(textures,sizeof(bool));
    level->blocks=calloc(rooms,sizeof(rspq_block_t *));
    level->matrices=malloc_uncached(rooms*sizeof(T3DMat4FP));
    level_set_mirror(level);return true;
}

void level_set_mirror(level_t *level) {
    const float m = camera_mirror ? -1.0f : 1.0f;
    for (int i = 0; i < level->world.room_count; ++i) {
        const level_room_t *r = &level->world.rooms[i];
        const float units = RENDER_UNITS_PER_WORLD_UNIT;
        const float s = units / r->scale;
        // Zero rotation must be exact: the approximate trig SRT helper shrinks it.
        const T3DMat4 matrix={{{m*s,0,0,0},{0,s,0,0},{0,0,s,0},
            {units*m*r->translation[0],units*r->translation[1],units*r->translation[2],1}}};
        t3d_mat4_to_fixed(&level->matrices[i],&matrix);
    }
}

// Segment 1 belongs to object node matrices; room blocks bind segment 2 per draw.
#define ROOM_MATRIX_SEGMENT 2
static int32_t matrix_word(const T3DMat4FP *m,int c,int r) {
    return (int32_t)((uint32_t)(uint16_t)m->m[c].i[r]<<16 | m->m[c].f[r]);
}
// Evaluate essential work and reject failures in both debug and NDEBUG builds.
static inline void room_require(bool condition,const char *message) {
    if (condition) return;
    assertf(false,"%s",message);
    fprintf(stderr,"%s\n",message);
    abort();
}
void level_begin_frame(level_t *level,const T3DViewport *viewport,const float eye[3]) {
    const int count=level->world.room_count;
    if (!level->draw_matrices) {
        level->draw_matrices=malloc_uncached(2*count*sizeof(T3DMat4FP));
        level->matrix_ready=calloc(count,sizeof(bool));
        room_require(level->draw_matrices && level->matrix_ready,"room matrix allocation failed");
    }
    if (level->matrix_started) {
        level->matrix_fence[level->matrix_slot]=rspq_syncpoint_new();
        level->matrix_pending[level->matrix_slot]=true;
        level->matrix_slot^=1;
    }
    if (level->matrix_pending[level->matrix_slot]) {
        rspq_syncpoint_wait(level->matrix_fence[level->matrix_slot]);
        level->matrix_pending[level->matrix_slot]=false;
    }
    level->matrix_started=true;memset(level->matrix_ready,0,count*sizeof(bool));
    T3DMat4FP v,p;int32_t view[4][4],projection[4][4];
    t3d_mat4_to_fixed(&v,&viewport->matCamera);t3d_mat4_to_fixed(&p,&viewport->matProj);
    for (int c=0;c<4;++c) for (int r=0;r<4;++r) {
        view[c][r]=matrix_word(&v,c,r);projection[c][r]=matrix_word(&p,c,r);
    }
    const double point[3]={eye[0]*RENDER_UNITS_PER_WORLD_UNIT*(camera_mirror ? -1 : 1),
        eye[1]*RENDER_UNITS_PER_WORLD_UNIT,eye[2]*RENDER_UNITS_PER_WORLD_UNIT};
    room_require(room_anchor_begin(&level->anchor,view,projection,point),"invalid room camera matrix");
}
static T3DMat4FP *room_draw_matrix(level_t *level,int room) {
    room_require(level->matrix_started,"room draw without frame begin");
    T3DMat4FP *out=&level->draw_matrices[level->matrix_slot*level->world.room_count+room];
    if (!level->matrix_ready[room]) {
        const T3DMat4FP *base=&level->matrices[room];int32_t scale[3],translation[3],corrected[3];
        for (int k=0;k<3;++k) {scale[k]=matrix_word(base,k,k);translation[k]=matrix_word(base,3,k);}
        room_require(room_anchor_translation(&level->anchor,scale,translation,corrected),"room matrix correction overflow");
        *out=*base;
        for (int k=0;k<3;++k) {
            out->m[3].i[k]=(int16_t)((uint32_t)corrected[k]>>16);
            out->m[3].f[k]=(uint16_t)corrected[k];
        }
        level->matrix_ready[room]=true;
    }
    return out;
}

static void record_room(level_t *level, int index) {
    const level_room_t *room = &level->world.rooms[index];
    const uint8_t *chunk=stream_get(&level->room_stream,index,true);
    level_prefetch_batches(level,chunk,room->batch_count);
    rspq_block_begin();
    t3d_matrix_push(t3d_segment_address(ROOM_MATRIX_SEGMENT,NULL));
    level_draw_batches(level,chunk,room->batch_count);
    t3d_matrix_pop(1);
    level->blocks[index] = rspq_block_end();
}

static const uint8_t *next_batch(const uint8_t *p) {
    const level_batch_t *b=(const level_batch_t *)p;
    const int size=8+32*((b->vertex_count+1)/2)+3*b->triangle_count;
    return p+((size+7)&~7);
}
static void free_sprite(level_t *level,int texture) {
    if (!level->sprites[texture]) return;
    // All queued users, including static display lists, must have completed.
    rspq_wait();
    sprite_free(level->sprites[texture]);
    level->sprites[texture]=NULL;level->sprite_bytes-=level->sprite_sizes[texture];
}
static sprite_t *get_sprite(level_t *level,int texture) {
    level->sprite_used[texture]=++level->sprite_clock;
    if (level->sprites[texture]) return level->sprites[texture];
    char name[40];snprintf(name,sizeof name,"rom:/tex/%.8s.sprite",level->world.textures[texture].name);
    int size;void *buf=asset_load(name,&size);
    assertf(buf && size>0,"stream: missing texture %s",name);
    while (level->sprite_bytes+(size_t)size>256*1024) {
        int oldest=-1;
        for (int t=0;t<level->world.texture_count;++t)
            if (level->sprites[t] && !level->sprite_keep[t] &&
                (oldest<0 || level->sprite_used[t]<level->sprite_used[oldest])) oldest=t;
        assertf(oldest>=0,"stream: resident textures exceed 256 KiB");
        free_sprite(level,oldest);
    }
    sprite_t *sprite=sprite_load_buf(buf,size);
    assertf(sprite==buf,"stream: expected in-place CI4 sprite %s",name);
    sprite->flags|=SPRITE_FLAGS_OWNEDBUFFER;
    level->sprites[texture]=sprite;level->sprite_sizes[texture]=size;level->sprite_bytes+=size;
    if (level->sprite_bytes>level->sprite_peak) level->sprite_peak=level->sprite_bytes;
    return sprite;
}
void level_mark_textures(level_t *level,const uint8_t *p,int count) {
    for (int b=0;b<count;++b,p=next_batch(p)) {
        const level_batch_t *batch=(const level_batch_t *)p;
        if (batch->texture!=LEVEL_NO_TEXTURE) level->sprite_keep[batch->texture]=true;
    }
}
void level_prefetch_batches(level_t *level,const uint8_t *p,int count) {
    for (int b=0;b<count;++b,p=next_batch(p)) {
        const level_batch_t *batch=(const level_batch_t *)p;
        if (batch->texture!=LEVEL_NO_TEXTURE) (void)get_sprite(level,batch->texture);
    }
}
void level_draw_batches(level_t *level, const uint8_t *p, int count) {
    int texture = -2;
    for (int b = 0; b < count; ++b) {
        const level_batch_t *batch = (const level_batch_t *)p;
        const T3DVertPacked *verts = (const T3DVertPacked *)(p + 8);
        const uint8_t *tris = p + 8 + 32 * ((batch->vertex_count + 1) / 2);
        if (batch->texture != texture) {
            texture = batch->texture;
            if (texture == LEVEL_NO_TEXTURE) {
                rdpq_mode_combiner(RDPQ_COMBINER_SHADE);
                t3d_state_set_drawflags(T3D_FLAG_SHADED | T3D_FLAG_DEPTH | T3D_FLAG_CULL_BACK);
            } else {
                rdpq_mode_combiner(RDPQ_COMBINER_TEX_SHADE);
                rdpq_mode_alphacompare(128);   // cutout texels (palette index 255)
                t3d_state_set_drawflags(T3D_FLAG_TEXTURED | T3D_FLAG_SHADED | T3D_FLAG_DEPTH | T3D_FLAG_CULL_BACK);
                rdpq_sprite_upload(TILE0, get_sprite(level,texture), &(rdpq_texparms_t){
                    .s.repeats = REPEAT_INFINITE, .t.repeats = REPEAT_INFINITE});
            }
        }
        t3d_vert_load(verts, 0, batch->vertex_count);
        for (int t = 0; t < batch->triangle_count; ++t)
            t3d_tri_draw(tris[3 * t], tris[3 * t + 1], tris[3 * t + 2]);
        t3d_tri_sync();
        int size = 8 + 32 * ((batch->vertex_count + 1) / 2) + 3 * batch->triangle_count;
        p += (size + 7) & ~7;
    }
}

void level_prepare(level_t *level) {
    if (level->textures_prewarmed) return;
    size_t bytes=0;
    for (int t=0;t<level->world.texture_count;++t) {
        char name[40];snprintf(name,sizeof name,"rom:/tex/%.8s.sprite",level->world.textures[t].name);
        int size=0;FILE *file=asset_fopen(name,&size);
        room_require(file && size>0,"texture prewarm asset unavailable");
        fclose(file);
        if ((size_t)size>256*1024-bytes) return;
        bytes+=(size_t)size;
    }
    // A complete catalogue that fits can stay loaded for this level's lifetime.
    // Larger catalogues retain the existing demand-loading and eviction path.
    for (int t=0;t<level->world.texture_count;++t) (void)get_sprite(level,t);
    level->textures_prewarmed=true;
    debugf("MR64 texture_prewarm count=%d bytes=%lu limit=262144\n",
           level->world.texture_count,(unsigned long)bytes);
}

bool level_room_in_view(const level_t *level,int room,const T3DViewport *viewport) {
    const level_room_t *r=&level->world.rooms[room];
    // Bounds include every source vertex; retain a full packed vertex unit
    // plus a guard larger than near-plane/fixed-transform rounding.
    const float pad=.25f+1.0f/r->scale;
    T3DVec3 lo,hi;
    for (int k=0;k<3;++k) {
        lo.v[k]=(r->min[k]-pad)*RENDER_UNITS_PER_WORLD_UNIT;
        hi.v[k]=(r->max[k]+pad)*RENDER_UNITS_PER_WORLD_UNIT;
    }
    if (camera_mirror) { const float x=lo.v[0];lo.v[0]=-hi.v[0];hi.v[0]=-x; }
    return t3d_frustum_vs_aabb(&viewport->viewFrustum,&lo,&hi);
}

void level_draw_room(level_t *level, int room) {
    const uint8_t *chunk=stream_get(&level->room_stream,room,true);
    T3DMat4FP *matrix=room_draw_matrix(level,room);
    if (!level->room_stream.cache.entries[room].keep && !level->textures_prewarmed) {
        t3d_matrix_push(matrix);
        level_draw_batches(level,chunk,level->world.rooms[room].batch_count);
        t3d_matrix_pop(1);return;
    }
    if (!level->blocks[room]) record_room(level,room);
    t3d_segment_set(ROOM_MATRIX_SEGMENT,matrix);
    rspq_block_run(level->blocks[room]);
}

void level_resident(void *ctx,int room) {
    level_t *level=ctx;world_t *w=&level->world;
    if (room<0 || room>=w->room_count) return;
    assertf(w->room_count<=64,"room residency mask overflow");
    uint64_t wanted=UINT64_C(1)<<room;
    for (int i=0;i<6;++i) if (w->rooms[room].links[i]>=0) wanted|=UINT64_C(1)<<w->rooms[room].links[i];
    const bool changed=level->objects && objects_resident(level->objects,wanted);
    if (wanted==level->resident && !changed) return;
    rspq_wait();
    for (int r=0;r<w->room_count;++r) {
        if (level->blocks[r]) { rspq_block_free(level->blocks[r]);level->blocks[r]=NULL; }
        level->room_stream.cache.entries[r].keep=(wanted&(UINT64_C(1)<<r))!=0;
    }
    if (level->objects) objects_invalidate(level->objects);
    level->resident=wanted;++level->resident_changes;
    debugf("MR64 residency set room=%.8s mask=%08lx%08lx change=%lu\n",w->rooms[room].name,
           (unsigned long)(wanted>>32),(unsigned long)(wanted&0xffffffff),
           (unsigned long)level->resident_changes);
    level_end_frame(level);
    memset(level->sprite_keep,0,w->texture_count*sizeof(bool));
    for (int r=0;r<w->room_count;++r) if (level->room_stream.cache.entries[r].keep) {
        const uint8_t *chunk=stream_get(&level->room_stream,r,false);
        level_mark_textures(level,chunk,w->rooms[r].batch_count);
        world_build_room_grid(w,r);
    }
    if (level->objects) objects_mark_textures(level->objects,level);
    if (!level->textures_prewarmed)
        for (int t=0;t<w->texture_count;++t) if (!level->sprite_keep[t]) free_sprite(level,t);
}
static void audit_cache(const residency_cache_t *cache,bool resident_only) {
    assertf(cache->bytes<=cache->limit,"stream: payload budget overflow");
    for (int i=0;resident_only && i<cache->count;++i)
        assertf(!cache->entries[i].data || cache->entries[i].keep,"stream: transient survives frame");
}
void level_end_frame(level_t *level) {
    residency_cache_t *rooms=&level->room_stream.cache;
    // Immutable room/model payloads stay warm within their existing LRU budgets.
    // Keep flags still protect the logical resident set; eviction drains GPU
    // users before releasing payloads. Animation curves retain their prune policy.
    if (level->objects) {
        assertf(residency_trim(&level->objects->animation_stream.cache),"stream: clip trim failed");
    }
    // Keep warm textures inside the existing 256 KiB LRU budget. Eviction
    // still drains queued users; residency boundaries release unneeded data.
    audit_cache(rooms,false);
    size_t bytes=rooms->bytes+level->sprite_bytes;
    if (level->objects) {
        audit_cache(&level->objects->model_stream.cache,false);
        audit_cache(&level->objects->animation_stream.cache,true);
        bytes+=level->objects->model_stream.cache.bytes+level->objects->animation_stream.cache.bytes;
    }
    if (bytes>level->payload_peak) level->payload_peak=bytes;
    ++level->resident_frames;
    if (level->objects) objects_end_frame(level->objects);
}

static void report_cache(const char *name,const residency_cache_t *c) {
    debugf("MR64 residency cache=%s bytes=%lu peak=%lu limit=%lu loads=%lu evictions=%lu read_bytes=%lu\n",
           name,(unsigned long)c->bytes,(unsigned long)c->peak,(unsigned long)c->limit,
           (unsigned long)c->loads,(unsigned long)c->evictions,(unsigned long)c->read_bytes);
}
void level_report(const level_t *level) {
    report_cache("rooms",&level->room_stream.cache);
    if (level->objects) {
        report_cache("models",&level->objects->model_stream.cache);
        uint64_t potential=0;uint32_t candidates=0,rebuilds=0;
        for (int i=0;i<level->objects->bodies->count;++i) {
            const body_t *b=&level->objects->bodies->list[i];
            potential+=(uint64_t)b->query_requests*b->tri_count;candidates+=b->query_candidates;rebuilds+=b->query_rebuilds;
        }
        debugf("MR64 residency collision_triangles=%llu candidates=%lu lists=%lu\n",(unsigned long long)potential,(unsigned long)candidates,(unsigned long)rebuilds);
        uint32_t requests,builds;bodies_query_stats(level->objects->bodies,&requests,&builds);
        debugf("MR64 residency collision_queries=%lu collision_frames=%lu\n",(unsigned long)requests,(unsigned long)builds);
        report_cache("curves",&level->objects->animation_stream.cache);
    }
    debugf("MR64 residency textures=%lu texture_peak=%lu texture_limit=262144 retained_peak=%lu boundaries=%lu changes=%lu\n",
           (unsigned long)level->sprite_bytes,(unsigned long)level->sprite_peak,(unsigned long)level->payload_peak,
           (unsigned long)level->resident_frames,(unsigned long)level->resident_changes);
}
