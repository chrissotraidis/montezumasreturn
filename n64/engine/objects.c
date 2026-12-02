#include "stage_paths.h"
#include "objects.h"
#include "camera.h"
#include <math.h>
#include <string.h>
#include <malloc.h>

_Static_assert(sizeof(object_node_t) == 64, "object node layout");

// Segment 1 is reserved for the current instance's fenced node matrix set.
enum { NODE_MATRIX_SEGMENT = 1 };

typedef struct {
    xform_t root;
    animation_pose_key_t animation;
    float depth;
    bool animated,dying;
    uint8_t ready;
} matrix_pose_t;

// Tiny3D stores columns. Scale the entire affine output into render units.
static void pose_to_fixed(T3DMat4FP *out, const xform_t *pose) {
    const float scale = RENDER_UNITS_PER_WORLD_UNIT;
    const T3DMat4 matrix = {.m = {
        {pose->r[0] * scale, pose->r[3] * scale, pose->r[6] * scale, 0},
        {pose->r[1] * scale, pose->r[4] * scale, pose->r[7] * scale, 0},
        {pose->r[2] * scale, pose->r[5] * scale, pose->r[8] * scale, 0},
        {pose->t[0] * scale, pose->t[1] * scale, pose->t[2] * scale, 1}
    }};
    t3d_mat4_to_fixed_3x4(out, &matrix);
}

#ifdef MR64_PLAYER_OPENING
void objects_pose_to_fixed(T3DMat4FP *out, const xform_t *pose) {
    pose_to_fixed(out, pose);
}
#endif

static const object_model_t *model_of(const objects_t *o, int index) {
    return &o->bodies->models[o->bodies->list[index].inst->model];
}

static bool placed_sprite(const objects_t *o,int index) {
    return o->sprite_instances && (o->sprite_instances[index/8] & (1u<<(index%8)));
}

static const sprite_axes_t *sprite_axes_for_view(objects_t *o) {
    if (!o->sprite_axes.valid) sprite_set_axes(&o->sprite_axes,o->forward);
    return &o->sprite_axes;
}

static void static_draw_matrices(objects_t *o,int index,const xform_t *root,T3DMat4FP *out) {
    const object_model_t *model=model_of(o,index);
    const object_node_t *nodes=bodies_nodes(o->bodies,o->bodies->list[index].inst->model);
    xform_t world[model->node_count];
    poses_static_nodes(o->bodies,index,root,world);
    for (int n=0;n<model->node_count;++n) {
        for (int k=0;k<9;++k) world[n].r[k]/=nodes[n].scale;
        pose_to_fixed(&out[n],&world[n]);
    }
}

// Node matrices for an instance at its body's current pose.
static void pose_nodes(objects_t *o, int index, T3DMat4FP *out) {
    const object_model_t *model = model_of(o, index);
    if (placed_sprite(o,index)) {
        // The physical path sets the center. Camera direction sets the visible axes.
        const body_t *b=&o->bodies->list[index];
        xform_t root;
        if (sprite_frame_with_axes(b->now.t,b->scale,sprite_axes_for_view(o),&root)) {
            static_draw_matrices(o,index,&root,out);
            return;
        }
    }
    matrix_pose_t *cached=o->matrix_cache ? &((matrix_pose_t *)o->matrix_cache)[index] : NULL;
    matrix_pose_t current={0};
    uint8_t slot=0;
    if (cached) {
        const body_t *b=&o->bodies->list[index];
        current.root=b->now;
        current.animated=animations_pose_key(&o->animations,index,&current.animation);
        const int actor=o->actor_of ? o->actor_of[index] : -1;
        const actor_t *a=actor>=0 ? &o->actors->list[actor] : NULL;
        current.dying=a && (!a->alive || a->death_remaining>0);
        current.depth=current.dying ? poses_depth_value(a) : 0;
        slot=out==o->matrices[index] ? 1 : 2;
        const bool same=cached->ready && cached->animated==current.animated &&
            cached->dying==current.dying && !memcmp(&cached->root,&current.root,sizeof current.root) &&
            !memcmp(&cached->animation,&current.animation,sizeof current.animation) &&
            !memcmp(&cached->depth,&current.depth,sizeof current.depth);
        if (!same) *cached=current;
        // Each double-buffered set becomes ready separately. begin_frame has
        // waited for its GPU fence before any changed pose writes that set.
        if (same && (cached->ready&slot) &&
            !(o->depth_actor>=0 && o->actor_of && o->actor_of[index]==o->depth_actor)) return;
    }
    xform_t world[model->node_count];
    // Before actors/animations bind, the same static hierarchy is sufficient.
    const poses_t fallback={.bodies=o->bodies};
    const poses_t *poses=o->poses.bodies ? &o->poses : &fallback;
    poses_draw_nodes(poses,index,world);
    if (o->depth_actor>=0 && o->actor_of && o->actor_of[index]==o->depth_actor)
        poses_trace_draw(poses,index,o->depth_tick,world,debugf);
    for (int n=0;n<model->node_count;++n) pose_to_fixed(&out[n], &world[n]);
    if (cached) cached->ready|=slot;
}

static uint32_t word(const uint8_t *p) {
    return (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
}
static const level_tri_t *model_triangles(void *ctx,int model) {
    objects_t *o=ctx;const object_model_t *m=&o->bodies->models[model];
    return (const level_tri_t *)(stream_get(&o->model_stream,model,false)+(m->tris-m->nodes));
}
// Caller has drained queued users, either at a residency boundary or through
// the model stream's GPU eviction fence. Free instance wrappers first.
static void drop_geometry(objects_t *o,int model) {
    if (!o->geometry_blocks || !o->geometry_blocks[model]) return;
    rspq_block_free(o->geometry_blocks[model]);o->geometry_blocks[model]=NULL;
}
static void model_evicted(void *ctx,int model) {
    stream_t *s=ctx;objects_t *o=s->owner;
    if (o->blocks) for (int i=0;i<o->bodies->count;++i)
        if (o->bodies->list[i].inst->model==model && o->blocks[i]) {
            rspq_block_free(o->blocks[i]);o->blocks[i]=NULL;
        }
    drop_geometry(o,model);
    bodies_drop_model_boxes(o->bodies,model);
}
bool objects_load(objects_t *o, world_t *world, const char *path) {
    memset(o,0,sizeof *o);
    o->particles=NULL; o->particle_matrices=NULL; o->particle_nodes=0;
    o->actors = NULL;
    o->actor_of = NULL;
    o->frame = 0; o->depth_actor=-1; o->depth_tick=0;
    memset(&o->poses,0,sizeof o->poses);
    memset(&o->animations, 0, sizeof o->animations);
    stream_t *s=&o->model_stream;
    if (!stream_open(s,path)) return false;
    uint8_t *data=stream_header(s,16);if (!data) return false;
    const int models=data[8]<<8|data[9],instances=data[10]<<8|data[11];
    const uint32_t masks_offset=word(data+12);free(data);
    const int header=16+24*models+288*instances;
    data=stream_header(s,header);
    if (!data || !stream_cache(s,models,320*1024,true)) return false;
    const object_model_t *table=(const object_model_t *)(data+16);
    const object_node_t **nodes=calloc(models,sizeof *nodes);
    o->resident_body_models=calloc(models,sizeof *o->resident_body_models);
    o->drawable_models=calloc(models,sizeof *o->drawable_models);
    uint8_t *masks=memalign(16,(8*instances+15)&~15);
    if (!nodes || !o->resident_body_models || !o->drawable_models || !masks || !stream_read(s,masks_offset,masks,8*instances)) return false;
    const uint32_t sprite_offset=masks_offset+8u*instances;
    if (sprite_offset<s->size) {
        const uint32_t bytes=8u*((instances+63)/64);
        if (s->size-sprite_offset!=bytes) return false;
        o->sprite_instances=memalign(16,(bytes+15)&~15u);
        if (!o->sprite_instances || !stream_read(s,sprite_offset,o->sprite_instances,bytes)) return false;
    }
    for (int m=0;m<models;++m) {
        const uint32_t start=table[m].nodes,end=m+1<models ? table[m+1].nodes : masks_offset;
        if (end<start || end>s->size) return false;
        s->cache.entries[m].offset=start;s->cache.entries[m].size=end-start;
        const size_t bytes=64u*table[m].node_count;
        nodes[m]=memalign(16,(bytes+15)&~(size_t)15);
        if (!nodes[m] || !stream_read(s,start,(void *)nodes[m],bytes)) return false;
        for(unsigned n=0;n<table[m].node_count;++n)
            o->drawable_models[m]|=nodes[m][n].batch_count!=0;
    }
    o->bodies = calloc(1, sizeof(bodies_t));
    s->owner=o;s->cache.evicted=model_evicted;
    if (!bodies_init_stream(o->bodies,data,header,world->room_count,masks,nodes,o,model_triangles)) return false;
    free(masks);
    if (!residency_trim(&s->cache)) return false;
    o->data = data;
    if (world->resident_room) ((level_t *)world->room_ctx)->objects=o;
    world->bodies = o->bodies;
    const int count = o->bodies->count;
    o->draw_next=malloc((size_t)count*sizeof *o->draw_next);
    o->matrices = calloc(count, sizeof(T3DMat4FP *));
    o->blocks = calloc(count, sizeof(rspq_block_t *));
    o->geometry_blocks=calloc(models,sizeof *o->geometry_blocks);
    if (!o->matrices || !o->blocks || !o->geometry_blocks) return false;
    unsigned empty=0;
    size_t skipped_bytes=0;
    for (int i = 0; i < count; ++i) {
        const int nodes = model_of(o, i)->node_count;
        const size_t bytes = 2 * nodes * sizeof(T3DMat4FP);
        if (!o->drawable_models[o->bodies->list[i].inst->model]) {
            ++empty;
            skipped_bytes+=bytes;
            continue;
        }
        o->matrices[i] = malloc_uncached(bytes);
        if (!o->matrices[i]) return false;
        pose_nodes(o, i, o->matrices[i]);
    }
    o->matrix_cache=calloc(count,sizeof(matrix_pose_t));
    debugf("MR64 objects empty_draw_instances=%u total=%d skipped_matrix_bytes=%lu\n",
           empty,count,(unsigned long)skipped_bytes);
    return true;
}

void objects_bind_actors(objects_t *o, actors_t *actors, const events_t *events) {
    o->actors = actors;
    o->draw_rooms_ready=false;
    free(o->draw_actor_rooms);
    o->draw_actor_rooms=calloc((size_t)actors->count,sizeof *o->draw_actor_rooms);
    o->resident_ready=false;
    o->resident_actor_rooms=malloc((size_t)(actors->count+1)*sizeof(int16_t));
    for (int i=0;i<actors->count;++i) o->resident_actor_rooms[i]=-1;
    poses_bind(&o->poses,o->bodies,actors,events,&o->animations);
    o->actor_of=o->poses.actor_of;
}

static const uint8_t *animation_payload(void *ctx,int clip) { return stream_get(ctx,clip,false); }
bool objects_load_animations(objects_t *o, const char *path) {
    int size;
    stream_t *s=&o->animation_stream;
    if (!stream_open(s,path)) return false;
    uint8_t *data=stream_header(s,16);if (!data) return false;
    const int clips=data[8]<<8|data[9],bindings=data[10]<<8|data[11];
    free(data);
    const int header=16+20*clips+16*bindings;
    data=stream_header(s,header);
    if (!data || !stream_cache(s,clips,256*1024,false)) return false;
    for (int c=0;c<clips;++c) {
        const uint32_t start=word(data+16+20*c+16);
        const uint32_t end=c+1<clips ? word(data+16+20*(c+1)+16) : s->size;
        if (end<start || end>s->size) return false;
        s->cache.entries[c].offset=start;s->cache.entries[c].size=end-start;
    }
    if (!animations_init_stream(&o->animations,data,header,s->size,o->bodies->count,s,animation_payload)) return false;
    if (!residency_trim(&s->cache)) return false;
    data = asset_load(STAGE_ROM("animprog.bin"), &size);
    if (!animations_program(&o->animations,data,size)) return false;
    // Some animated bodies have no actor. Their descendants must also update.
    o->bodies->moving_count=0;
    for (int i=0;i<o->bodies->count;++i) {
        body_t *b=&o->bodies->list[i];
        b->driven|=animations_bound(&o->animations,i) || (b->parent && b->parent->driven);
        b->moving|=b->driven;
        if (b->moving) o->bodies->moving[o->bodies->moving_count++]=i;
    }
    bodies_refresh(o->bodies);
    o->resident_ready=false;
    return true;
}

void objects_step_animations(objects_t *o, float dt, const int *seen, int seen_count) {
    poses_step(&o->poses,dt,seen,seen_count);
}

void objects_audit_depth(objects_t *o,int actor,uint32_t tick) { o->depth_actor=actor; o->depth_tick=tick; }

// A moving actor draws in its current room. Rebuild only when ownership
// changes. Enabled flags and view culling are still sampled for each draw.
static void prepare_draw_rooms(objects_t *o) {
    if (!o->draw_next || (o->actors && o->actors->count && !o->draw_actor_rooms)) return;
    bool rebuild=!o->draw_rooms_ready;
    if (o->actors) for (int i=0;i<o->actors->count;++i) {
        const int room=o->actors->list[i].room;
        rebuild |= o->draw_actor_rooms[i]!=room;
        o->draw_actor_rooms[i]=(int16_t)room;
    }
    if (!rebuild) return;
    for (int r=0;r<64;++r) o->draw_first[r]=-1;
    for (int i=o->bodies->count-1;i>=0;--i) {
        const body_t *b=&o->bodies->list[i];
        if (!o->drawable_models[b->inst->model]) continue;
        const int actor=o->actor_of ? o->actor_of[i] : -1;
        const int room=actor>=0 ? o->actors->list[actor].room : b->inst->room;
        if (room<0 || room>=64) continue;
        o->draw_next[i]=o->draw_first[room];
        o->draw_first[room]=i;
    }
    o->draw_rooms_ready=true;
}

void objects_begin_frame(objects_t *o) {
    prepare_draw_rooms(o);
    o->frame^=1;
    if (o->matrix_fence_valid[o->frame]) render_fence_wait(o->matrix_fence[o->frame]);
    o->matrix_fence_valid[o->frame]=false;o->frame_open=true;
}
void objects_end_frame(objects_t *o) {
    if (!o->frame_open) return;
    o->matrix_fence[o->frame]=render_fence_new();o->matrix_fence_valid[o->frame]=true;o->frame_open=false;
}

void objects_set_view(objects_t *o, const float eye[3], const float forward[3]) {
    memcpy(o->eye, eye, sizeof o->eye);
    if (memcmp(o->forward,forward,sizeof o->forward)) {
        memcpy(o->forward,forward,sizeof o->forward);
        o->sprite_axes.valid=false;
    }
}

#define DRAW_DISTANCE 80.0f

static bool visible(const objects_t *o, const float position[3], float radius) {
    float d[3];
    for (int i = 0; i < 3; ++i) d[i] = position[i] - o->eye[i];
    const float r = radius + 2.0f;
    const float along = d[0] * o->forward[0] + d[1] * o->forward[1] + d[2] * o->forward[2];
    if (along < -r) return false;
    return d[0] * d[0] + d[1] * d[1] + d[2] * d[2] < (DRAW_DISTANCE + r) * (DRAW_DISTANCE + r);
}

static void prefetch_nodes(objects_t *o,level_t *level,int index) {
    const int id=o->bodies->list[index].inst->model;
    const object_model_t *m=&o->bodies->models[id];
    const object_node_t *nodes=bodies_nodes(o->bodies,id);
    const uint8_t *chunk=stream_get(&o->model_stream,id,true);
    for (int n=0;n<m->node_count;++n) if (nodes[n].batch_count)
        level_prefetch_batches(level,chunk+(nodes[n].batches-m->nodes),nodes[n].batch_count);
}
static void prepare_geometry(objects_t *o,level_t *level,int index) {
    const int id=o->bodies->list[index].inst->model;
    // Warm textures cannot be evicted, so commands may also follow an evictable
    // model payload. model_evicted drops those commands before freeing its data.
    // Otherwise retain recording only for the protected resident set.
    if ((!o->model_stream.cache.entries[id].keep && !level->textures_prewarmed) ||
        o->geometry_blocks[id]) return;
    const object_model_t *model=&o->bodies->models[id];
    const object_node_t *nodes=bodies_nodes(o->bodies,id);
    const uint8_t *chunk=stream_get(&o->model_stream,id,true);
    prefetch_nodes(o,level,index);
    // Segment 1 is set for each instance immediately before running this
    // shared model block. Each node retains its exact push/draw/pop sequence.
    rspq_block_begin();
    for (int n=0;n<model->node_count;++n) if (nodes[n].batch_count) {
        const T3DMat4FP *matrix=t3d_segment_address(NODE_MATRIX_SEGMENT,(void *)(uintptr_t)(n*sizeof(T3DMat4FP)));
        t3d_matrix_push(matrix);
        level_draw_batches(level,chunk+(nodes[n].batches-model->nodes),nodes[n].batch_count);
        t3d_matrix_pop(1);
    }
    o->geometry_blocks[id]=rspq_block_end();
}
static void draw_nodes(objects_t *o, level_t *level, int index, const T3DMat4FP *matrices) {
    const object_model_t *model = model_of(o, index);
    const object_node_t *nodes=bodies_nodes(o->bodies,o->bodies->list[index].inst->model);
    const uint8_t *chunk=stream_get(&o->model_stream,o->bodies->list[index].inst->model,true);
    rspq_block_t *geometry=o->geometry_blocks[o->bodies->list[index].inst->model];
    if (geometry) {
        t3d_segment_set(NODE_MATRIX_SEGMENT,(void *)matrices);
        rspq_block_run(geometry);
        return;
    }
    for (int n = 0; n < model->node_count; ++n) {
        if (!nodes[n].batch_count) continue;
        t3d_matrix_push(&matrices[n]);
        level_draw_batches(level, chunk+(nodes[n].batches-model->nodes), nodes[n].batch_count);
        t3d_matrix_pop(1);
    }
}

void objects_prepare(objects_t *o,level_t *level) {
    (void)level;
    // These immutable payloads already stay warm across frames. If the entire
    // catalogue fits, move their first ROM reads before active gameplay; keep
    // logical room protection and the existing larger-catalogue LRU behavior.
    residency_cache_t *cache=&o->model_stream.cache;
    if (residency_prewarm(cache)) {
        // Prime both fenced matrix sets from the already bound initial pose.
        // Later pose-key changes still invalidate the cache normally. This
        // avoids a cold hierarchy/clip sample when a frozen actor first draws.
        unsigned poses=0;
        for (int i=0;i<o->bodies->count;++i) {
            if (o->drawable_models && !o->drawable_models[o->bodies->list[i].inst->model]) continue;
            pose_nodes(o,i,o->matrices[i]);
            pose_nodes(o,i,o->matrices[i]+model_of(o,i)->node_count);
            ++poses;
        }
        debugf("MR64 model_prewarm count=%d bytes=%lu limit=%lu\n",cache->count,
               (unsigned long)cache->bytes,(unsigned long)cache->limit);
        debugf("MR64 pose_prewarm instances=%u sets=2\n",poses);
    }
}

bool objects_bind_particles(objects_t *o,particles_t *p) {
    o->particles=p;
    for (int i=0;i<p->count;++i) {
        const int count=model_of(o,p->defs[i].prototype)->node_count;
        if (count>o->particle_nodes) o->particle_nodes=count;
    }
    o->particle_matrices=malloc_uncached(2*p->capacity*o->particle_nodes*sizeof(T3DMat4FP));
    return o->particle_matrices!=NULL;
}
static void draw_particles(objects_t *o,level_t *level,int room) {
    particles_t *p=o->particles; if (!p || !p->active) return;
    for (int i=0;i<p->extent;++i) {
        const particle_t *x=&p->list[i]; const actor_t *a=&x->body;
        if (x->remaining<=0 || a->room!=room) continue;
        const int index=p->defs[x->emitter].prototype;
        const body_t *b=&o->bodies->list[index];
        if (!visible(o,a->p,b->radius)) continue;
        prepare_geometry(o,level,index);
        xform_t frame;
        const bool sprite=p->defs[x->emitter].flags&PARTICLE_SPRITE;
        if (!sprite || !particles_sprite_frame_with_axes(x,sprite_axes_for_view(o),&frame)) {
            assertf(!sprite,"invalid particle sprite frame");
            const float c=cosf(a->yaw),s=sinf(a->yaw),cp=cosf(a->pitch),sp=sinf(a->pitch);
            frame=(xform_t){{c,s*sp,s*cp,0,cp,-sp,-s,c*sp,c*cp},{a->p[0],a->p[1],a->p[2]}};
            for (int row=0;row<3;++row) for (int col=0;col<3;++col) frame.r[3*row+col]*=x->scale[col];
        }
        const xform_t root=bodies_model_frame(b,&frame);
        T3DMat4FP *set=o->particle_matrices+(o->frame*p->capacity+i)*o->particle_nodes;
        static_draw_matrices(o,index,&root,set);
        draw_nodes(o,level,index,set);
    }
}
void objects_draw_room(objects_t *o, level_t *level, int room) {
    draw_particles(o,level,room);
    const bool indexed=o->draw_rooms_ready && room>=0 && room<64;
    for (int i=indexed ? o->draw_first[room] : 0; i>=0 && i<o->bodies->count;
         i=indexed ? o->draw_next[i] : i+1) {
        const body_t *b = &o->bodies->list[i];
        const int actor = o->actor_of ? o->actor_of[i] : -1;
        if (actor >= 0) {
            const actor_t *a = &o->actors->list[actor];
            if (!b->enabled || a->room != room) continue;
            if(o->drawable_models && !o->drawable_models[b->inst->model])continue;
            if (!visible(o,a->p,b->radius)) continue;
        } else if (b->inst->room != room || !b->enabled ||
                   (o->drawable_models && !o->drawable_models[b->inst->model]) || !visible(o,b->now.t,b->radius)) continue;
        // Prepare shared nodes before opening any still-instance wrapper:
        // recording may not nest, while running a recorded block may nest.
        prepare_geometry(o,level,i);
        if (b->moving || actor >= 0 || placed_sprite(o,i) || animations_bound(&o->animations, i)) {
            // Moving: pose into this frame's matrix set and draw directly.
            T3DMat4FP *set = o->matrices[i] + o->frame * model_of(o, i)->node_count;
            pose_nodes(o, i, set);
            draw_nodes(o, level, i, set);
            continue;
        }
        const int model=b->inst->model;
        if (!o->model_stream.cache.entries[model].keep) {
            draw_nodes(o,level,i,o->matrices[i]);continue;
        }
        if (!o->blocks[i]) {
            prefetch_nodes(o,level,i);
            rspq_block_begin();
            draw_nodes(o, level, i, o->matrices[i]);
            o->blocks[i] = rspq_block_end();
        }
        (void)stream_get(&o->model_stream,model,true);
        rspq_block_run(o->blocks[i]);
    }
}

void objects_invalidate(objects_t *o) {
    for (int i=0;i<o->bodies->count;++i) if (o->blocks[i]) {
        rspq_block_free(o->blocks[i]);o->blocks[i]=NULL;
    }
    for (int m=0;m<o->bodies->model_count;++m) drop_geometry(o,m);
}
static void update_body_residency(objects_t *o,uint64_t rooms) {
    residency_cache_t *clips=&o->animation_stream.cache;
    memset(o->resident_body_models,0,o->model_stream.cache.count*sizeof *o->resident_body_models);
    for (int c=0;c<clips->count;++c) clips->entries[c].keep=false;
    for (int i=0;i<o->bodies->count;++i) {
        const body_t *b=&o->bodies->list[i];
        int room=b->inst->room;
        if (o->actor_of && o->actor_of[i]>=0) room=o->actors->list[o->actor_of[i]].room;
        const uint64_t mask=b->also | (room>=0 && room<64 ? UINT64_C(1)<<room : 0);
        if (!(rooms&mask)) continue;
        o->resident_body_models[b->inst->model]=true;
        const animations_t *a=&o->animations;
        if (!animations_bound(a,i)) continue;
        const uint8_t *binding=a->data+16+20*a->clip_count+16*a->binding_of[i];
        for (int role=0;role<ANIM_LEGACY_ROLES;++role) {
            const int c=binding[2+2*role]<<8|binding[3+2*role];
            if (c<a->clip_count) clips->entries[c].keep=true;
        }
        if (a->program && a->program_of[i]>=0) {
            const uint8_t *pb=a->program+16+56*a->program_of[i];
            for (int role=0;role<ANIM_ROLES;++role) {
                const int first=pb[4+4*role]<<8|pb[5+4*role],count=pb[6+4*role]<<8|pb[7+4*role];
                for (int j=0;j<count;++j) {
                    const uint8_t *d=a->program+16+56*a->program_bindings+24*(first+j);
                    clips->entries[d[0]<<8|d[1]].keep=true;
                }
            }
        }
    }
}

bool objects_resident(objects_t *o,uint64_t rooms) {
    bool ownership_changed=false;
    if (o->actors) for (int i=0;i<o->actors->count;++i) {
        const int room=o->actors->list[i].room;
        ownership_changed|=o->resident_actor_rooms[i]!=room;
        o->resident_actor_rooms[i]=(int16_t)room;
    }
    const bool particles=o->particles && o->particles->active;
    const bool update_bodies=!o->resident_ready || rooms!=o->resident_rooms || ownership_changed;
    if (!update_bodies && !particles && !o->resident_particles) return false;
    if (update_bodies) update_body_residency(o,rooms);
    o->resident_rooms=rooms;o->resident_ready=true;o->resident_particles=particles;

    residency_cache_t *models=&o->model_stream.cache;
    bool wanted[models->count];
    memcpy(wanted,o->resident_body_models,sizeof wanted);
    if (particles) for (int i=0;i<o->particles->extent;++i) {
        const particle_t *p=&o->particles->list[i];
        if (p->remaining>0 && p->body.room>=0 && p->body.room<64 && (rooms&(UINT64_C(1)<<p->body.room))) {
            const int proto=o->particles->defs[p->emitter].prototype;
            wanted[o->bodies->list[proto].inst->model]=true;
        }
    }
    bool changed=false;
    for (int m=0;m<models->count;++m) {
        changed|=models->entries[m].keep!=wanted[m];
        models->entries[m].keep=wanted[m];
    }
    return changed;
}
void objects_mark_textures(objects_t *o,level_t *level) {
    for (int m=0;m<o->model_stream.cache.count;++m) if (o->model_stream.cache.entries[m].keep) {
        const uint8_t *chunk=stream_get(&o->model_stream,m,false);
        const object_model_t *model=&o->bodies->models[m];const object_node_t *nodes=bodies_nodes(o->bodies,m);
        for (int n=0;n<model->node_count;++n) if (nodes[n].batch_count)
            level_mark_textures(level,chunk+(nodes[n].batches-model->nodes),nodes[n].batch_count);
    }
}
