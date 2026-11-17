#include "player.h"
#include <math.h>
#include <string.h>

// Values from PLAYER.OAT, JUMP.OAT, MOVABLE.OAT and the executable's
// defaults; see docs/N64_PHYSICS.md for where each one lives.
#define MASS 100.0f
#define SPEED_CAP 25.0f            // the reference fall levels off at exactly 25 units/s
#define GRAVITY 10.0f              // default room gravity, straight down
#define AIR_FRICTION 1.0f          // default room air friction
#define WALK_GAIN 14000.0f         // force per unit of input
#define WALK_DAMP 3378.38f         // 12500 * 0.27027: force per unit/s of speed
#define WALK_MAX 3500.0f           // force limit per axis and for forward+side
#define AIR_MOVE 0.95f             // forward input kept while airborne
#define AIR_SIDE 0.855f            // sidestep input kept while airborne
#define TURN_MAX ((float)M_PI)     // rad/s
#define TURN_ACCEL (8 * (float)M_PI)   // rad/s^2, also the release dampening
#define JUMP_IMPULSE 300.0f        // ground-mode default; the trace shows JUMP.OAT 400 does not apply
#define JUMP_FLOAT_TIME 0.4f
#define JUMP_FLOAT_FRACTION 0.7f
#define JUMP_REACH 1.2f            // contacts within radius * 1.2 allow a jump
#define JUMP_MIN_UP 0.2f           // ... if their normal points this far up
#define STATIC_FRICTION 0.7f       // default surface coefficients
#define KINETIC_FRICTION 0.5f
#define IDLE_FRICTION_FACTOR 2.0f  // friction factor with no movement input
#define REST_DEPTH 0.0127f         // the original rests this far into a surface

static float dot3(const float a[3], const float b[3]) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

void player_spawn(player_t *pl, const world_t *level, const float p[3], float yaw, float pitch) {
    memset(pl, 0, sizeof *pl);
    memcpy(pl->p, p, sizeof pl->p);
    pl->yaw = yaw;
    pl->pitch = pitch;
    pl->room = world_locate(level, -1, pl->p);
}

// Closest point on a triangle (Ericson, Real-Time Collision Detection 5.1.5).
static void closest_on_tri(const float p[3], const float a[3], const float b[3], const float c[3],
                           float out[3]) {
    float ab[3], ac[3], ap[3], bp[3], cp[3];
    for (int i = 0; i < 3; ++i) ab[i] = b[i] - a[i], ac[i] = c[i] - a[i], ap[i] = p[i] - a[i];
    const float d1 = dot3(ab, ap), d2 = dot3(ac, ap);
    if (d1 <= 0 && d2 <= 0) { memcpy(out, a, 12); return; }
    for (int i = 0; i < 3; ++i) bp[i] = p[i] - b[i];
    const float d3 = dot3(ab, bp), d4 = dot3(ac, bp);
    if (d3 >= 0 && d4 <= d3) { memcpy(out, b, 12); return; }
    const float vc = d1 * d4 - d3 * d2;
    if (vc <= 0 && d1 >= 0 && d3 <= 0) {
        const float t = d1 / (d1 - d3);
        for (int i = 0; i < 3; ++i) out[i] = a[i] + t * ab[i];
        return;
    }
    for (int i = 0; i < 3; ++i) cp[i] = p[i] - c[i];
    const float d5 = dot3(ab, cp), d6 = dot3(ac, cp);
    if (d6 >= 0 && d5 <= d6) { memcpy(out, c, 12); return; }
    const float vb = d5 * d2 - d1 * d6;
    if (vb <= 0 && d2 >= 0 && d6 <= 0) {
        const float t = d2 / (d2 - d6);
        for (int i = 0; i < 3; ++i) out[i] = a[i] + t * ac[i];
        return;
    }
    const float va = d3 * d6 - d5 * d4;
    if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) {
        const float t = (d4 - d3) / ((d4 - d3) + (d5 - d6));
        for (int i = 0; i < 3; ++i) out[i] = b[i] + t * (c[i] - b[i]);
        return;
    }
    const float den = 1.0f / (va + vb + vc), v = vb * den, w = vc * den;
    for (int i = 0; i < 3; ++i) out[i] = a[i] + ab[i] * v + ac[i] * w;
}

typedef void (*touch_fn)(void *ctx, const float n[3], float distance);

// Calls touch for every triangle of the current and linked rooms within reach.
static void query(const world_t *level, int room, const float p[3], float reach, touch_fn touch,
                  void *ctx) {
    int rooms[7] = {room}, count = 1;
    for (int l = 0; l < 6; ++l)
        if (level->rooms[room].links[l] >= 0) rooms[count++] = level->rooms[room].links[l];
    for (int k = 0; k < count; ++k) {
        const level_room_t *r = &level->rooms[rooms[k]];
        bool outside = false;
        for (int i = 0; i < 3; ++i)
            outside |= p[i] < r->min[i] - reach || p[i] > r->max[i] + reach;
        if (outside) continue;
        const level_tri_t *tris = world_tris(level, rooms[k]);
        for (uint32_t t = 0; t < r->collision_count; ++t) {
            const float plane = dot3(tris[t].n, p) - tris[t].d;
            if (plane > reach || plane < -reach) continue;
            float q[3], delta[3];
            closest_on_tri(p, tris[t].v[0], tris[t].v[1], tris[t].v[2], q);
            for (int i = 0; i < 3; ++i) delta[i] = p[i] - q[i];
            const float dist = sqrtf(dot3(delta, delta));
            if (dist >= reach) continue;
            float n[3];
            if (dist > 1e-6f) for (int i = 0; i < 3; ++i) n[i] = delta[i] / dist;
            else for (int i = 0; i < 3; ++i) n[i] = plane >= 0 ? tris[t].n[i] : -tris[t].n[i];
            touch(ctx, n, dist);
        }
    }
}

typedef struct {
    float push[3];
    player_t *pl;
} resolve_t;

static void resolve_touch(void *ctx, const float n[3], float dist) {
    resolve_t *r = ctx;
    const float depth = PLAYER_RADIUS - dist;
    if (depth > REST_DEPTH)
        for (int i = 0; i < 3; ++i) r->push[i] += n[i] * (depth - REST_DEPTH);
    player_t *pl = r->pl;
    if (pl->contact_count < PLAYER_MAX_CONTACTS) {
        contact_t *c = &pl->contacts[pl->contact_count++];
        memcpy(c->n, n, 12);
        c->depth = depth;
    }
}

static void can_jump_touch(void *ctx, const float n[3], float dist) {
    (void)dist;
    if (n[1] > JUMP_MIN_UP) *(bool *)ctx = true;
}

// Moves the sphere to target, pushing it out of every surface it overlaps
// further than the resting depth.
static void sweep(player_t *pl, const world_t *level, float target[3]) {
    pl->contact_count = 0;
    for (int pass = 0; pass < 4; ++pass) {
        resolve_t r = {.pl = pl};
        const int before = pl->contact_count;
        query(level, pl->room, target, PLAYER_RADIUS, resolve_touch, &r);
        if (pl->contact_count == before) break;
        // Average the pushes of this pass so corners do not double-count.
        const float scale = 1.0f / (float)(pl->contact_count - before);
        float len = 0;
        for (int i = 0; i < 3; ++i) target[i] += r.push[i] * (pass == 0 ? 1.0f : scale), len += r.push[i] * r.push[i];
        if (len < 1e-10f) break;
    }
}

// Force on one movement axis (forward, side or up) from the input along that
// axis and Max's speed along it.
static float axis_force(float input, float speed) {
    const float f = WALK_GAIN * input - WALK_DAMP * speed;
    if (input > 0.01f) return fminf(fmaxf(f, 0), WALK_MAX);
    if (input < -0.01f) return fmaxf(fminf(f, 0), -WALK_MAX);
    return 0;
}

static void turn_step(player_t *pl, float input, float h) {
    float accel;
    if (fabsf(input) < 1e-4f) {
        accel = pl->yaw_rate > 0 ? -TURN_ACCEL : pl->yaw_rate < 0 ? TURN_ACCEL : 0;
    } else {
        const float error = input * TURN_MAX - pl->yaw_rate;
        accel = fabsf(error) < 0.01f ? 0 : fmaxf(-1, fminf(1, error / TURN_MAX)) * TURN_ACCEL;
    }
    float rate = fmaxf(-TURN_MAX, fminf(TURN_MAX, pl->yaw_rate + accel * h));
    if ((rate > 0 && pl->yaw_rate < 0) || (rate < 0 && pl->yaw_rate > 0)) rate = 0;
    pl->yaw_rate = rate;
    pl->yaw += rate * h;
    if (pl->yaw >= (float)M_PI) pl->yaw -= 2 * (float)M_PI;
    if (pl->yaw < -(float)M_PI) pl->yaw += 2 * (float)M_PI;
}

static void substep(player_t *pl, const world_t *level, const input_t *in, float h) {
    // Original command layout: turn and forward are digital +-1 from keys.
    const float turn = in->turn;
    float move = in->move, side = 0;
    if (in->held & ACT_SLIDE_RIGHT) side += 1;
    if (in->held & ACT_SLIDE_LEFT) side -= 1;
    const bool jump = (in->held & ACT_JUMP) != 0;
    turn_step(pl, turn, h);
    if (!pl->grounded) move *= AIR_MOVE, side *= AIR_SIDE;

    // The original walks along (sin yaw, 0, -cos yaw); turning right raises yaw.
    const float fwd[3] = {sinf(pl->yaw), 0, -cosf(pl->yaw)};
    const float right[3] = {cosf(pl->yaw), 0, sinf(pl->yaw)};
    float force[3] = {0, -GRAVITY * MASS, 0};
    float friction_factor = 1.0f;

    // Walking: aim along the input direction at the largest input's strength.
    float target[3];
    for (int i = 0; i < 3; ++i) target[i] = fwd[i] * move + right[i] * side;
    const float length = sqrtf(dot3(target, target));
    if (length > 1e-4f) {
        const float strength = fmaxf(fabsf(move), fabsf(side)) / length;
        for (int i = 0; i < 3; ++i) target[i] *= strength;
        float f = axis_force(dot3(target, fwd), dot3(pl->v, fwd));
        float s = axis_force(dot3(target, right), dot3(pl->v, right));
        const float both = sqrtf(f * f + s * s);
        if (both > WALK_MAX) f *= WALK_MAX / both, s *= WALK_MAX / both;
        for (int i = 0; i < 3; ++i) force[i] += fwd[i] * f + right[i] * s;
    } else {
        friction_factor = IDLE_FRICTION_FACTOR;
    }

    // Jumping: an impulse, then a float that cancels part of gravity while held.
    bool floating = false;
    float impulse_up = 0;
    pl->jump_timer -= h;
    if (pl->jump_timer >= 0) floating = jump;
    else pl->jump_timer = 0;
    if (pl->jump_timer == 0 && jump) {
        bool can_jump = false;
        query(level, pl->room, pl->p, PLAYER_RADIUS * JUMP_REACH, can_jump_touch, &can_jump);
        if (can_jump) {
            impulse_up = JUMP_IMPULSE;
            pl->jump_timer = JUMP_FLOAT_TIME;
            floating = true;
        }
    }
    if (floating) force[1] += GRAVITY * MASS * JUMP_FLOAT_FRACTION;

    // Force zones in the current room (FORCE.OAT velocity fields).
    const level_zone_t *zones = world_zones(level, pl->room);
    for (uint32_t z = 0; z < level->rooms[pl->room].zone_count; ++z) {
        bool in = true;
        for (int i = 0; i < 3; ++i) in &= pl->p[i] >= zones[z].min[i] && pl->p[i] <= zones[z].max[i];
        if (!in) continue;
        for (int i = 0; i < 3; ++i)
            force[i] += zones[z].effect == ZONE_VELOCITY
                            ? zones[z].drag * MASS * (zones[z].direction[i] - pl->v[i])
                            : MASS * zones[z].direction[i];
    }

    // Air drag: quadratic up to 6.25 units/s, constant above.
    const float speed2 = dot3(pl->v, pl->v);
    if (speed2 > 0) {
        const float speed = sqrtf(speed2);
        const float s = speed < 6.25f ? speed2 : 39.0625f;
        const float drag = AIR_FRICTION * 1100.0f * s / 156.25f;
        for (int i = 0; i < 3; ++i) force[i] -= pl->v[i] / speed * drag;
    }

    // Integrate, then let the world decide where Max can be.
    float v[3], next[3];
    float v_before[3];
    memcpy(v_before, pl->v, sizeof v_before);
    for (int i = 0; i < 3; ++i) v[i] = pl->v[i] + force[i] / MASS * h;
    v[1] += impulse_up / MASS;
    const float vv = dot3(v, v);
    if (vv > SPEED_CAP * SPEED_CAP)
        for (int i = 0; i < 3; ++i) v[i] *= SPEED_CAP / sqrtf(vv);
    for (int i = 0; i < 3; ++i) next[i] = pl->p[i] + v[i] * h;
    sweep(pl, level, next);
    // Surfaces Max has sunk into past his resting depth stop motion into
    // them; lighter touches do not, and pushing out does not add speed.
    for (int c = 0; c < pl->contact_count; ++c) {
        if (pl->contacts[c].depth < REST_DEPTH) continue;
        const float into = dot3(v, pl->contacts[c].n);
        if (into < 0)
            for (int i = 0; i < 3; ++i) v[i] -= into * pl->contacts[c].n[i];
    }
    float push[3];
    for (int i = 0; i < 3; ++i) push[i] = next[i] - (pl->p[i] + v[i] * h);
    pl->grounded = pl->contact_count > 0;

    // Friction from the contact that pushes back hardest against the force.
    int best = -1;
    float best_dot = 0;
    for (int c = 0; c < pl->contact_count; ++c) {
        const float d = dot3(pl->contacts[c].n, force);
        if (d < best_dot) best_dot = d, best = c;
    }
    if (best >= 0) {
        const float *n = pl->contacts[best].n;
        const float normal_force = -best_dot;
        float tangent[3], change[3];
        const float vn = dot3(v, n);
        for (int i = 0; i < 3; ++i) tangent[i] = v[i] - vn * n[i];
        const float vt = sqrtf(dot3(tangent, tangent));
        // Static: nearly still, and the force needed to move is within reach.
        for (int i = 0; i < 3; ++i) change[i] = (v[i] - v_before[i]) * MASS / h;
        const float needed = sqrtf(dot3(change, change));
        if (vt < 0.05f && needed <= STATIC_FRICTION * friction_factor * normal_force) {
            for (int i = 0; i < 3; ++i) v[i] -= tangent[i];
        } else if (vt > 0) {
            const float dv = fminf(vt, KINETIC_FRICTION * friction_factor * normal_force / MASS * h);
            for (int i = 0; i < 3; ++i) v[i] -= tangent[i] / vt * dv;
        }
    }
    for (int i = 0; i < 3; ++i) {
        const float out = push[i];
        pl->p[i] += v[i] * h + out;
        pl->v[i] = v[i];
    }
    pl->room = world_locate(level, pl->room, pl->p);
}

void player_tick(player_t *pl, const world_t *level, const input_t *in) {
    const float h = in->dt / PLAYER_SUBSTEPS;
    for (int s = 0; s < PLAYER_SUBSTEPS; ++s)
        substep(pl, level, in, h);
}
