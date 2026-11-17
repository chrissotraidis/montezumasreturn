#include "autopilot.h"
#include <math.h>
#include <string.h>

bool route_init(route_t *route, const uint8_t *data, int size) {
    if (!data || size < 12 || memcmp(data, "MR64WP01", 8))
        return false;
    route->count = (uint32_t)data[8] << 24 | data[9] << 16 | data[10] << 8 | data[11];
    route->points = (const float *)(data + 12);
    route->next = 0;
    return size >= 12 + 12 * (int)route->count;
}

// Steer toward a point two waypoints past the nearest one in a forward window.
void autopilot(route_t *route, const player_t *pl, input_t *in) {
    float best = 1e30f;
    uint32_t nearest = route->next;
    for (uint32_t i = route->next; i < route->count && i < route->next + 60; ++i) {
        const float *q = &route->points[3 * i];
        const float dx = q[0] - pl->p[0], dy = q[1] - pl->p[1], dz = q[2] - pl->p[2];
        const float d = dx * dx + dy * dy + dz * dz;
        if (d < best) best = d, nearest = i;
    }
    route->next = nearest;
    const uint32_t ahead = route->next + 2 < route->count ? route->next + 2 : route->count - 1;
    const float *t = &route->points[3 * ahead];
    const float dx = t[0] - pl->p[0], dz = t[2] - pl->p[2];
    // Max walks along (sin yaw, 0, -cos yaw).
    float diff = atan2f(dx, -dz) - pl->yaw;
    while (diff > (float)M_PI) diff -= 2 * (float)M_PI;
    while (diff < -(float)M_PI) diff += 2 * (float)M_PI;
    in->held = 0;
    in->turn = fabsf(diff) > 0.05f ? (diff > 0 ? 1.0f : -1.0f) : 0.0f;
    in->move = fabsf(diff) < 0.7f && dx * dx + dz * dz > 0.01f ? 1.0f : 0.0f;
    if (in->turn < 0) in->held |= ACT_LEFT;
    if (in->turn > 0) in->held |= ACT_RIGHT;
    if (in->move > 0) in->held |= ACT_FORWARD;
    if (t[1] > pl->p[1] + 0.35f && pl->grounded) in->held |= ACT_JUMP;
}
