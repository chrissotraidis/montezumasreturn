#include "stage_paths.h"
#include "level.h"
#include "camera.h"
#include "objects.h"
#include "scene_lights.h"
#include "particles.h"
#include <string.h>
#include <stdlib.h>
#include <math.h>

bool level_light_half_rate;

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
#define ROOM_VERTEX_SEGMENT 3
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
        level->matrix_fence[level->matrix_slot]=render_fence_new();
        level->matrix_pending[level->matrix_slot]=true;
        level->matrix_slot^=1;
    }
    if (level->matrix_pending[level->matrix_slot]) {
        render_fence_wait(level->matrix_fence[level->matrix_slot]);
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
    if(level->world.room_lighting)level_lighting_begin(level);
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
    char name[40];snprintf(name,sizeof name,"%stex/%.8s.sprite",stage_rom_root(),level->world.textures[texture].name);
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
static void draw_batches(level_t *level,const uint8_t *p,int count,const T3DVertPacked *override) {
    int texture = -2;
    for (int b = 0; b < count; ++b) {
        const level_batch_t *batch = (const level_batch_t *)p;
        const T3DVertPacked *verts = override ? override : (const T3DVertPacked *)(p + 8);
        if (override) override+=(batch->vertex_count+1)/2;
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

void level_draw_batches(level_t *level,const uint8_t *p,int count) { draw_batches(level,p,count,NULL); }

// Later lights still contribute in authored order whenever a room is reshaded.
enum { ROOM_CACHED_LIGHTS=4 };
bool level_lighting_init(level_t *level,const uint8_t *data,size_t size,unsigned packed_pairs) {
    if (!level || !data || size<16 || memcmp(data,"MR64LM01",8) || data[10] || data[11] ||
        data[12] || data[13] || data[14] || data[15] || level->light_materials ||
        packed_pairs<1 || packed_pairs>8192) return false;
    const unsigned count=(unsigned)data[8]<<8|data[9];
    if (!count || count>4096 || size!=16+32u*count) return false;
    light_material_t *materials=malloc(count*sizeof *materials);
    if (!materials) return false;
    for (unsigned i=0;i<count;++i) if (!lights_material_decode(data+16+32*i,&materials[i])) { free(materials);return false; }
    T3DVertPacked *vertices=malloc_uncached(2u*packed_pairs*sizeof *vertices);
    if (!vertices) { free(materials);return false; }
    room_light_cache_t *cache=NULL;uint32_t *colors=NULL;room_light_frame_t *frames=NULL;float *contributions=NULL;
    if(level->world.room_lighting){
        cache=calloc(level->world.room_count,sizeof *cache);
        colors=malloc(2u*packed_pairs*sizeof *colors);
        frames=malloc(2u*packed_pairs*sizeof *frames);
        contributions=malloc(2u*packed_pairs*ROOM_CACHED_LIGHTS*sizeof *contributions);
        if(!cache || !colors || !frames || !contributions){free(cache);free(colors);free(frames);free(contributions);free_uncached(vertices);free(materials);return false;}
    }
    level->light_materials=materials;level->light_material_count=count;
    level->light_vertices=vertices;level->light_capacity=packed_pairs;
    level->room_light_cache=cache;level->room_light_colors=colors;level->room_light_frames=frames;level->room_light_contributions=contributions;return true;
}
void level_lighting_begin(level_t *level) {
    room_require(level->light_materials!=NULL,"lighting frame without materials");
    if (level->light_started) {
        level->light_fence[level->light_slot]=render_fence_new();
        level->light_pending[level->light_slot]=true;level->light_slot^=1;
    }
    if (level->light_pending[level->light_slot]) {
        render_fence_wait(level->light_fence[level->light_slot]);level->light_pending[level->light_slot]=false;
    }
    level->light_started=true;level->light_used=0;
    if (++level->light_frame==0 && level->room_light_cache) {
        for (int i=0;i<level->world.room_count;++i)
            memset(level->room_light_cache[i].slot_frame,0,sizeof level->room_light_cache[i].slot_frame),
            level->room_light_cache[i].shaded_frame=0;
        level->light_frame=1;
    }
}
// Room surfaces often share positions while their normals and materials differ.
// Only the directional beam is invariant across those split vertices.
enum { ROOM_BEAM_POSITIONS=256 };
static void index_beam_positions(room_light_cache_t *cache,const uint8_t *chunk,unsigned batches) {
    if (cache->pairs<128) return;
    int16_t xyz[ROOM_BEAM_POSITIONS][3];
    unsigned used=0,offset=0;
    uint8_t *index=malloc(2*cache->pairs);
    if (!index) return;
    for (unsigned b=0;b<batches;++b,chunk=next_batch(chunk)) {
        const level_batch_t *batch=(const level_batch_t *)chunk;
        const T3DVertPacked *vertices=(const T3DVertPacked *)(chunk+8);
        for (unsigned i=0;i<batch->vertex_count;++i) {
            const int16_t *p=i&1 ? vertices[i/2].posB : vertices[i/2].posA;
            unsigned id=0;
            while (id<used && memcmp(xyz[id],p,sizeof xyz[id])) ++id;
            if (id==used) {
                if (used==ROOM_BEAM_POSITIONS) {free(index);return;}
                memcpy(xyz[used++],p,sizeof xyz[id]);
            }
            index[offset+i]=id;
        }
        offset+=2*((batch->vertex_count+1)/2);
    }
    if (used>cache->pairs) {free(index);return;}
    cache->beam_positions=index;cache->beam_count=used;
}
static bool draw_lit_batches(level_t *level,const uint8_t *p,int count,const xform_t *world,
                            const light_point_t *points,unsigned light_count,uint32_t *colors,bool reuse,
                            T3DVertPacked **prepared,room_light_frame_t *frames,bool reuse_frames,
                            float *contributions,unsigned changed,room_light_cache_t *room_cache,unsigned prepared_pairs) {
    if (!level->light_started || !world || count<0 || level->light_used>level->light_capacity ||
        light_count>LIGHT_MAX_RENDER || (light_count && !points) || (reuse_frames && !frames)) return false;
    const unsigned slot=level->light_slot,offset=level->light_used;
    const bool known_mesh=room_cache && room_cache->frames_ready;
    // A slot belongs to this exact vertex sequence only if the preceding use
    // of that fenced buffer placed the same immutable room at the same offset.
    const bool retained=known_mesh && level->light_frame>2 &&
        room_cache->slot_frame[slot]==level->light_frame-2 && room_cache->slot_offset[slot]==offset;
    if (known_mesh && room_cache->pairs>level->light_capacity-offset) return false;
    if (retained && reuse && (room_cache->current_colors&(1u<<slot))) {
        *prepared=level->light_vertices+slot*level->light_capacity+offset;
        level->light_used+=room_cache->pairs;
        if (level->light_used>level->light_peak) level->light_peak=level->light_used;
        room_cache->slot_frame[slot]=level->light_frame;
        return true;
    }
    // The local selected-source snapshot stays unchanged until this CPU draw
    // returns. Queued commands reference only the fenced output vertices.
    light_batch_t source_batch={0};
#ifdef MR64_PLAYER_OPENING
    const bool player_facets=level->palette_lighting;
#else
    const bool player_facets=false;
#endif
    if((contributions || player_facets) && !reuse && !lights_batch_prepare(&source_batch,points,light_count))return false;
    static double beams[ROOM_BEAM_POSITIONS];
    const uint8_t *beam_positions=NULL;
    if (reuse_frames && !reuse && room_cache && room_cache->beam_positions) {
        for (unsigned i=0;i<light_count;++i) if ((changed&(1u<<i)) && points[i].kind==LIGHT_DIRECTIONAL) {
            beam_positions=room_cache->beam_positions;
            source_batch.beam_slot=i;
            memset(beams,0,room_cache->beam_count*sizeof *beams);
            break;
        }
    }
    for (unsigned i=0;i<light_count;++i) {
        if (!isfinite(points[i].intensity) || points[i].intensity<0) return false;
        for (int k=0;k<3;++k) if (!isfinite(points[i].position[k])) return false;
    }
    for (int k=0;k<9;++k) if (!isfinite(world->r[k])) return false;
    for (int k=0;k<3;++k) if (!isfinite(world->t[k])) return false;
    // Cofactors transform normals by inverse transpose up to determinant.
    const float *r=world->r;
    const float cofactor[9]={r[4]*r[8]-r[5]*r[7],r[5]*r[6]-r[3]*r[8],r[3]*r[7]-r[4]*r[6],
        r[2]*r[7]-r[1]*r[8],r[0]*r[8]-r[2]*r[6],r[1]*r[6]-r[0]*r[7],
        r[1]*r[5]-r[2]*r[4],r[2]*r[3]-r[0]*r[5],r[0]*r[4]-r[1]*r[3]};
    const float determinant=r[0]*cofactor[0]+r[1]*cofactor[1]+r[2]*cofactor[2];
    if (!isfinite(determinant) || determinant==0) return false;
    unsigned needed=0;const uint8_t *chunk=p;
    if (prepared_pairs) {
        if (prepared_pairs>level->light_capacity-offset) return false;
        needed=prepared_pairs;
    } else if (known_mesh) needed=room_cache->pairs;
    else for (int b=0;b<count;++b,chunk=next_batch(chunk)) {
        const level_batch_t *batch=(const level_batch_t *)chunk;
        if (!batch->vertex_count || batch->vertex_count>70) return false;
        needed+=(batch->vertex_count+1)/2;
        if (needed>level->light_capacity-level->light_used) return false;
        const uint8_t *tris=chunk+8+32*((batch->vertex_count+1)/2);
        for (unsigned i=0;i<3u*batch->triangle_count;++i) if (tris[i]>=batch->vertex_count) return false;
    }
    T3DVertPacked *start=level->light_vertices+level->light_slot*level->light_capacity+level->light_used,*target=start;
    room_light_frame_t temporary;
    unsigned previous_material=0xffff;
    uint32_t previous_rgb=0;
    chunk=p;
    for (int b=0;b<count;++b,chunk=next_batch(chunk)) {
        const level_batch_t *batch=(const level_batch_t *)chunk;
        const T3DVertPacked *source=(const T3DVertPacked *)(chunk+8);
        if (!retained) memcpy(target,source,32*((batch->vertex_count+1)/2));
        for (unsigned i=0;i<batch->vertex_count;++i) {
            uint32_t *rgba=i&1 ? &target[i/2].rgbaB : &target[i/2].rgbaA;
            if(reuse){*rgba=colors[i];continue;}
            const unsigned index=i&1 ? source[i/2].normB : source[i/2].normA;
            if (index==0xffff){if(colors)colors[i]=*rgba;continue;}
            if (index>=level->light_material_count) return false;
            // Each player face has one authored normal. Reuse its illumination
            // on neighboring corners of the same rigid part and material.
            if (player_facets && index==previous_material) {
                *rgba=previous_rgb | (uint8_t)*rgba;
                continue;
            }
            const light_material_t *material=&level->light_materials[index];
            const int16_t *local=i&1 ? source[i/2].posB : source[i/2].posA;
            room_light_frame_t *frame=frames ? frames+i : &temporary;
            if(!reuse_frames){
                for (int k=0;k<3;++k) {
                    frame->position[k]=world->t[k];frame->normal[k]=0;
                    for (int j=0;j<3;++j) { frame->position[k]+=r[3*k+j]*local[j];frame->normal[k]+=cofactor[3*k+j]*material->normal[j]; }
                }
                const float length=sqrtf(frame->normal[0]*frame->normal[0]+frame->normal[1]*frame->normal[1]+frame->normal[2]*frame->normal[2]);
                if (!isfinite(length) || length<=0) return false;
                for (int k=0;k<3;++k) frame->normal[k]*=(determinant<0 ? -1 : 1)/length;
            }
            if (beam_positions) source_batch.beam=&beams[beam_positions[i]];
            const bool good=contributions && reuse_frames ?
                lights_shade_prewarmed_vertex(material,frame->position,frame->normal,&source_batch,(uint8_t)*rgba,
                                              contributions+i*ROOM_CACHED_LIGHTS,ROOM_CACHED_LIGHTS,changed,rgba) : contributions ?
                lights_shade_palette_batch_slots(material,frame->position,frame->normal,&source_batch,(uint8_t)*rgba,
                                                 contributions+i*ROOM_CACHED_LIGHTS,ROOM_CACHED_LIGHTS,changed,rgba) : player_facets ?
                lights_shade_prewarmed_vertex(material,frame->position,frame->normal,&source_batch,(uint8_t)*rgba,
                                              NULL,0,0,rgba) : level->world.room_lighting ?
                lights_shade_palette_rgba(material,frame->position,frame->normal,points,light_count,(uint8_t)*rgba,rgba) :
                lights_shade_rgba(material,frame->position,frame->normal,points,light_count,(uint8_t)*rgba,rgba);
            if(!good)return false;
            if (player_facets) {
                previous_material=index;
                previous_rgb=*rgba & 0xffffff00u;
            }
            if(colors)colors[i]=*rgba;
        }
        if(beam_positions)beam_positions+=2*((batch->vertex_count+1)/2);
        if(colors)colors+=2*((batch->vertex_count+1)/2);
        if(frames)frames+=2*((batch->vertex_count+1)/2);
        if(contributions)contributions+=2*((batch->vertex_count+1)/2)*ROOM_CACHED_LIGHTS;
        target+=(batch->vertex_count+1)/2;
    }
    if (room_cache) {
        if (!reuse) room_cache->current_colors=0;
        room_cache->current_colors|=1u<<slot;
        room_cache->slot_frame[slot]=level->light_frame;
        room_cache->slot_offset[slot]=offset;
    }
    // No command references the scratch vertices until the complete draw is valid.
    if(prepared)*prepared=start;else draw_batches(level,p,count,start);
    level->light_used+=needed;
    if (level->light_used>level->light_peak) level->light_peak=level->light_used;
    return true;
}
// Prepare immutable player geometry once for rooms without an active light.
bool level_bake_ambient(level_t *level,uint8_t *p,unsigned count,level_batch_bounds_t *bounds) {
    int16_t lo[3]={INT16_MAX,INT16_MAX,INT16_MAX},hi[3]={INT16_MIN,INT16_MIN,INT16_MIN};
    const float origin[3]={0};
    unsigned packed=0;
    for (unsigned b=0;b<count;++b) {
        const level_batch_t *batch=(const level_batch_t *)p;
        unsigned vertices=batch->vertex_count;
        if (!vertices || vertices>70) return false;
        unsigned pair_count=(vertices+1)/2;
        if (pair_count>level->light_capacity-packed) return false;
        packed+=pair_count;
        const uint8_t *indices=p+8+32*pair_count;
        for (unsigned i=0;i<3u*batch->triangle_count;++i)
            if (indices[i]>=vertices) return false;
        T3DVertPacked *pairs=(T3DVertPacked *)(p+8);
        for (unsigned i=0;i<vertices;++i) {
            T3DVertPacked *pair=&pairs[i/2];
            const int16_t *pos=i&1 ? pair->posB : pair->posA;
            for (int k=0;k<3;++k) {
                if (pos[k]<lo[k]) lo[k]=pos[k];
                if (pos[k]>hi[k]) hi[k]=pos[k];
            }
            unsigned index=i&1 ? pair->normB : pair->normA;
            uint32_t *color=i&1 ? &pair->rgbaB : &pair->rgbaA;
            if (index>=level->light_material_count) return false;
            const light_material_t *m=level->light_materials+index;
            if (!lights_shade_palette_rgba(m,origin,m->normal,NULL,0,(uint8_t)*color,color)) return false;
        }
        p=(uint8_t *)next_batch(p);
    }
    bounds->packed_pairs=packed;
    for (int k=0;k<3;++k) {
        bounds->center.v[k]=.5f*(hi[k]+lo[k]);
        bounds->extent.v[k]=.5f*(hi[k]-lo[k]);
    }
    return true;
}

bool level_draw_lit_batches(level_t *level,const uint8_t *p,int count,const xform_t *world,
                            const light_point_t *points,unsigned light_count) {
    return draw_lit_batches(level,p,count,world,points,light_count,NULL,false,NULL,NULL,false,NULL,0,NULL,0);
}

// These immutable player batches were validated while baking the ambient colors.
bool level_draw_player_batches(level_t *level,const uint8_t *p,int count,const xform_t *world,
                               const light_point_t *points,unsigned light_count,level_batch_bounds_t *bounds) {
    T3DVertPacked *vertices=NULL;
    if (points && !draw_lit_batches(level,p,count,world,points,light_count,NULL,false,&vertices,NULL,false,NULL,
                                    0,NULL,bounds->packed_pairs)) return false;
    // Player sprites and source geometry remain resident. Only the lit
    // vertices change between draws, and their storage is already fenced.
    rspq_block_t **block=points ? &bounds->lit : &bounds->ambient;
    if (!*block) {
        rspq_block_begin();
        draw_batches(level,p,count,points ? t3d_segment_address(ROOM_VERTEX_SEGMENT,NULL) : NULL);
        *block=rspq_block_end();
    }
    if (points) t3d_segment_set(ROOM_VERTEX_SEGMENT,vertices);
    rspq_block_run(*block);
    return true;
}

// Immutable room frames and no-light colors can be prepared before gameplay.
// Use the same shader and packed input as a draw, without submitting GPU work.
// Active sources are still selected and evaluated normally at each actual draw.
static void prepare_room_lighting(level_t *level) {
    if (!level->world.room_lighting) return;
    room_require(level->light_materials && !level->room_light_allocated,
                 "room lighting prewarm state invalid");
    level_lighting_begin(level);
    for (int room=0;room<level->world.room_count;++room) {
        const level_room_t *r=&level->world.rooms[room];
        if (!r->batch_count) continue;
        const uint8_t *chunk=stream_get(&level->room_stream,room,false),*batch=chunk;
        unsigned pairs=0;
        for (unsigned i=0;i<r->batch_count;++i,batch=next_batch(batch))
            pairs+=(((const level_batch_t *)batch)->vertex_count+1)/2;
        room_require(pairs && pairs<=level->light_capacity-level->room_light_allocated,
                     "room lighting prewarm budget exceeded");
        room_light_cache_t *cache=&level->room_light_cache[room];
        cache->offset=level->room_light_allocated;cache->pairs=pairs;
        level->room_light_allocated+=pairs;
        const float scale=1/r->scale;
        const xform_t world={{scale,0,0,0,scale,0,0,0,scale},
                             {r->translation[0],r->translation[1],r->translation[2]}};
        T3DVertPacked *prepared=NULL;
        room_require(draw_lit_batches(level,chunk,r->batch_count,&world,NULL,0,
                     level->room_light_colors+2*cache->offset,false,&prepared,
                     level->room_light_frames+2*cache->offset,false,NULL,0,NULL,0),
                     "invalid room lighting prewarm");
        index_beam_positions(cache,chunk,r->batch_count);
        cache->valid=true;cache->count=0;cache->frames_ready=true;
    }
    debugf("MR64 room_light_prewarm rooms=%d pairs=%u\n",
           level->world.room_count,level->room_light_allocated);
}

void level_prepare(level_t *level) {
    if (level->textures_prewarmed) return;
    size_t bytes=0;
    for (int t=0;t<level->world.texture_count;++t) {
        char name[40];snprintf(name,sizeof name,"%stex/%.8s.sprite",stage_rom_root(),level->world.textures[t].name);
        int size=0;FILE *file=asset_fopen(name,&size);
        room_require(file && size>0,"texture prewarm asset unavailable");
        fclose(file);
        if ((size_t)size>256*1024-bytes) return;
        bytes+=(size_t)size;
    }
    // A complete catalogue that fits can stay loaded for this level's lifetime.
    // Larger catalogues retain the existing demand-loading and eviction path.
    for (int t=0;t<level->world.texture_count;++t) (void)get_sprite(level,t);
    prepare_room_lighting(level);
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

static bool room_particle_light(void *ctx,unsigned id,light_candidate_t *candidate){
    particles_t *p=((world_t *)ctx)->particles;
    return p && p->light_order && id>=p->light_base && particles_light_candidate(p,id-p->light_base,candidate);
}
bool level_select_lights(level_t *level,int room,light_point_t lights[LIGHT_MAX_RENDER],unsigned *count) {
    return level->world.scene_lights && scene_lights_select(level->world.scene_lights,room,
                                                           room_particle_light,&level->world,lights,count);
}
void level_draw_room(level_t *level, int room) {
    const uint8_t *chunk=stream_get(&level->room_stream,room,true);
    T3DMat4FP *matrix=room_draw_matrix(level,room);
    if(level->world.room_lighting){
        room_require(level->world.scene_lights && level->light_materials,"missing dynamic room lighting assets");
        const level_room_t *r=&level->world.rooms[room];const float scale=1/r->scale;
        const xform_t world={{scale,0,0,0,scale,0,0,0,scale},{r->translation[0],r->translation[1],r->translation[2]}};
        light_point_t lights[LIGHT_MAX_RENDER];unsigned count=0;
        room_require(level_select_lights(level,room,lights,&count),"invalid room light selection");
        room_light_cache_t *cache=&level->room_light_cache[room];
        if(!cache->pairs){
            unsigned pairs=0;const uint8_t *batch=chunk;
            for(unsigned i=0;i<r->batch_count;++i,batch=next_batch(batch))pairs+=(((const level_batch_t *)batch)->vertex_count+1)/2;
            room_require(pairs && pairs<=level->light_capacity-level->room_light_allocated,"room light color budget exceeded");
            cache->offset=level->room_light_allocated;cache->pairs=pairs;level->room_light_allocated+=pairs;
        }
        // Room vertices/materials are immutable. A contribution remains exact
        // only while the complete source at that ordered slot is unchanged.
        unsigned changed=0;
        for(unsigned i=0;i<count;++i)
            if(!cache->valid || i>=cache->count || memcmp(cache->lights+i,lights+i,sizeof *lights))changed|=1u<<i;
        // Hold last frame's colours once when they were shaded on the
        // immediately preceding frame; the next frame shades the change.
        const bool hold=level_light_half_rate && changed && cache->valid && cache->count==count &&
            cache->shaded_frame && cache->shaded_frame==level->light_frame-1;
        const bool reuse=cache->valid && cache->count==count && (!changed || hold);
        if(hold){++cache->held;changed=0;}
        if(reuse){++level->room_light_hits;++cache->hits;}
        else{
            ++level->room_light_misses;++cache->misses;
            for(unsigned i=0;i<count;++i)
                if(changed&(1u<<i))++cache->source_changes[i];
        }
        T3DVertPacked *vertices=NULL;
        const uint32_t shade_start=(uint32_t)get_ticks_us();
        room_require(draw_lit_batches(level,chunk,r->batch_count,&world,lights,count,
                     level->room_light_colors+2*cache->offset,reuse,&vertices,
                     level->room_light_frames+2*cache->offset,cache->frames_ready,
                     level->room_light_contributions+2*cache->offset*ROOM_CACHED_LIGHTS,changed,cache,0),"invalid dynamic room draw");
        const uint32_t shade_elapsed=(uint32_t)get_ticks_us()-shade_start;
        if(reuse)cache->copy_us+=shade_elapsed;else cache->shade_us+=shade_elapsed;
        if (!reuse) {
            memcpy(cache->lights,lights,count*sizeof *lights);
            cache->count=count;
            cache->valid=true;
            cache->shaded_frame=level->light_frame;
        }
        cache->frames_ready=true;
        if(!level->blocks[room]){
            level_prefetch_batches(level,chunk,r->batch_count);
            rspq_block_begin();
            t3d_matrix_push(t3d_segment_address(ROOM_MATRIX_SEGMENT,NULL));
            draw_batches(level,chunk,r->batch_count,t3d_segment_address(ROOM_VERTEX_SEGMENT,NULL));
            t3d_matrix_pop(1);
            level->blocks[room]=rspq_block_end();
        }
        // Recorded topology/texture commands use this draw's fenced colors.
        // Bind both segments outside the block, after all CPU writes finish.
        t3d_segment_set(ROOM_MATRIX_SEGMENT,matrix);
        t3d_segment_set(ROOM_VERTEX_SEGMENT,vertices);
        rspq_block_run(level->blocks[room]);return;
    }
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
    if(level->room_light_contributions)debugf("MR64 room contribution cache bytes=%u slots=%u\n",
        (unsigned)(2u*level->light_capacity*ROOM_CACHED_LIGHTS*sizeof *level->room_light_contributions),ROOM_CACHED_LIGHTS);
    if(level->room_light_frames)debugf("MR64 room world frames bytes=%u capacity=%u\n",
        (unsigned)(2u*level->light_capacity*sizeof *level->room_light_frames),2u*level->light_capacity);
    if(level->room_light_cache)debugf("MR64 room lighting cache hits=%u misses=%u pairs=%u/%u scratch_peak=%u\n",
        level->room_light_hits,level->room_light_misses,level->room_light_allocated,level->light_capacity,level->light_peak);
    if(level->room_light_cache)for(int i=0;i<level->world.room_count;++i){
        const room_light_cache_t *cache=&level->room_light_cache[i];
        if(!cache->pairs)continue;
        debugf("MR64 room shading room=%.8s pairs=%u hits=%u misses=%u shade_us=%llu copy_us=%llu changes=",
            level->world.rooms[i].name,cache->pairs,cache->hits,cache->misses,
            (unsigned long long)cache->shade_us,(unsigned long long)cache->copy_us);
        for(unsigned j=0;j<LIGHT_MAX_RENDER;++j)debugf("%s%u",j ? ",":"",cache->source_changes[j]);
        debugf("\n");
    }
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
