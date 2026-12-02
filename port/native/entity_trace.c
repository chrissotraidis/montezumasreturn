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
static int include_boss_queue;
static int include_object_audit;
static uint32_t object_audit_from_tick;
static int include_body_state;
static int include_world_frame;
static int include_orientation;
static const char *animation_ids;
static int include_factory_state;
static int include_light_state;
static int include_damage_state;
static int include_physics_state;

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
        const char *queue = getenv("MONTE_ENTITY_BOSS_QUEUE");
        include_boss_queue = queue && *queue && strcmp(queue, "0");
        const char *audit = getenv("MONTE_ENTITY_OBJECT_AUDIT");
        include_object_audit = audit && *audit && strcmp(audit, "0");
        const char *audit_from=getenv("MONTE_ENTITY_AUDIT_FROM_TICK");
        object_audit_from_tick=audit_from ? (uint32_t)strtoul(audit_from,NULL,10) : 0;
        const char *body_state = getenv("MONTE_ENTITY_BODY_STATE");
        include_body_state = body_state && *body_state && strcmp(body_state, "0");
        const char *world_frame = getenv("MONTE_ENTITY_WORLD_FRAME");
        include_world_frame = world_frame && *world_frame && strcmp(world_frame, "0");
        const char *orientation = getenv("MONTE_ENTITY_ORIENTATION");
        include_orientation = orientation && *orientation && strcmp(orientation, "0");
        animation_ids = getenv("MONTE_ENTITY_CLIP_IDS");
        if (animation_ids && !*animation_ids) animation_ids = NULL;
        const char *factory = getenv("MONTE_ENTITY_FACTORY_STATE");
        include_factory_state = factory && *factory && strcmp(factory, "0");
        const char *light = getenv("MONTE_ENTITY_LIGHT_STATE");
        include_light_state = light && *light && strcmp(light, "0");
        const char *damage=getenv("MONTE_ENTITY_DAMAGE_STATE");
        include_damage_state=damage && *damage && strcmp(damage,"0");
        const char *physics_state=getenv("MONTE_ENTITY_PHYSICS_STATE");
        include_physics_state=physics_state && *physics_state && strcmp(physics_state,"0");
        setvbuf(output, NULL, _IOLBF, 0);
        fputs("tick,elapsed_ms,level,room,id,object,home_room,active,getter,x,y,z,vx,vy,vz,"
              "ai,health,initial_health", output);
        if (animation_ids) fputs(",current_clip,clip_frame",output);
        if (include_damage_state) fputs(",hit_pending,hit_ready,hit_state,queued_impulse_x,queued_impulse_y,queued_impulse_z",output);
        if (include_physics_state) fputs(",mass,bounce,air_factor,friction_factor,gravity_factor,physics_flags,environment_air,environment_gravity,controller_force_x,controller_force_y,controller_force_z",output);
        if (include_path_matrix)
            fputs(",m00,m01,m02,m10,m11,m12,m20,m21,m22", output);
        if (include_ai_state)
            fputs(",ai_state,ai_action,ai_step,ai_yaw", output);
        if (include_boss_queue)
            fputs(",throw_read,throw_write,throw_selected,throw_phase,throw_timer,throw_pending,throw_min,throw_max,throw_ready", output);
        if (include_object_audit)
            fputs(",enabled,is_enemy,is_treasure,vtable", output);
        if (include_body_state)
            fputs(",body_ptr,body_ae,body_b2,body_b6,body_ba,body_be,body_c2,body_flags", output);
        if (include_world_frame)
            fputs(",world_m00,world_m01,world_m02,world_m10,world_m11,world_m12,world_m20,world_m21,world_m22,world_x,world_y,world_z", output);
        if (include_orientation) fputs(",orientation_yaw,orientation_pitch,orientation_yaw_rate,orientation_pitch_rate",output);
        if (include_light_state) fputs(",light_fraction,light_fading,light_target,light_rate",output);
        if (include_factory_state) fputs(",factory_on,factory_period,factory_chance,factory_remaining",output);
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

// The land boss has six circular slots. Read only the pending entries.
static void write_boss_queue(uint32_t object, uint32_t getter, const char *id) {
    if (!strcmp(id,"MBOSS") && getter==0x004465b4u && guest_span(object,0x25eu)) {
        const uint32_t ai=rd32(object+0x25au);
        if (guest_span(ai,0x43du) && rd32(ai)==0x0049b130u) {
            const unsigned read=rd32(ai+0x3d1u), write=rd32(ai+0x3cdu);
            if (read<6 && write<6) {
                fprintf(output,",%u,%u,%d,%u,%.9g,",read,write,(int32_t)rd32(ai+0x3d5u),
                        rd32(ai+0x2b1u),read_float(ai+0x3edu));
                for (unsigned i=read;i!=write;i=(i+1)%6)
                    fprintf(output,"%s%u",i==read ? "" : ":",rd32(ai+0x3b5u+4*i));
                fprintf(output,",%.9g,%.9g,%u",read_float(ai+0x3e5u),
                        read_float(ai+0x3e9u),rd32(ai+0x3f1u));
                return;
            }
        }
    }
    fputs(",,,,,,,,,",output);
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

// Optional local-pose observation, after the original update. These are the
// original cached joint matrices, not reconstructed world/draw transforms.
static void trace_player_frame(uint32_t tick, uint32_t body, const char *part) {
    static int initialized;
    static FILE *frames;
    if (!initialized) {
        initialized = 1;
        const char *path = getenv("MONTE_PLAYER_FRAME_TRACE");
        if (path && *path) {
            frames = fopen(path, "w");
            if (frames) fputs("tick,part,r00,r01,r02,r10,r11,r12,r20,r21,r22,x,y,z\n", frames);
        }
    }
    if (!frames || !guest_span(body, 0x6cu)) return;
    fprintf(frames, "%u,%s", tick, part);
    for (unsigned i = 0; i < 12; ++i)
        fprintf(frames, ",%.9g", read_float(body + 0x3cu + 4u * i));
    fputc('\n', frames);
}

static void trace_animation(uint32_t tick,uint32_t object,uint32_t body,const char *id) {
    static int tried; static FILE *trace;
    if (!tried) {
        tried=1; const char *path=getenv("MONTE_ANIMATION_TRACE");
        if (path && *path) {
            trace=fopen(path,"w");
            if (trace) { setvbuf(trace,NULL,_IOLBF,0); fputs("tick,object,id,previous,previous_frame,current,current_frame,blend_elapsed,clip_frames,clip_fps,node,r00,r01,r02,r10,r11,r12,r20,r21,r22,x,y,z\n",trace); }
        }
    }
    if (!trace || !guest_span(body,0x84u)) return;
    const uint32_t model=rd32(body),previous=rd32(body+0x70u),current=rd32(body+0x78u);
    if (!guest_span(model,0x40u) || !guest_span(current,0x20u)) return;
    const uint32_t cache=rd32(model+0x3cu);
    if (!guest_span(cache,4u)) return;
    const uint32_t parts=rd32(cache);
    if (!parts || parts>128 || !guest_span(cache,4u+48u*parts)) return;
    char old_name[17],name[17]; guest_name(previous,16,old_name); guest_name(current,16,name);
    for (uint32_t n=0;n<parts;++n) {
        fprintf(trace,"%u,%08x,%s,%s,%.9g,%s,%.9g,%.9g,%u,%.9g,%u",tick,object,id,
                old_name,read_float(body+0x74u),name,read_float(body+0x7cu),read_float(body+0x80u),
                rd32(current+0x10u),read_float(current+0x1cu),n);
        for (unsigned k=0;k<12;++k) fprintf(trace,",%.9g",read_float(cache+4u+48u*n+4u*k));
        fputc('\n',trace);
    }
}

void montezuma_trace_entities(uint32_t tick, uint64_t elapsed_ms) {
    char level[9], room[9];
    guest_name(0x00794b04u, 8, level);
    guest_name(rd32(0x00714de0u), 8, room);
    const int audit_census=include_object_audit && tick>=object_audit_from_tick;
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
        if (audit_census) {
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
                                   audit_census ? 0x44u : 0;
        guest_name(rd32(object + 0x50u), 8, home);
        if (!audit_census && !*id && ((!transform && !(include_factory_state && vtable==0x004603fcu)) || !matches_list(anonymous_rooms, home, 0)))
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
        // The player owns separate allocated bodies for the legs and arms.
        if (getter == 0x00454afcu && guest_span(object, 0x1293u)) {
            trace_player_frame(tick, rd32(object + 0x128bu), "legs");
            trace_player_frame(tick, rd32(object + 0x128fu), "arms");
            trace_animation(tick, object, rd32(object + 0x128bu), "PLAYER_LEGS");
            trace_animation(tick, object, rd32(object + 0x128fu), "PLAYER_ARMS");
        }
        if (animation_ids) {
            const uint32_t body = object + 0xecu;
            const int has_body = getter == 0x004465b4u || vtable == 0x004a78d0u;
            if (has_body && matches_list(animation_ids,id,1) && guest_span(body,0x80u) &&
                guest_span(rd32(body+0x78u),16u)) {
                char clip[17];
                guest_name(rd32(body+0x78u),16,clip);
                fprintf(output,",%s,%.9g",clip,read_float(body+0x7cu));
            } else fputs(",,",output);
        }
        if (getter==0x004465b4u || vtable==0x004a78d0u)
            trace_animation(tick,object,object+0xecu,id);
        if (include_damage_state) {
            const uint32_t ai=getter==0x004465b4u ? rd32(object+0x25au) : 0;
            const uint32_t type=guest_span(ai,4u) ? rd32(ai) : 0;
            if (type==0x0049b130u && guest_span(ai,0x441u))
                fprintf(output,",%.9g,%u,%u",read_float(ai+0x41du),rd32(ai+0x43du),rd32(ai+0x2cu));
            else if (type==0x00481f90u && guest_span(ai,0x14au))
                fprintf(output,",%.9g,,%u",read_float(ai+0x146u),rd8(ai+0x48u));
            else fputs(",,,",output);
            if (physics && guest_span(object+physics,0x86u))
                for (unsigned k=0;k<3;++k) fprintf(output,",%.9g",read_float(object+physics+0x7au+4u*k));
            else fputs(",,,",output);
        }
        if (include_physics_state) {
            if (physics && guest_span(object+physics,48u)) {
                for (unsigned k=0;k<5;++k)
                    fprintf(output,",%.9g",read_float(object+physics+24u+4u*k));
                fprintf(output,",%u",rd32(object+physics+44u));
            } else fputs(",,,,,,",output);
            const uint32_t room_ptr=physics && guest_span(object+physics,0x8au) ? rd32(object+physics+0x86u) : 0;
            const uint32_t environment=guest_span(room_ptr,0x9du) ? rd32(room_ptr+0x99u) : 0;
            if (guest_span(environment,0x1edu))
                fprintf(output,",%.9g,%.9g",read_float(environment+0x1e5u),read_float(environment+0x19u));
            else fputs(",,",output);
            if (physics && guest_span(object+physics,0xef8u))
                for (unsigned k=0;k<3;++k) fprintf(output,",%.9g",read_float(object+physics+0xeecu+4u*k));
            else fputs(",,,",output);
        }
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
        if (include_boss_queue)
            write_boss_queue(object,getter,id);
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
        if (include_world_frame) {
            // Factory update/spawn consumes the base object's frame pointer.
            // Read it directly; no guest callback or state mutation is needed.
            const uint32_t frame = rd32(object + 0x3cu);
            if (guest_span(frame, 48u)) {
                for (unsigned i = 0; i < 12; ++i) fprintf(output, ",%.9g", read_float(frame + 4u*i));
            } else fputs(",,,,,,,,,,,,", output);
        }
        if (include_orientation) {
            const uint32_t pose=physics && guest_span(object+physics,0x6eu) ? rd32(object+physics+0x6au) : 0;
            if (guest_span(pose,0x54u))
                fprintf(output,",%.9g,%.9g,%.9g,%.9g",read_float(pose+0x28u),read_float(pose+0x4cu),
                        read_float(pose+0x2cu),read_float(pose+0x50u));
            else fputs(",,,,",output);
        }
        if (include_light_state) {
            // The light constructor installs this class and destructor.
            if (vtable==0x00470090u && guest_span(object,0x114u) && rd32(object)==0x004708bcu)
                fprintf(output,",%.9g,%u,%.9g,%.9g",read_float(object+0x104u),rd32(object+0x108u),
                        read_float(object+0x10cu),read_float(object+0x110u));
            else fputs(",,,,",output);
        }
        if (include_factory_state) {
            if (vtable==0x004603fcu && guest_span(object,0x198u))
                fprintf(output,",%u,%.9g,%u,%.9g",rd32(object+0x194u),read_float(object+0x184u),
                        rd32(object+0x188u),read_float(object+0x18cu));
            else fputs(",,,,",output);
        }
        fputc('\n', output);
    }
}

// Optional constructor audit, forwarding unchanged to the original initializer.
// Records permit separating authored launch velocity from later contacts.
void fn_0044dd78(X86 *c);
void montezuma_observe_physics_init(X86 *c) {
    const uint32_t stack = c->r[R_ESP];
    const uint32_t physics = rd32(stack + 4u);
    const uint32_t orientation = rd32(stack + 16u);
    fn_0044dd78(c);
    static int tried;
    static FILE *initial;
    if (!tried) {
        tried=1;
        const char *path=getenv("MONTE_PHYS_INIT_TRACE");
        if (path && *path) {
            initial=fopen(path,"w");
            if (initial) {
                setvbuf(initial,NULL,_IOLBF,0);
                fputs("tick,physics,x,y,z,vx,vy,vz,mass,bounce,air,friction,gravity,flags,radius,yaw,pitch,yaw_rate,pitch_rate\n",initial);
            }
        }
    }
    if (initial && guest_span(physics,56u)) {
        fprintf(initial,"%u,%08x",rd32(0x00714b58u),physics);
        for (unsigned i=0;i<13;++i) {
            if (i==11) fprintf(initial,",%u",rd32(physics+4u*i));
            else fprintf(initial,",%.9g",read_float(physics+4u*i));
        }
        if (guest_span(orientation,0x54u)) {
            fprintf(initial,",%.9g,%.9g,%.9g,%.9g",read_float(orientation+0x28u),
                    read_float(orientation+0x4cu),read_float(orientation+0x2cu),read_float(orientation+0x50u));
        } else fputs(",,,,",initial);
        fputc('\n',initial);
    }
}

// Optional scalar sweep audit for physical treasure bodies. The original
// function still computes every contact and returns the unchanged result.
void fn_0044f3b4(X86 *c);
void montezuma_observe_physics_sweep(X86 *c) {
    const uint32_t stack=c->r[R_ESP],output_velocity=rd32(stack+4u),target=rd32(stack+8u),physics=rd32(stack+12u);
    // Optional bounded vector observation of the existing sweep. Capture the
    // requested velocity before forwarding, since the guest may reuse buffers.
    static int vector_tried;
    static FILE *vectors, *planes;
    static unsigned sweep_index;
    static uint32_t first_tick,last_tick;
    if (!vector_tried) {
        vector_tried=1;
        const char *path=getenv("MONTE_PLAYER_PHYS_VECTOR_TRACE");
        const char *first=getenv("MONTE_PLAYER_PHYS_FIRST_TICK"),*last=getenv("MONTE_PLAYER_PHYS_LAST_TICK");
        if (path && *path && first && last) {
            first_tick=(uint32_t)strtoul(first,NULL,10);last_tick=(uint32_t)strtoul(last,NULL,10);
            if (first_tick<=last_tick) vectors=fopen(path,"w");
            if (vectors) {
                const char *plane_path=getenv("MONTE_PLAYER_CONTACT_PLANES");
                if (plane_path && *plane_path) planes=fopen(plane_path,"w");
                if (planes) fputs("sweep,tick,physics,contact,nx,ny,nz,px,py,pz\n",planes);
                setvbuf(vectors,NULL,_IOLBF,0);
                fputs("tick,physics,h,x,y,z,vx,vy,vz,target_vx,target_vy,target_vz,reached_vx,reached_vy,reached_vz,contacts\n",vectors);
            }
        }
    }
    const uint32_t vector_tick=rd32(0x00714b58u);
    const int vector_observe=vectors && vector_tick>=first_tick && vector_tick<=last_tick &&
        guest_span(physics,0x96u) && read_float(physics+24u)==100 && guest_span(target,12u);
    float vector_before[9]={0};
    if (vector_observe) for (unsigned k=0;k<3;++k) {
        vector_before[k]=read_float(physics+4u*k);
        vector_before[3+k]=read_float(physics+12u+4u*k);
        vector_before[6+k]=read_float(target+4u*k);
    }
    const int treasure=guest_span(physics,0x96u) && read_float(physics+24u)==75;
    float p=0,v=0,want=0;
    if (treasure) { p=read_float(physics+4u); v=read_float(physics+16u); want=read_float(target+4u); }
    fn_0044f3b4(c);
    if (vector_observe && guest_span(output_velocity,12u)) {
        fprintf(vectors,"%u,%08x,%.9g",vector_tick,physics,read_float(0x007152a0u));
        for (unsigned k=0;k<9;++k) fprintf(vectors,",%.9g",vector_before[k]);
        for (unsigned k=0;k<3;++k) fprintf(vectors,",%.9g",read_float(output_velocity+4u*k));
        const uint32_t count=rd32(physics+0x92u);
        fprintf(vectors,",%u\n",count);
        // The 0x58-byte contacts end at the next guest buffer. Observe only
        // validated records, after the original has finished selecting planes.
        if (planes && count<=20 && guest_span(physics,0x96u+count*0x58u)) {
            for (unsigned i=0;i<count;++i) {
                const uint32_t normal=physics+0x96u+i*0x58u+12u;
                fprintf(planes,"%u,%u,%08x,%u,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g\n",sweep_index,vector_tick,physics,i,
                        read_float(normal),read_float(normal+4u),read_float(normal+8u),
                        read_float(normal-12u),read_float(normal-8u),read_float(normal-4u));
            }
        }
        ++sweep_index;
    }
    static int tried; static FILE *steps;
    if (!tried) {
        tried=1;
        const char *path=getenv("MONTE_PHYS_STEP_TRACE");
        if (path && *path) {
            steps=fopen(path,"w");
            if (steps) { setvbuf(steps,NULL,_IOLBF,0); fputs("tick,physics,h,old_y,old_vy,target_vy,reached_vy,contacts\n",steps); }
        }
    }
    if (steps && treasure && guest_span(output_velocity,12u))
        fprintf(steps,"%u,%08x,%.9g,%.9g,%.9g,%.9g,%.9g,%u\n",rd32(0x00714b58u),physics,
                read_float(0x007152a0u),p,v,want,read_float(output_velocity+4u),rd32(physics+0x92u));
}

// Optional draw-callback audit. Forward unchanged, then read its matrix and
// hierarchy depth. This never calls a new guest function or edits game state.
void fn_0044a00c(X86 *c);
void fn_00449fac(X86 *c);
static void observe_body_scale(X86 *c,void (*original)(X86 *),const char *curve) {
    const uint32_t stack=c->r[R_ESP],matrix=rd32(stack+4u),depth=rd32(stack+8u),value=rd32(stack+12u);
    original(c);
    static int tried; static FILE *trace; static const char *ids;
    if (!tried) {
        tried=1; const char *path=getenv("MONTE_BODY_SCALE_TRACE"); ids=getenv("MONTE_BODY_SCALE_IDS");
        if (path && *path) {
            trace=fopen(path,"w");
            if (trace) { setvbuf(trace,NULL,_IOLBF,0); fputs("tick,object,id,curve,depth,threshold,sx,sy,sz,tx,ty,tz\n",trace); }
        }
    }
    if (!trace || !guest_span(value,4u) || !guest_span(matrix,48u) || value<0x19au || read_float(value)>=9.999f) return;
    const uint32_t object=value-0x19au; char id[16]; guest_name(object+0x10u,15,id);
    if (!*id || (ids && *ids && !matches_list(ids,id,1))) return;
    fprintf(trace,"%u,%08x,%s,%s,%u,%.9g",rd32(0x00714b58u),object,id,curve,depth,read_float(value));
    const unsigned fields[]={0,4,8,9,10,11};
    for (unsigned i=0;i<6;++i) fprintf(trace,",%.9g",read_float(matrix+4u*fields[i]));
    fputc('\n',trace);
}
void montezuma_observe_body_scale_linear(X86 *c) { observe_body_scale(c,fn_0044a00c,"linear"); }
void montezuma_observe_body_scale_pulse(X86 *c) { observe_body_scale(c,fn_00449fac,"pulse"); }

// Observe queued impulses at original message delivery, before physics consumes
// them. Forward unchanged; never synthesize a message or alter the guest state.
void fn_00462848(X86 *c);
void montezuma_observe_object_message(X86 *c) {
    const uint32_t stack=c->r[R_ESP],object=rd32(stack+4u),message=rd32(stack+8u);
    static int tried; static FILE *trace;
    if (!tried) {
        tried=1; const char *path=getenv("MONTE_HIT_TRACE");
        if (path && *path) {
            trace=fopen(path,"w");
            if (trace) { setvbuf(trace,NULL,_IOLBF,0); fputs("tick,object,id,ai,message_kind,mass,vx,vy,vz,ix,iy,iz,before_health,before_pending,after_health,after_pending,tx,ty,tz,px,py,pz,hx,hy,hz,yaw,pitch,side,back,ready\n",trace); }
        }
    }
    uint32_t ai=0,type=0,physics=0,tick=0; int observe=0;
    float impulse[3]={0},velocity[3]={0},position[6]={0},mass=0,health=0,pending=0;
    if (trace && guest_span(object,0x2e4u)) {
        const uint32_t table=rd32(object+0x40u);ai=rd32(object+0x25au);
        type=guest_span(ai,0x14au) ? rd32(ai) : 0;
        if (guest_span(table,12u) && rd32(table+8u)==0x004465b4u &&
            ((type==0x00481f90u && guest_span(ai,0x4b6u)) || (type==0x0049b130u && guest_span(ai,0x44du)))) {
            physics=object+0x25eu;
            for (unsigned k=0;k<3;++k) {
                impulse[k]=read_float(physics+0x7au+4u*k);velocity[k]=read_float(physics+12u+4u*k);
            }
            observe=impulse[0]!=0 || impulse[1]!=0 || impulse[2]!=0;
            const uint32_t player=rd32(0x00714ebcu);
            for (unsigned k=0;k<3;++k) {
                position[k]=read_float(physics+4u*k);
                if (guest_span(player,0x2fdu)) position[k+3]=read_float(player+0x2f1u+4u*k);
            }
            mass=read_float(physics+0x18u);tick=rd32(0x00714b58u);
            health=read_float(ai+(type==0x00481f90u ? 0x49eu : 0x415u));
            pending=read_float(ai+(type==0x00481f90u ? 0x146u : 0x41du));
        }
    }
    fn_00462848(c);
    if (observe) {
        char id[16];guest_name(object+0x10u,15,id);
        fprintf(trace,"%u,%08x,%s,%s,%u,%.9g",tick,object,id,type==0x00481f90u ? "air" : "land",guest_span(message,1u) ? rd8(message) : 255,mass);
        for (unsigned k=0;k<3;++k) fprintf(trace,",%.9g",velocity[k]);
        for (unsigned k=0;k<3;++k) fprintf(trace,",%.9g",impulse[k]);
        fprintf(trace,",%.9g,%.9g,%.9g,%.9g",health,pending,
                read_float(ai+(type==0x00481f90u ? 0x49eu : 0x415u)),read_float(ai+(type==0x00481f90u ? 0x146u : 0x41du)));
        for (unsigned k=0;k<6;++k) fprintf(trace,",%.9g",position[k]);
        const uint32_t direction=ai+(type==0x0049b130u ? 0x441u : 0x4aau);
        for (unsigned k=0;k<3;++k) fprintf(trace,",%.9g",read_float(direction+4u*k));
        const uint32_t pose=rd32(physics+0x6au);
        if (guest_span(pose,0x50u)) fprintf(trace,",%.9g,%.9g",read_float(pose+0x28u),read_float(pose+0x4cu));
        else fputs(",,",trace);
        if (type==0x0049b130u)
            fprintf(trace,",%.9g,%.9g,%u",read_float(ai+0x178u),read_float(ai+0x17cu),rd32(ai+0x43du));
        else fprintf(trace,",,,%u",rd32(ai+0x4a6u));
        fputc('\n',trace);
    }
}
