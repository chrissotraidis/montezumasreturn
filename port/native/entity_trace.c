#include "adapters.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

static FILE *output;
static const char *id_filter;
static const char *anonymous_rooms;
static int include_path_matrix;
static int include_ai_state;
static int include_object_audit;
static int include_body_state;

static int guest_span(uint32_t address, uint32_t bytes) {
    return address >= GUEST_NULL_LIMIT && address <= GUEST_SIZE - bytes;
}

static void guest_name(uint32_t address, size_t length, char *name) {
    size_t i = 0;
    if (guest_span(address, (uint32_t)length)) {
        for (; i < length; ++i) {
            const unsigned ch = rd8(address + (uint32_t)i);
            if (!ch)
                break;
            name[i] = ch >= 0x21 && ch <= 0x7e && ch != ',' && ch != '"' ? (char)ch : '?';
        }
    }
    name[i] = '\0';
}

static float read_float(uint32_t address) {
    const uint32_t bits = rd32(address);
    float value;
    memcpy(&value, &bits, sizeof(value));
    return value;
}

int montezuma_entity_trace_enabled(void) {
    static int tried;
    if (!tried) {
        tried = 1;
        const char *path = getenv("MONTE_ENTITY_TRACE");
        if (!path || !*path)
            return 0;
        const char *motion = getenv("MONTE_GAMEPLAY_TRACE");
        const char *campaign = getenv("MONTE_CAMPAIGN_TRACE");
        if ((motion && !strcmp(motion, path)) || (campaign && !strcmp(campaign, path))) {
            fputs("MONTE_ENTITY_TRACE needs its own path\n", stderr);
            return 0;
        }
        output = fopen(path, "w");
        if (!output) {
            perror(path);
            return 0;
        }
        id_filter = getenv("MONTE_ENTITY_IDS");
        if (id_filter && !*id_filter)
            id_filter = NULL;
        anonymous_rooms = getenv("MONTE_ENTITY_ANONYMOUS_ROOM");
        if (anonymous_rooms && !*anonymous_rooms)
            anonymous_rooms = NULL;
        const char *matrix = getenv("MONTE_ENTITY_MATRIX");
        include_path_matrix = matrix && *matrix && strcmp(matrix, "0");
        const char *ai_state = getenv("MONTE_ENTITY_AI_STATE");
        include_ai_state = ai_state && *ai_state && strcmp(ai_state, "0");
        const char *audit = getenv("MONTE_ENTITY_OBJECT_AUDIT");
        include_object_audit = audit && *audit && strcmp(audit, "0");
        const char *body_state = getenv("MONTE_ENTITY_BODY_STATE");
        include_body_state = body_state && *body_state && strcmp(body_state, "0");
        setvbuf(output, NULL, _IOLBF, 0);
        fputs("tick,elapsed_ms,level,room,id,object,home_room,active,getter,x,y,z,vx,vy,vz,"
              "ai,health,initial_health", output);
        if (include_path_matrix)
            fputs(",m00,m01,m02,m10,m11,m12,m20,m21,m22", output);
        if (include_ai_state)
            fputs(",ai_state,ai_action,ai_step,ai_yaw", output);
        if (include_object_audit)
            fputs(",enabled,is_enemy,is_treasure,vtable", output);
        if (include_body_state)
            fputs(",body_ptr,body_ae,body_b2,body_b6,body_ba,body_be,body_c2,body_flags", output);
        fputc('\n', output);
    }
    return output != NULL;
}

// Room names match exactly. ID filters also accept a trailing '*' prefix.
static int matches_list(const char *list, const char *name, int allow_prefix) {
    const size_t name_length = strlen(name);
    for (const char *start = list; start && *start;) {
        const char *end = strchr(start, ',');
        size_t length = end ? (size_t)(end - start) : strlen(start);
        const int prefix = allow_prefix && length && start[length - 1] == '*';
        if (prefix)
            --length;
        if ((length || prefix) && (prefix || name_length == length) &&
            !strncasecmp(start, name, length))
            return 1;
        start = end ? end + 1 : NULL;
    }
    return 0;
}

static void write_health(uint32_t object, uint32_t getter) {
    // The body constructor copies its AI controller into object+0x25a.
    // Its first callback identifies the controller's actual layout.
    if (getter == 0x004465b4u && guest_span(object, 0x25eu)) {
        const uint32_t ai = rd32(object + 0x25au);
        if (guest_span(ai, 4u)) {
            const uint32_t first = rd32(ai);
            if (first == 0x0049b130u && guest_span(ai, 0x419u)) {
                fprintf(output, ",land,%.9g,%.9g", read_float(ai + 0x415u),
                        read_float(ai + 0x411u));
                return;
            }
            if (first == 0x00481f90u && guest_span(ai, 0x4a6u)) {
                fprintf(output, ",air,%.9g,%.9g", read_float(ai + 0x49eu),
                        read_float(ai + 0x4a2u));
                return;
            }
        }
    }
    fputs(",,,", output);
}

static void write_ai_state(uint32_t object, uint32_t getter) {
    // The land controller dispatch at 0049ac46 indexes the state at +0x2c.
    // Its update also refers to the current action and body heading.
    if (getter == 0x004465b4u && guest_span(object, 0x25eu)) {
        const uint32_t ai = rd32(object + 0x25au);
        if (guest_span(ai, 0x43du) && rd32(ai) == 0x0049b130u) {
            fprintf(output, ",%u,%d,%u", rd32(ai + 0x2cu), (int32_t)rd32(ai + 0x439u),
                    rd32(ai + 0x28u));
            const uint32_t physics = rd32(ai + 0xcu);
            if (guest_span(physics, 0x72u)) {
                const uint32_t pose = rd32(physics + 0x6eu);
                if (guest_span(pose, 0x2cu)) {
                    fprintf(output, ",%.9g", read_float(pose + 0x28u));
                    return;
                }
            }
            fputc(',', output);
            return;
        }
    }
    fputs(",,,,", output);
}

void montezuma_trace_entities(uint32_t tick, uint64_t elapsed_ms) {
    char level[9], room[9];
    guest_name(0x00794b04u, 8, level);
    guest_name(rd32(0x00714de0u), 8, room);
    // The original object-ID lookup walks the same list. Read only; never
    // call guest callbacks. A bounded walk also handles a corrupt list.
    uint32_t node = rd32(0x007152a8u);
    for (unsigned n = 0; n < 4096 && guest_span(node, 8u); ++n, node = rd32(node)) {
        const uint32_t object = rd32(node + 4u);
        if (!guest_span(object, 0x54u))
            continue;
        char id[16], home[9];
        guest_name(object + 0x10u, 15, id);
        const unsigned active = rd32(object + 0x38u) != 0;
        if (include_object_audit) {
            // Read-only census, including dormant/anonymous room objects.
        } else if (*id) {
            if (id_filter ? !matches_list(id_filter, id, 1) : !active)
                continue;
        } else if (!anonymous_rooms || !active) {
            continue;
        }
        const uint32_t vtable = rd32(object + 0x40u);
        const uint32_t getter = guest_span(vtable, 12u) ? rd32(vtable + 8u) : 0;
        const uint32_t physics = getter == 0x004465b4u ? 0x25eu :
                                 getter == 0x00454afcu ? 0x2f1u : 0;
        // The path-driven model class supplies its matrix translation to
        // the engine at 004a7e1d. It has no physics getter or velocity slot.
        const uint32_t transform = physics ? physics : vtable == 0x004a78d0u ? 0x14cu :
                                   include_object_audit ? 0x44u : 0;
        guest_name(rd32(object + 0x50u), 8, home);
        if (!include_object_audit && !*id && (!transform || !matches_list(anonymous_rooms, home, 0)))
            continue;
        fprintf(output, "%u,%llu,%s,%s,%s,%08x,%s,%u,%08x", tick,
                (unsigned long long)elapsed_ms, level, room, id, object, home, active, getter);
        if (transform && guest_span(object, transform + 12u)) {
            const uint32_t xyz = object + transform;
            fprintf(output, ",%.9g,%.9g,%.9g", read_float(xyz), read_float(xyz + 4u),
                    read_float(xyz + 8u));
        } else {
            fputs(",,,", output);
        }
        if (physics && guest_span(object, physics + 24u)) {
            const uint32_t velocity = object + physics + 12u;
            fprintf(output, ",%.9g,%.9g,%.9g", read_float(velocity),
                    read_float(velocity + 4u), read_float(velocity + 8u));
        } else {
            fputs(",,,", output);
        }
        write_health(object, getter);
        if (include_path_matrix) {
            // The path model stores nine basis components immediately
            // before the translation. Actor physics uses another layout.
            if (!physics && transform && guest_span(object, transform + 12u)) {
                const uint32_t matrix = object + transform - 36u;
                for (unsigned i = 0; i < 9; ++i)
                    fprintf(output, ",%.9g", read_float(matrix + 4u * i));
            } else {
                fputs(",,,,,,,,,", output);
            }
        }
        if (include_ai_state)
            write_ai_state(object, getter);
        if (include_object_audit)
            fprintf(output, ",%u,%u,%u,%08x", rd32(object + 0x30u) != 0,
                    rd32(object + 0x28u) != 0, rd32(object + 0x2cu) != 0, vtable);
        if (include_body_state) {
            // Optional read-only body tween audit. The verified movable/path
            // body getter returns the inline body at +0xec (not a pointer).
            const uint32_t body = getter == 0x004465b4u || vtable == 0x004a78d0u ? object + 0xecu : 0;
            if (guest_span(body, 0xfau)) {
                fprintf(output, ",%08x", body);
                for (unsigned i = 0; i < 6; ++i) fprintf(output, ",%.9g", read_float(body + 0xaeu + 4u*i));
                fprintf(output, ",%08x", rd32(body + 0xf6u));
            } else fputs(",,,,,,,,", output);
        }
        fputc('\n', output);
    }
}
