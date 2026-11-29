#include "bodies.h"
#include "pose_text.h"
#include <math.h>
#include "math_compat.h"
#include <stdlib.h>
#include <string.h>

_Static_assert(sizeof(path_level_t) == 64, "path level layout");
_Static_assert(sizeof(object_model_t) == 24, "object model layout");
_Static_assert(sizeof(object_instance_t) == 288, "object instance layout");

MR64_POSE_TEXT static void mat_mul(float out[9], const float a[9], const float b[9]) {
    float r[9];
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j)
            r[3 * i + j] = a[3 * i] * b[j] + a[3 * i + 1] * b[3 + j] + a[3 * i + 2] * b[6 + j];
    memcpy(out, r, sizeof r);
}

xform_t bodies_model_frame(const body_t *b,const xform_t *object) {
    xform_t out;
    mat_mul(out.r,object->r,b->inst->body_basis);
    for (int i=0;i<3;++i)
        out.t[i]=object->r[3*i]*b->inst->body_offset[0]+object->r[3*i+1]*b->inst->body_offset[1]+
                 object->r[3*i+2]*b->inst->body_offset[2]+object->t[i];
    return out;
}

static void axis_angle(float out[9], const float axis[3], float angle) {
    float x = axis[0], y = axis[1], z = axis[2];
    const float len = sqrtf(x * x + y * y + z * z);
    if (len < 1e-6f) { const float id[9] = {1, 0, 0, 0, 1, 0, 0, 0, 1}; memcpy(out, id, sizeof id); return; }
    x /= len, y /= len, z /= len;
    const float c = cosf(angle), s = sinf(angle), k = 1 - c;
    const float r[9] = {c + x * x * k, x * y * k - z * s, x * z * k + y * s,
                        y * x * k + z * s, c + y * y * k, y * z * k - x * s,
                        z * x * k - y * s, z * y * k + x * s, c + z * z * k};
    memcpy(out, r, sizeof r);
}

// Placement: translate, rotate about Y, X then Z, scale (as objects.c draws).
static void placement(xform_t *x, const object_instance_t *in) {
    const float ax[3] = {1, 0, 0}, ay[3] = {0, 1, 0}, az[3] = {0, 0, 1};
    float ry[9], rx[9], rz[9];
    axis_angle(ry, ay, in->rotation[1]);
    axis_angle(rx, ax, in->rotation[0]);
    axis_angle(rz, az, in->rotation[2]);
    mat_mul(x->r, ry, rx);
    mat_mul(x->r, x->r, rz);
    for (int i = 0; i < 3; ++i)
        for (int j = 0; j < 3; ++j) x->r[3 * i + j] *= in->scale[j];
    memcpy(x->t, in->position, sizeof x->t);
}

// Capsule path: A half-turn, outbound straight, B half-turn, return straight.
// Rotation radius sets the clock period. Move radius sets the arc displacement.
static float conveyor_length(const path_level_t *l, float tangent[3]) {
    float length2=0;
    for (int i=0;i<3;++i) {
        tangent[i]=l->conveyor.b[i]-l->conveyor.a[i];
        length2+=tangent[i]*tangent[i];
    }
    const float length=sqrtf(length2);
    for (int i=0;i<3;++i) tangent[i]/=length;
    return length;
}

static void conveyor_pose(const path_level_t *l,float distance,float r[9],float t[3]) {
    const float pi=3.14159265358979323846f, radius=l->conveyor.move_radius;
    float tangent[3], normal[3];
    const float length=conveyor_length(l,tangent), arc=pi*l->conveyor.rotate_radius;
    const float *axis=l->conveyor.axis;
    for (int i=0;i<3;++i)
        normal[i]=axis[(i+1)%3]*tangent[(i+2)%3]-axis[(i+2)%3]*tangent[(i+1)%3];
    const float period=2*(arc+length);
    distance=fmodf(distance,period);
    if (distance<0) distance+=period;
    float angle,along,across;
    const float *center;
    if (distance<arc) {
        angle=distance/l->conveyor.rotate_radius; center=l->conveyor.a;
        across=radius*cosf(angle); along=-radius*sinf(angle);
    } else if (distance<arc+length) {
        angle=pi;center=l->conveyor.a;across=-radius;along=distance-arc;
    } else if (distance<2*arc+length) {
        const float phase=(distance-arc-length)/l->conveyor.rotate_radius;
        angle=pi+phase;center=l->conveyor.b;
        across=-radius*cosf(phase);along=radius*sinf(phase);
    } else {
        angle=2*pi;center=l->conveyor.b;across=radius;along=-(distance-2*arc-length);
    }
    for (int i=0;i<3;++i) t[i]=center[i]+normal[i]*across+tangent[i]*along;
    if (l->flags&PATH_ROTATE) axis_angle(r,axis,angle);
    if (l->flags&PATH_ORIENT_ALONG_LENGTH) {
        // Local X follows the straight section. Local Z is the turn axis.
        float basis[9];
        for (int i=0;i<3;++i) {
            basis[3*i]=tangent[i]; basis[3*i+1]=normal[i]; basis[3*i+2]=axis[i];
        }
        mat_mul(r,r,basis);
    }
}

static float initial_linear(const path_level_t *l) {
    return l->kind==PATH_CONVEYOR ? l->conveyor.start : l->position[0];
}

// Appends one path level to x (x = x * level). Path offsets are in world
// units: the original moves a 0.75-scale skull the full 5-unit bounce
// (FALL), so they skip the body's scale (unscale = 1 / scale).
MR64_POSE_TEXT static void apply_level(xform_t *x, const path_level_t *l, float theta, float linear, float unscale) {
    float r[9] = {1, 0, 0, 0, 1, 0, 0, 0, 1}, t[3] = {0, 0, 0};
    switch (l->kind) {
    case PATH_ROCKING: axis_angle(r, l->axis, l->center + l->amplitude * sinf(theta)); break;
    case PATH_OFFSET_ROTATION:
        memcpy(t, l->position, sizeof t);
        axis_angle(r, l->axis, theta);
        break;
    case PATH_UNIFORM: axis_angle(r, l->axis, theta); break;
    case PATH_SINE_ROTATION:
        axis_angle(r,l->paired.child_axis,linear);
        /* fall through */
    case PATH_SINE_SINE:
    case PATH_LINEAR_SIN:
        for (int i = 0; i < 3; ++i) t[i] = l->axis[i] * l->amplitude * sinf(theta);
        if (l->kind==PATH_SINE_SINE)
            for (int i=0;i<3;++i) t[i]+=l->paired.child_axis[i]*l->paired.child_amplitude*sinf(linear);
        break;
    case PATH_BOUNCE: {
        // A periodic parabolic arc: zero at each turn, amplitude at pi.
        const float pi=3.14159265358979323846f,turn=2*pi;
        float phase=fmodf(theta,turn);
        if (phase<0) phase+=turn;
        const float quadratic=-l->amplitude/(pi*pi);
        const float linear=2*l->amplitude/pi;
        const float distance=linear*phase+phase*phase*quadratic;
        const float length=sqrtf(l->axis[0]*l->axis[0]+l->axis[1]*l->axis[1]+l->axis[2]*l->axis[2]);
        if (length>1e-6f)
            for (int i=0;i<3;++i) t[i]=l->axis[i]/length*distance;
        break;
    }
    case PATH_LINEAR:
        for (int i = 0; i < 3; ++i) t[i] = l->axis[i] * linear;
        break;
    case PATH_OFFSET: memcpy(t, l->position, sizeof t); break;
    case PATH_CONVEYOR: conveyor_pose(l,linear,r,t); break;
    }
    for (int i = 0; i < 3; ++i)
        x->t[i] += (x->r[3 * i] * t[0] + x->r[3 * i + 1] * t[1] + x->r[3 * i + 2] * t[2]) * unscale;
    mat_mul(x->r, x->r, r);
}

MR64_POSE_TEXT static void pose(bodies_t *bs, body_t *b) {
    b->before_current=false;
    b->now = b->place;
    const float *s = b->inst->scale;
    const float own = fmaxf(fabsf(s[0]), fmaxf(fabsf(s[1]), fabsf(s[2])));
    const float unscale = own > 1e-6f ? 1.0f / own : 1.0f;
    for (uint32_t k = 0; k < b->inst->path_count; ++k)
        apply_level(&b->now, &b->inst->path[k], b->theta[k], b->linear[k], unscale);
    if (bs->root_pose) bs->root_pose(bs->pose_ctx, (int)(b-bs->list), &b->now);
    if (b->parent) {
        // Default children inherit the body's authored geometry frame too.
        // An explicit part callback already includes that rotation/offset.
        xform_t bone;
        const xform_t local = b->now;
        const int node = (int)(b->inst->flags >> 2 & 63)-1;
        if (!(node>=0 && bs->node_pose &&
              bs->node_pose(bs->pose_ctx,(int)(b->parent-bs->list),node,&bone)))
            bone=bodies_model_frame(b->parent,&b->parent->now);
        const xform_t *p=&bone;
        mat_mul(b->now.r, p->r, local.r);
        // Child origins are in the parent's unscaled frame. Native TREASURE
        // pearls remain 0.5 units apart under a scale-2 DUMMY parent.
        const float parent_scale = b->parent->scale > 1e-6f ? b->parent->scale : 1.0f;
        for (int i = 0; i < 3; ++i)
            b->now.t[i] = (p->r[3 * i] * local.t[0] + p->r[3 * i + 1] * local.t[1] +
                          p->r[3 * i + 2] * local.t[2]) / parent_scale + p->t[i];
    }
}

bool bodies_init_stream(bodies_t *bs,const uint8_t *data,int size,int room_count,
                        const uint8_t *mask_data,const object_node_t **nodes,void *ctx,
                        const level_tri_t *(*triangles)(void *,int)) {
    if (!data || size < 16 || memcmp(data, "MR64OB06", 8))
        return false;
    bs->pose_ctx=NULL; bs->root_pose=NULL; bs->node_pose=NULL; bs->pose_epoch=0;
    bs->data = data;bs->nodes=nodes;bs->payload_ctx=ctx;bs->triangles=triangles;
    bs->model_count = data[8] << 8 | data[9];
    bs->count = data[10] << 8 | data[11];
    bs->models = (const object_model_t *)(data + 16);
    bs->model_boxes=calloc((size_t)(bs->model_count ? bs->model_count : 1),sizeof(float *));
    if (!bs->model_boxes) return false;
    const object_instance_t *inst = (const object_instance_t *)(data + 16 + 24 * bs->model_count);
    // Header word 12: per-instance ADDITIONAL_ACTIVE_ROOMS masks (64-bit, big-endian).
    const uint32_t masks = (uint32_t)data[12] << 24 | data[13] << 16 | data[14] << 8 | data[15];
    bs->list = calloc((size_t)(bs->count > 0 ? bs->count : 1), sizeof(body_t));
    for (int i = 0; i < bs->count; ++i) {
        body_t *b = &bs->list[i];
        const object_model_t *m = &bs->models[inst[i].model];
        b->inst = &inst[i];
        const uint8_t *mask=mask_data ? mask_data+8*i :
            masks && masks+8u*(uint32_t)(i+1)<=(uint32_t)size ? data+masks+8*i : NULL;
        if (mask) for (int k=0;k<8;++k) b->also=b->also<<8|mask[k];
        b->tris = triangles ? NULL : (const level_tri_t *)(data + m->tris);
        b->tri_count = inst[i].flags & OBJECT_COLLIDE ? m->tri_count : 0;
        b->sphere = inst[i].flags & OBJECT_SPHERE ? (float)(inst[i].flags >> 8 & 0xff) / 100.0f : 0;
        const level_tri_t *tris=b->tri_count && triangles ? triangles(ctx,inst[i].model) : b->tris;
        float r2 = 0;
        for (uint32_t t = 0; t < b->tri_count; ++t)
            for (int v = 0; v < 3; ++v) {
                const float *p = tris[t].v[v];
                const float d = p[0] * p[0] + p[1] * p[1] + p[2] * p[2];
                if (d > r2) r2 = d;
            }
        b->scale = fmaxf(fabsf(inst[i].scale[0]), fmaxf(fabsf(inst[i].scale[1]), fabsf(inst[i].scale[2])));
        const int parent = (int)(inst[i].flags >> 16) - 1;
        b->parent = parent >= 0 && parent < i ? &bs->list[parent] : NULL;
        if (b->parent) b->scale *= b->parent->scale;
        b->radius = sqrtf(r2) * b->scale;
        float offset2=0;
        for (int k=0;k<3;++k) offset2+=inst[i].body_offset[k]*inst[i].body_offset[k];
        b->radius+=sqrtf(offset2)*b->scale;
        b->enabled = true;
        for (uint32_t k = 0; k < inst[i].path_count; ++k) {
            b->theta[k] = inst[i].path[k].kind==PATH_CONVEYOR ? 0 : inst[i].path[k].theta0;
            b->linear[k] = initial_linear(&inst[i].path[k]);
            b->on[k] = inst[i].path[k].flags & PATH_ON;
            b->dir[k] = (inst[i].path[k].flags&PATH_BACKWARD) ? -1 : 1;
            const path_level_t *l = &inst[i].path[k];
            if (l->kind==PATH_SINE_SINE || l->kind==PATH_SINE_ROTATION) {
                for (int j=0;j<3;++j) {
                    b->radius+=fabsf(l->axis[j]*l->amplitude);
                    if (l->kind==PATH_SINE_SINE) b->radius+=fabsf(l->paired.child_axis[j]*l->paired.child_amplitude);
                }
            }
            if (l->kind == PATH_LINEAR_SIN || l->kind == PATH_BOUNCE) b->radius += fabsf(l->amplitude);
            if (l->kind == PATH_LINEAR) b->radius += fmaxf(fabsf(l->range_low), fabsf(l->range_high));
            if (l->kind == PATH_OFFSET || l->kind == PATH_OFFSET_ROTATION) b->radius += sqrtf(l->position[0] * l->position[0] +
                                                          l->position[1] * l->position[1] +
                                                          l->position[2] * l->position[2]);
            if (l->kind == PATH_CONVEYOR) {
                float a2=0,b2=0;
                for (int j=0;j<3;++j) { a2+=l->conveyor.a[j]*l->conveyor.a[j];b2+=l->conveyor.b[j]*l->conveyor.b[j]; }
                b->radius+=sqrtf(fmaxf(a2,b2))+l->conveyor.move_radius;
            }
        }
        if (b->sphere > 0) b->radius = b->sphere;
        placement(&b->place, &inst[i]);
        pose(bs,b);
        b->before = b->now;b->before_current=true;
    }
    const size_t n = (size_t)(bs->count > 0 ? bs->count : 1);
    const size_t rooms_n = (size_t)(room_count > 0 ? room_count : 1);
    bs->moving = calloc(n, sizeof(int));
    bs->moving_count = 0;
    for (int i = 0; i < bs->count; ++i)
        if (inst[i].path_count || (bs->list[i].parent && bs->list[i].parent->moving))
            bs->list[i].path_moving = bs->list[i].moving = true, bs->moving[bs->moving_count++] = i;
    bs->room_count = room_count;
    bs->room_first = calloc(rooms_n + 1, sizeof(int));
    bs->by_room = calloc(n, sizeof(int));
    for (int i = 0; i < bs->count; ++i)
        if ((bs->list[i].tri_count || bs->list[i].sphere > 0) && inst[i].room >= 0 && inst[i].room < room_count)
            ++bs->room_first[inst[i].room + 1];
    for (int r = 0; r < room_count; ++r) bs->room_first[r + 1] += bs->room_first[r];
    int *fill = calloc(rooms_n, sizeof(int));
    for (int i = 0; i < bs->count; ++i)
        if ((bs->list[i].tri_count || bs->list[i].sphere > 0) && inst[i].room >= 0 && inst[i].room < room_count)
            bs->by_room[bs->room_first[inst[i].room] + fill[inst[i].room]++] = i;
    free(fill);
    return true;
}

bool bodies_init(bodies_t *bs,const uint8_t *data,int size,int room_count) {
    return bodies_init_stream(bs,data,size,room_count,NULL,NULL,NULL,NULL);
}

void bodies_reset(bodies_t *bs) {
    ++bs->pose_epoch;
    for (int i = 0; i < bs->count; ++i) {
        body_t *b = &bs->list[i];
        b->awake = false;
        b->enabled = true;
        for (uint32_t k = 0; k < b->inst->path_count; ++k) {
            b->theta[k] = b->inst->path[k].kind==PATH_CONVEYOR ? 0 : b->inst->path[k].theta0;
            b->linear[k] = initial_linear(&b->inst->path[k]);
            b->on[k] = b->inst->path[k].flags & PATH_ON;
            b->dir[k] = (b->inst->path[k].flags&PATH_BACKWARD) ? -1 : 1;
        }
        pose(bs,b);
        b->before = b->now;b->before_current=true;
    }
}

void bodies_refresh(bodies_t *bs) {
    ++bs->pose_epoch;
    for (int i=0;i<bs->count;++i) {
        pose(bs,&bs->list[i]);
        bs->list[i].before=bs->list[i].now;bs->list[i].before_current=true;
    }
}

void bodies_sync(bodies_t *bs) {
    ++bs->pose_epoch;
    for (int i=0;i<bs->moving_count;++i) {
        body_t *b=&bs->list[bs->moving[i]];
        if (b->driven && b->pose_active) pose(bs,b);
    }
}

// A wrapping path teleports at its boundary. Rebase attached frames before
// their own clocks advance so collision/rope sampling never sweeps the reset.
static void rebase_path(bodies_t *bs,body_t *root) {
    root->before=root->now;root->before_current=true;
    for (int i=0;i<bs->count;++i) {
        body_t *b=&bs->list[i];
        const body_t *parent=b->parent;
        while (parent && parent!=root) parent=parent->parent;
        if (!parent) continue;
        pose(bs,b);b->before=b->now;b->before_current=true;
    }
}

static float wrap_linear(float value,float lo,float hi) {
    const float width=hi-lo;
    if (value>hi) {
        if (value-width<=hi) return value-width;
        const float tail=fmodf(value-hi,width);
        return tail>0 ? lo+tail : hi;
    }
    if (value<lo) {
        if (value+width>=lo) return value+width;
        const float tail=fmodf(lo-value,width);
        return tail>0 ? hi-tail : lo;
    }
    return value;
}

void bodies_step(bodies_t *bs, float dt, const int *rooms, int room_count) {
    ++bs->pose_epoch;
    for (int m = 0; m < bs->moving_count; ++m) {
        body_t *b = &bs->list[bs->moving[m]];
        // A settled body already reports zero displacement. Keep the first
        // copy after every pose change, including the first inactive tick.
        if (!b->before_current) { b->before=b->now;b->before_current=true; }
        // Actor/animation-only frames already hold the preceding tick's
        // completed pose. They change in bodies_sync after gameplay, not here.
        if (!b->path_moving) continue;
        bool active = false;
        for (int r = 0; r < room_count; ++r)
            active |= b->inst->room == rooms[r] || (rooms[r] < 64 && (b->also >> rooms[r] & 1));
        if (!active && !b->awake) {
            // A messaged parent can move outside visible rooms. Descendant
            // path clocks remain paused, but their placement follows it.
            // Otherwise a save/load's derived-frame rebuild moves them.
            if (b->parent && !b->parent->before_current) pose(bs,b);
            continue;
        }
        bool wrapped=false;
        for (uint32_t k = 0; k < b->inst->path_count; ++k) {
            const path_level_t *l = &b->inst->path[k];
            if (!b->on[k]) continue;
            if (l->kind == PATH_CONVEYOR) {
                float tangent[3];
                const float period=2*(3.14159265358979323846f*l->conveyor.rotate_radius+
                                      conveyor_length(l,tangent));
                const float step=b->dir[k]*l->conveyor.speed*(dt/10);
                for (int sub=0;sub<10;++sub) b->linear[k]+=step;
                b->linear[k]=fmodf(b->linear[k],period);
                if (b->linear[k]<0) b->linear[k]+=period;
                continue;
            }
            if (l->kind == PATH_LINEAR) {
                b->linear[k] += b->dir[k] * l->velocity * dt;
                if (l->range_high > l->range_low) {
                    if (l->flags&PATH_END_STOP)
                        b->linear[k]=fminf(fmaxf(b->linear[k],l->range_low),l->range_high);
                    else {
                        const float next=wrap_linear(b->linear[k],l->range_low,l->range_high);
                        wrapped|=next!=b->linear[k];b->linear[k]=next;
                    }
                }
                continue;
            }
            if (l->kind==PATH_SINE_SINE || l->kind==PATH_SINE_ROTATION)
                b->linear[k]+=b->dir[k]*l->paired.child_omega*dt;
            b->theta[k] += b->dir[k] * l->omega * dt;
            if ((l->flags & PATH_END_STOP) && l->range_high > l->range_low)
                b->theta[k] = fminf(fmaxf(b->theta[k], l->range_low), l->range_high);
        }
        pose(bs,b);
        if (wrapped) rebase_path(bs,b);
    }
}

typedef void (*tri_touch)(void *ctx, const float n[3], float distance);
void world_tri_query(const level_tri_t *tris, uint32_t count, const float p[3], float reach,
                     tri_touch touch, void *ctx);
void world_tri_query_indexed(const level_tri_t *tris,const uint32_t *indices,uint32_t count,
                             const float p[3],float reach,tri_touch touch,void *ctx);

typedef struct {
    const body_t *body;
    xform_t now, before;
    float scale;
    const float *p;          // world position queried
    body_touch_fn touch;
    void *ctx;
} local_query_t;

// Converts a model-space contact to world space and reports it.
static void local_touch(void *ctx, const float n[3], float distance) {
    const local_query_t *q = ctx;
    const xform_t *x = &q->now, *b = &q->before;
    float wn[3];
    for (int i = 0; i < 3; ++i)
        wn[i] = (x->r[3 * i] * n[0] + x->r[3 * i + 1] * n[1] + x->r[3 * i + 2] * n[2]) / q->scale;
    const float len = sqrtf(wn[0] * wn[0] + wn[1] * wn[1] + wn[2] * wn[2]);
    for (int i = 0; i < 3; ++i) wn[i] /= len;
    // Surface velocity at the contact: where the point under Max was a step ago.
    float local[3], d[3];
    for (int i = 0; i < 3; ++i) d[i] = q->p[i] - x->t[i];
    for (int j = 0; j < 3; ++j)
        local[j] = (x->r[j] * d[0] + x->r[3 + j] * d[1] + x->r[6 + j] * d[2]) / (q->scale * q->scale);
    float velocity[3];
    for (int i = 0; i < 3; ++i) {
        const float was = b->r[3 * i] * local[0] + b->r[3 * i + 1] * local[1] + b->r[3 * i + 2] * local[2] + b->t[i];
        velocity[i] = q->p[i] - was;   // displacement this step; the caller divides by dt
    }
    world_contact_damage = q->body->damage;
    q->touch(q->ctx, wn, distance * q->scale, velocity);
    world_contact_damage = 0;
}

static const float *model_boxes(const bodies_t *bs,int model,const level_tri_t *tris,uint32_t count) {
    if (!bs->model_boxes || count<16) return NULL;
    float *box=bs->model_boxes[model];
    if (box) return box;
    box=malloc((size_t)(count+1)*6*sizeof(float));if (!box) return NULL;
    for (int k=0;k<3;++k) box[k]=box[3+k]=tris[0].v[0][k];
    for (uint32_t t=0;t<count;++t) for (int k=0;k<3;++k) {
        const float lo=fminf(tris[t].v[0][k],fminf(tris[t].v[1][k],tris[t].v[2][k]));
        const float hi=fmaxf(tris[t].v[0][k],fmaxf(tris[t].v[1][k],tris[t].v[2][k]));
        box[6+6*t+k]=lo;box[6+6*t+3+k]=hi;
        if (lo<box[k]) box[k]=lo;
        if (hi>box[3+k]) box[3+k]=hi;
    }
    bs->model_boxes[model]=box;return box;
}
static bool outside_box(const float p[3],const float box[6],float reach) {
    for (int k=0;k<3;++k) if (p[k]<box[k]-reach || p[k]>box[3+k]+reach) return true;
    return false;
}
static uint32_t model_query(body_t *b,const level_tri_t *tris,uint32_t count,const float *box,
                            const float p[3],float reach,local_query_t *q) {
    if (!box) { world_tri_query(tris,count,p,reach,local_touch,q);return count; }
    if (outside_box(p,box,reach+.001f)) return 0;
    if (!b->query_indices) b->query_indices=malloc((size_t)count*sizeof(uint32_t));
    if (!b->query_indices) { world_tri_query(tris,count,p,reach,local_touch,q);return count; }
    bool fits=b->query_list_valid;
    for (int k=0;k<3;++k) fits&=fabsf(p[k]-b->query_center[k])+reach<=b->query_reach;
    if (!fits) {
        memcpy(b->query_center,p,sizeof b->query_center);
        b->query_reach=reach+.25f/b->scale;
        b->query_count=0;++b->query_rebuilds;
        for (uint32_t t=0;t<count;++t)
            if (!outside_box(p,box+6+6*t,b->query_reach+.001f)) b->query_indices[b->query_count++]=t;
        b->query_list_valid=true;
    }
    // Candidate indices retain original order. Each nearby query must fit
    // completely inside the selection box; otherwise rebuild before testing.
    world_tri_query_indexed(tris,b->query_indices,b->query_count,p,reach,local_touch,q);
    return b->query_count;
}

void bodies_drop_model_boxes(bodies_t *bs,int model) {
    if (!bs || !bs->model_boxes || model<0 || model>=bs->model_count) return;
    free(bs->model_boxes[model]);bs->model_boxes[model]=NULL;
    for (int i=0;i<bs->count;++i) if (bs->list[i].inst->model==model) {
        free(bs->list[i].query_indices);bs->list[i].query_indices=NULL;bs->list[i].query_list_valid=false;
    }
}

void bodies_query(const bodies_t *bs, const int *rooms, int room_count, const float p[3],
                  float reach, body_touch_fn touch, void *ctx) {
    bodies_query_excluding(bs,rooms,room_count,p,reach,-1,touch,ctx);
}

static void query_body(const bodies_t *bs,body_t *b,const body_t *excluded,
                       const float p[3],float reach,body_touch_fn touch,void *ctx) {
    if (!b->enabled) return;
    bool own=false;
    if (excluded) for (const body_t *ancestor=b;ancestor;ancestor=ancestor->parent)
        if (ancestor==excluded) { own=true;break; }
    if (own) return;
    const xform_t *x = &b->now;
    float d[3];
    for (int k = 0; k < 3; ++k) d[k] = p[k] - x->t[k];
    const float dist2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2], lim = b->radius + reach;
    if (dist2 > lim * lim) return;
    if (b->sphere > 0) {
        // BODY_SPHERE_COLLIDE: a sphere of the script's RADIUS at the origin.
        const float len = sqrtf(dist2);
        if (len < 1e-6f) return;
        float n[3], step[3];
        for (int i = 0; i < 3; ++i) n[i] = d[i] / len, step[i] = x->t[i] - b->before.t[i];
        world_contact_texture = LEVEL_NO_TEXTURE;
        world_contact_damage = b->damage;
        touch(ctx, n, len - b->sphere, step);
        world_contact_damage = 0;
        return;
    }
    ++b->query_requests;
    if (!b->query_cached || b->query_epoch!=bs->pose_epoch) {
        b->query_now=bodies_model_frame(b,&b->now);
        b->query_before=bodies_model_frame(b,&b->before);
        b->query_epoch=bs->pose_epoch;b->query_cached=true;++b->query_builds;
    }
    x=&b->query_now;
    for (int k=0;k<3;++k) d[k]=p[k]-x->t[k];
    // Into model space: r is rotation times scale, so divide by scale squared.
    const float s2 = b->scale * b->scale;
    float local[3];
    for (int j = 0; j < 3; ++j) local[j] = (x->r[j] * d[0] + x->r[3 + j] * d[1] + x->r[6 + j] * d[2]) / s2;
    local_query_t q = {.body=b,.now=b->query_now,.before=b->query_before,
                       .scale=b->scale,.p=p,.touch=touch,.ctx=ctx};
    const level_tri_t *tris=bs->triangles ? bs->triangles(bs->payload_ctx,b->inst->model) : b->tris;
    const float *box=model_boxes(bs,b->inst->model,tris,b->tri_count);
    b->query_candidates+=model_query(b,tris,b->tri_count,box,local,reach/b->scale,&q);
}

void bodies_query_excluding(const bodies_t *bs, const int *rooms, int room_count,
                            const float p[3], float reach, int owner,
                            body_touch_fn touch, void *ctx) {
    if (!bs) return;
    const body_t *excluded=owner>=0 && owner<bs->count ? &bs->list[owner] : NULL;
    for (int r = 0; r < room_count; ++r)
    for (int k = bs->room_first[rooms[r]]; k < bs->room_first[rooms[r] + 1]; ++k) {
        body_t *b = &bs->list[bs->by_room[k]];
        query_body(bs,b,excluded,p,reach,touch,ctx);
    }
}

void bodies_gather_near(const bodies_t *bs,const int *rooms,int room_count,const float p[3],
                        float extent,body_region_t *region) {
    region->count=0;
    if (!bs) return;
    memcpy(region->center,p,sizeof region->center);
    region->extent=extent;
    region->epoch=bs->pose_epoch;
    for (int r=0;r<room_count;++r) {
        for (int k=bs->room_first[rooms[r]];k<bs->room_first[rooms[r]+1];++k) {
            const int index=bs->by_room[k];
            body_t *body=&bs->list[index];
            const float limit=body->radius+extent+.01f;
            if (fabsf(p[0]-body->now.t[0])>limit || fabsf(p[1]-body->now.t[1])>limit ||
                fabsf(p[2]-body->now.t[2])>limit) continue;
            if (region->count==BODY_REGION_CAPACITY) {region->count=-1;return;}
            region->indices[region->count++]=index;
        }
    }
}

bool bodies_query_region(const bodies_t *bs,const body_region_t *region,const float p[3],float reach,
                         body_touch_fn touch,void *ctx) {
    if (!bs || region->count<0 || region->epoch!=bs->pose_epoch) return false;
    for (int axis=0;axis<3;++axis)
        if (fabsf(p[axis]-region->center[axis])+reach>region->extent) return false;
    for (int i=0;i<region->count;++i) query_body(bs,&bs->list[region->indices[i]],NULL,p,reach,touch,ctx);
    return true;
}

bool bodies_support(const bodies_t *bs,const int *rooms,int room_count,const float from[3],const float to[3]) {
    if (!bs) return false;
    for (int r=0;r<room_count;++r)
    for (int k=bs->room_first[rooms[r]];k<bs->room_first[rooms[r]+1];++k) {
        body_t *b=&bs->list[bs->by_room[k]];
        if (!b->enabled || b->scale<=0) continue;
        const float dx=from[0]-b->now.t[0],dz=from[2]-b->now.t[2];
        if (dx*dx+dz*dz>b->radius*b->radius || from[1]<b->now.t[1]-b->radius || to[1]>b->now.t[1]+b->radius) continue;
        if (b->sphere>0) {
            const float h2=b->sphere*b->sphere-dx*dx-dz*dz;
            if (h2<0) continue;
            const float h=sqrtf(h2),y=b->now.t[1]+h;
            if (h/b->sphere>.5f && y<=from[1] && y>=to[1]) return true;
            continue;
        }
        const xform_t x=bodies_model_frame(b,&b->now);
        const float s2=b->scale*b->scale;
        float a[3],z[3],up[3];
        for (int j=0;j<3;++j) {
            a[j]=z[j]=0;up[j]=x.r[3+j]/b->scale;
            for (int i=0;i<3;++i) {
                a[j]+=x.r[3*i+j]*(from[i]-x.t[i])/s2;
                z[j]+=x.r[3*i+j]*(to[i]-x.t[i])/s2;
            }
        }
        const level_tri_t *tris=bs->triangles ? bs->triangles(bs->payload_ctx,b->inst->model) : b->tris;
        for (uint32_t t=0;t<b->tri_count;++t) if (world_tri_support(&tris[t],a,z,up)) return true;
    }
    return false;
}

void bodies_query_stats(const bodies_t *bs,uint32_t *requests,uint32_t *builds) {
    *requests=*builds=0;
    if (bs) for (int i=0;i<bs->count;++i) {
        *requests+=bs->list[i].query_requests;*builds+=bs->list[i].query_builds;
    }
}
