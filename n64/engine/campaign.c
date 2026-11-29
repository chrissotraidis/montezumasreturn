#include "campaign.h"
#include <stdlib.h>
#include <math.h>
#include <string.h>

static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }
static float f32(const uint8_t *p) {
    const uint32_t bits = (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3];
    float value; memcpy(&value, &bits, 4); return value;
}

bool campaign_init(campaign_t *c, world_t *world, const player_t *player,
                   int lives, const uint8_t *data, int size) {
    if (!data || size < 16) return false;
    const bool landing_impacts = !memcmp(data, "MR64GP02", 8);
    if (!landing_impacts && memcmp(data, "MR64GP01", 8)) return false;
    const int textures = u16(data + 8), bodies = u16(data + 10), regens = u16(data + 12);
    if (textures != world->texture_count || !world->bodies || bodies != world->bodies->count ||
        16 + 4 * (textures + bodies) + 44 * regens > size) return false;
    const uint8_t *extra = data + 16 + 4 * (textures + bodies) + 44 * regens;
    const uint8_t *end = data + size;
    const char *objective[2] = {NULL, NULL};
    if (end - extra >= 4 && !memcmp(extra, "MSG1", 4)) {
        extra += 4;
        for (int i = 0; i < 2; ++i) {
            const uint8_t *terminator = memchr(extra, 0, (size_t)(end - extra));
            if (!terminator || terminator - extra >= 64) return false;
            objective[i] = (const char *)extra;
            extra = terminator + 1;
        }
    }
    const uint8_t *frictionless = NULL;
    if (end - extra >= 4 && !memcmp(extra, "ICE1", 4)) {
        if (end - extra < 4 + (textures + 7) / 8) return false;
        frictionless = extra + 4;
        extra += 4 + (textures + 7) / 8;
    }
    const bool friction = extra != end;
    if (friction) {
        if (end - extra != 4 + 8 * textures || memcmp(extra, "FRI1", 4)) return false;
        for (int i = 0; i < 2 * textures; ++i) {
            const float value = f32(extra + 4 + 4 * i);
            if (!isfinite(value) || value < 0) return false;
        }
    }
    world->surface_damage = calloc((size_t)(textures + 1 + (friction ? 2 * textures : 0)), sizeof(float));
    if (!world->surface_damage) return false;
    float *pairs = friction ? world->surface_damage + textures + 1 : NULL;
    world->surface_friction = pairs;
    if (pairs) {
        for (int i = 0; i < 2 * textures; ++i) pairs[i] = f32(extra + 4 + 4 * i);
    }
    world->frictionless = frictionless;
    world->landing_impacts = landing_impacts;
    for (int i = 0; i < textures; ++i) world->surface_damage[i] = f32(data + 16 + 4 * i);
    for (int i = 0; i < bodies; ++i)
        world->bodies->list[i].damage = f32(data + 16 + 4 * (textures + i));
    memset(c, 0, sizeof *c);
    memcpy(c->objective, objective, sizeof objective);
    c->time_limit = u16(data + 14);
    c->remaining = c->time_limit;
    c->lives = c->time_limit ? 1 : lives;
    c->initial_lives = c->lives;
    c->regen_count = regens;
    c->regens = data + 16 + 4 * (textures + bodies);
    memcpy(c->spawn, player->p, sizeof c->spawn);
    c->yaw = player->yaw; c->pitch = player->pitch;
    memcpy(c->initial_spawn, player->p, sizeof c->initial_spawn);
    c->initial_yaw = player->yaw; c->initial_pitch = player->pitch;
    return true;
}

void campaign_reset(campaign_t *c, player_t *player, const world_t *world) {
    c->lives = c->initial_lives; c->deaths = 0; c->game_over = false; c->bonus_perfect = false; c->seconds = 0; c->remaining = c->time_limit;
    memcpy(c->spawn, c->initial_spawn, sizeof c->spawn);
    c->yaw = c->initial_yaw; c->pitch = c->initial_pitch;
    player_spawn(player, world, c->spawn, c->yaw, c->pitch);
}

void campaign_tick(campaign_t *c, player_t *player, const world_t *world, float dt, int treasure, int total) {
    if (campaign_finished(c)) return;
    c->seconds += dt;
    if (c->time_limit) {
        c->bonus_perfect = total > 0 && treasure == total;
        c->remaining -= dt;
        if (c->remaining <= 0) {
            c->remaining = 0;
            return;
        }
    }
    for (int i = 0; i < c->regen_count; ++i) {
        const uint8_t *r = c->regens + 44 * i;
        if ((int16_t)u16(r) != player->room) continue;
        bool inside = true;
        for (int k = 0; k < 3; ++k) {
            const float lo = f32(r + 4 + 4 * k), hi = f32(r + 16 + 4 * k);
            inside &= player->p[k] >= lo && player->p[k] <= hi;
        }
        if (inside) {
            for (int k = 0; k < 3; ++k) c->spawn[k] = f32(r + 28 + 4 * k);
            c->yaw = f32(r + 40); c->pitch = 0;
        }
    }
    if (player->health > 0) return;
    ++c->deaths;
    if (--c->lives <= 0) { c->game_over = true; player->health = 0; return; }
    const uint32_t serial = player->attack_serial;
    player_spawn(player, world, c->spawn, c->yaw, c->pitch);
    player->attack_serial = serial + 1;
}
