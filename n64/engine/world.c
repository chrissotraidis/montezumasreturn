#include "world.h"
#include <string.h>

bool world_init(world_t *w, uint8_t *data, int size) {
    if (!data || size < 12 || memcmp(data, "MR64LV04", 8))
        return false;
    w->data = data;
    w->room_count = data[8] << 8 | data[9];
    w->texture_count = data[10] << 8 | data[11];
    w->textures = (const level_texture_t *)(data + 12);
    w->rooms = (const level_room_t *)(data + 12 + 12 * w->texture_count);
    return true;
}

int world_find_room(const world_t *w, const char *name) {
    for (int i = 0; i < w->room_count; ++i)
        if (!strncmp(w->rooms[i].name, name, 8))
            return i;
    return -1;
}

static bool inside(const level_room_t *r, const float p[3]) {
    for (int i = 0; i < 3; ++i)
        if (p[i] < r->min[i] || p[i] > r->max[i])
            return false;
    return true;
}

int world_locate(const world_t *w, int current, const float p[3]) {
    if (current >= 0 && inside(&w->rooms[current], p))
        return current;
    if (current >= 0)
        for (int i = 0; i < 6; ++i) {
            const int link = w->rooms[current].links[i];
            if (link >= 0 && inside(&w->rooms[link], p))
                return link;
        }
    for (int i = 0; i < w->room_count; ++i)
        if (inside(&w->rooms[i], p) && w->rooms[i].max[0] - w->rooms[i].min[0] < 1000)
            return i;
    return current;
}
