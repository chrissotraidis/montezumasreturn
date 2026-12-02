// Host build of the N64 player physics for fast comparison with reference
// traces. Prints the same MR64T lines as the n3_replay ROM.
// Build: scripts/n64/sim.sh; run: build/n64/sim level.bin t1rec.bin
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "player.h"
#include "world.h"
#include "autopilot.h"
#include "bodies.h"
#include "events.h"
#include "actors.h"
#include "poses.h"
#include "campaign.h"
#include "pak_motion.h"
#include "factories.h"
#include "particles.h"
#include "scene_light_frames.h"
#include <math.h>
#include <ctype.h>
#include <stdarg.h>
static void diagnostic(const char *format,...) { va_list args; va_start(args,format); vfprintf(stderr,format,args); va_end(args); }
static uint8_t *read_optional_near(const char *level,const char *name,int *size);
// Logic-only voice ownership for the host model. Actual PCM, attenuation,
// channel limits and completion are measured in the N64 effects backend.
static bool particle_voice(void *ctx,int command,int slot,int event,const float position[3],const player_t *player){
    bool *playing=ctx;(void)event;(void)position;(void)player;
    if(slot<0 || slot>=1024)return false;
    if(command==PARTICLE_SOUND_STOP)playing[slot]=false;
    if(command==PARTICLE_SOUND_PLAY)playing[slot]=true;
    return playing[slot];
}

static uint8_t *read_file(const char *path, int *size) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END);
    *size = (int)ftell(f);
    fseek(f, 0, SEEK_SET);
    uint8_t *data = malloc(*size);
    if (fread(data, 1, *size, f) != (size_t)*size) { perror(path); exit(1); }
    fclose(f);
    return data;
}
static uint8_t *read_optional_near(const char *level,const char *name,int *size){
    char path[1024];const char *slash=strrchr(level,'/');
    snprintf(path,sizeof path,"%.*s%s",slash ? (int)(slash-level+1) : 0,level,name);
    *size=0;FILE *f=fopen(path,"rb");if(!f)return NULL;fclose(f);return read_file(path,size);
}

static bool stage_save_id(const char *level,uint32_t *asset_id) {
    int size;
    uint8_t *id=read_optional_near(level,"saveid.bin",&size);
    if (size==4) *asset_id=(uint32_t)id[0]<<24|(uint32_t)id[1]<<16|(uint32_t)id[2]<<8|id[3];
    free(id);
    return size==4;
}

static void swap2(void *p) { uint8_t *b = p, t = b[0]; b[0] = b[1]; b[1] = t; }
static void swap4(void *p) {
    uint8_t *b = p, t = b[0]; b[0] = b[3]; b[3] = t; t = b[1]; b[1] = b[2]; b[2] = t;
}

// Converts the big-endian level file to host order in place.
static void swap_level(uint8_t *data) {
    const int rooms = data[8] << 8 | data[9], textures = data[10] << 8 | data[11];
    level_room_t *r = (level_room_t *)(data + 12 + 12 * textures);
    for (int i = 0; i < rooms; ++i, ++r) {
        for (int k = 0; k < 3; ++k) swap4(&r->translation[k]);
        for (int k = 0; k < 6; ++k) swap2(&r->links[k]);
        for (int k = 0; k < 3; ++k) swap4(&r->min[k]), swap4(&r->max[k]);
        for (int k = 0; k < 6; ++k) swap4(&r->camera[k]);
        swap4(&r->scale);
        swap2(&r->batch_count);
        swap4(&r->offset), swap4(&r->collision), swap4(&r->collision_count);
        swap4(&r->zones), swap4(&r->zone_count);
        level_tri_t *t = (level_tri_t *)(data + r->collision);
        for (uint32_t k = 0; k < r->collision_count; ++k, ++t) {
            float *f = &t->v[0][0];
            for (int j = 0; j < 13; ++j) swap4(&f[j]);
            swap2(&t->texture), swap2(&t->flags);
        }
        float *z = (float *)(data + r->zones);
        for (uint32_t k = 0; k < r->zone_count * 11; ++k) swap4(&z[k]);
    }
}

// Converts objects.bin to host order in place (the parts bodies.c reads).
static void swap_objects(uint8_t *data) {
    const int models = data[8] << 8 | data[9], instances = data[10] << 8 | data[11];
    object_model_t *m = (object_model_t *)(data + 16);
    for (int i = 0; i < models; ++i, ++m) {
        swap2(&m->node_count);
        swap4(&m->nodes), swap4(&m->tris), swap4(&m->tri_count);
        object_node_t *nodes=(object_node_t *)(data+m->nodes);
        for (int n=0;n<m->node_count;++n) {
            swap2(&nodes[n].parent); swap2(&nodes[n].batch_count);
            for (int k=0;k<9;++k) swap4(&nodes[n].rotation[k]);
            for (int k=0;k<3;++k) swap4(&nodes[n].translation[k]);
            swap4(&nodes[n].scale); swap4(&nodes[n].batches);
        }
        level_tri_t *t = (level_tri_t *)(data + m->tris);
        for (uint32_t k = 0; k < m->tri_count; ++k, ++t) {
            float *f = &t->v[0][0];
            for (int j = 0; j < 13; ++j) swap4(&f[j]);
            swap2(&t->texture), swap2(&t->flags);
        }
    }
    object_instance_t *in = (object_instance_t *)(data + 16 + 24 * models);
    for (int i = 0; i < instances; ++i, ++in) {
        swap2(&in->model), swap2(&in->room);
        uint8_t *p = (uint8_t *)in + 4;
        for (int j = 0; j < (int)(sizeof *in - 4) / 4; ++j) swap4(p + 4 * j);
    }
}

// Converts events.bin to host order in place.
static void swap_events(uint8_t *data) {
    const int objects = data[8] << 8 | data[9], actions = data[10] << 8 | data[11];
    const int targets = data[12] << 8 | data[13];
    event_object_t *o = (event_object_t *)(data + 16);
    for (int i = 0; i < objects; ++i, ++o) {
        swap4(&o->id), swap2(&o->room), swap2(&o->parent), swap2(&o->instance);
        for (int k = 0; k < 3; ++k) swap4(&o->pos[k]);
        for (int k = 0; k < 6; ++k) swap4(&o->box[k]);
        swap4(&o->counter);
        swap4(&o->damage);
        for (int k = 0; k < EV_LISTS; ++k) swap2(&o->lists[k][0]), swap2(&o->lists[k][1]);
    }
    event_action_t *a = (event_action_t *)o;
    for (int i = 0; i < actions; ++i, ++a) {
        swap4(&a->delay), swap4(&a->condition), swap4(&a->value);
        swap2(&a->first_target), swap2(&a->target_count);
    }
    uint16_t *t = (uint16_t *)a;
    for (int i = 0; i < targets; ++i) swap2(&t[i]);
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s level.bin replay.bin [from TICK x y z vx vy vz yaw yaw_rate COUNT | route FILE | passive FIXTURE]\n", argv[0]);
        return 2;
    }
    int size, rsize;
    uint8_t *data = read_file(argv[1], &size);
    uint8_t *rec = read_file(argv[2], &rsize);
    swap_level(data);
    world_t world;
    if (!world_init(&world, data, size) || memcmp(rec, "MR64RP01", 8)) { fprintf(stderr, "bad input\n"); return 1; }
    if (!getenv("MR64_NO_GRID")) world_build_grids(&world);
    // Portals from portals.bin beside the level (POR quads), unless MR64_NO_PORTALS.
    {
        char path[1024];
        snprintf(path, sizeof path, "%.*sportals.bin",
                 (int)(strrchr(argv[1], '/') ? strrchr(argv[1], '/') - argv[1] + 1 : 0), argv[1]);
        FILE *f = getenv("MR64_NO_PORTALS") ? NULL : fopen(path, "rb");
        if (f) {
            fclose(f);
            int psize;
            uint8_t *pd = read_file(path, &psize);
            for (int i = 12; i + 4 <= psize; i += 4) swap4(pd + i);
            world_set_portals(&world, pd, psize);
        }
    }
    // Bodies from objects.bin beside the level, unless MR64_NO_BODIES is set.
    static bodies_t bodies;
    char objects_path[1024];
    snprintf(objects_path, sizeof objects_path, "%.*sobjects.bin",
             (int)(strrchr(argv[1], '/') ? strrchr(argv[1], '/') - argv[1] + 1 : 0), argv[1]);
    FILE *probe = getenv("MR64_NO_BODIES") ? NULL : fopen(objects_path, "rb");
    if (probe) {
        fclose(probe);
        int osize;
        uint8_t *objects = read_file(objects_path, &osize);
        swap_objects(objects);
        if (bodies_init(&bodies, objects, osize, world.room_count)) world.bodies = &bodies;
    }
    static events_t events;
    bool have_events = false;
    char events_path[1024];
    snprintf(events_path, sizeof events_path, "%.*sevents.bin",
             (int)(strrchr(argv[1], '/') ? strrchr(argv[1], '/') - argv[1] + 1 : 0), argv[1]);
    probe = world.bodies ? fopen(events_path, "rb") : NULL;
    if (probe) {
        fclose(probe);
        int esize;
        uint8_t *ev = read_file(events_path, &esize);
        swap_events(ev);
        have_events = events_init(&events, ev, esize, world.bodies);
        if (have_events) {
            char path[1024];
            snprintf(path,sizeof path,"%.*sforces.bin",(int)(strrchr(argv[1],'/') ? strrchr(argv[1],'/')-argv[1]+1 : 0),argv[1]);
            FILE *force_file=fopen(path,"rb");int force_bytes=0;uint8_t *force_raw=NULL;
            if (force_file) { fclose(force_file);force_raw=read_file(path,&force_bytes); }
            const bool forces_loaded=events_forces(&events,force_raw,force_bytes);free(force_raw);
            if (!forces_loaded) { fprintf(stderr,"FAIL force config\n");return 2; }
            snprintf(path,sizeof path,"%.*sbumpers.bin",(int)(strrchr(argv[1],'/') ? strrchr(argv[1],'/')-argv[1]+1 : 0),argv[1]);
            FILE *file=fopen(path,"rb");int bytes=0;uint8_t *raw=NULL;
            if (file) { fclose(file);raw=read_file(path,&bytes); }
            const bool loaded=events_bumpers(&events,raw,bytes);free(raw);
            if (!loaded) { fprintf(stderr,"FAIL bumper config\n");return 2; }
            snprintf(path,sizeof path,"%.*sinventory.bin",(int)(strrchr(argv[1],'/') ? strrchr(argv[1],'/')-argv[1]+1 : 0),argv[1]);
            file=fopen(path,"rb");bytes=0;raw=NULL;
            if (file) { fclose(file);raw=read_file(path,&bytes); }
            const bool inventory_loaded=events_inventory(&events,raw,bytes);free(raw);
            if (!inventory_loaded) { fprintf(stderr,"FAIL inventory config\n");return 2; }
            events_bind_world(&events,&world);
        }
    }
    // Enemies from actors.bin beside the level (with events).
    static actors_t actors;
    bool have_actors = false;
    char actors_path[1024];
    snprintf(actors_path, sizeof actors_path, "%.*sactors.bin",
             (int)(strrchr(argv[1], '/') ? strrchr(argv[1], '/') - argv[1] + 1 : 0), argv[1]);
    probe = have_events && !getenv("MR64_NO_ACTORS") ? fopen(actors_path, "rb") : NULL;
    if (probe) {
        fclose(probe);
        int asize;
        uint8_t *ad = read_file(actors_path, &asize);
        const int count = asize >= 16 ? ad[8] << 8 | ad[9] : 0;
        for (int i = 0; i < count && 16 + sizeof(actor_def_t) * (i + 1) <= asize; ++i) {
            uint8_t *r = ad + 16 + sizeof(actor_def_t) * i;
            swap2(r + 16), swap2(r + 18), swap2(r + 22);
            for (int k = 24; k < sizeof(actor_def_t); k += 4) swap4(r + k);
        }
        const int pickups = asize >= 16 ? ad[10] << 8 | ad[11] : 0;
        for (int i = 0; i < pickups && 16 + sizeof(actor_def_t) * count + 32 * (i + 1) <= asize; ++i) {
            uint8_t *r = ad + 16 + sizeof(actor_def_t) * count + 32 * i;
            swap2(r), swap2(r + 2), swap2(r + 4);
            for (int k = 8; k < 32; k += 4) swap4(r + k);
        }
        const int ropes = asize >= 16 ? ad[12] << 8 | ad[13] : 0;
        const int rope_stride=asize>=8 && !memcmp(ad,"MR64AC06",8) ? 48 : 36;
        for (int i = 0; i < ropes && 16 + sizeof(actor_def_t) * count + 32 * pickups + rope_stride * (i + 1) <= asize; ++i) {
            uint8_t *r = ad + 16 + sizeof(actor_def_t) * count + 32 * pickups + rope_stride * i;
            swap2(r);
            for (int k = 4; k < 36; k += 4) swap4(r + k);
            if (rope_stride==48) { swap2(r+36);swap2(r+38);swap4(r+40);swap4(r+44); }
        }
        have_actors = actors_init(&actors, ad, asize, &world);
        if (have_actors) {
            char path[1024];int bytes;
            snprintf(path,sizeof path,"%.*scombat.bin",(int)(strrchr(argv[1],'/') ? strrchr(argv[1],'/')-argv[1]+1 : 0),argv[1]);
            uint8_t *raw=read_file(path,&bytes);actors.combat=combat_load(raw,bytes,actors.count);free(raw);
            if (!actors.combat) { fputs("invalid combat recipes\n",stderr);return 2; }
            world.ropes = actors.ropes, world.rope_count = actors.rope_count;
            actors_bind_events(&actors,&events);
            if (!actors_bind_ropes(&actors,&world)) { fputs("invalid rope bindings\n",stderr);return 2; }
        }
    }
    // Explicit response fixture: native constructor state plus substep sizes.
    // This bypasses gameplay and is never counted as controller evidence.
    if (argc==5 && !strcmp(argv[3],"passive")) {
        FILE *f=fopen(argv[4],"r"); int slot;
        if (!f || fscanf(f,"%d",&slot)!=1 || slot>=actors.count) return 2;
        const actor_def_t *def=slot>=0 ? actors.list[slot].def : NULL;
        particles_t particles;
        if (slot<0) {
            char path[1024]; int bytes;
            const char *slash=strrchr(argv[1],'/');
            snprintf(path,sizeof path,"%.*sparticles.bin",slash ? (int)(slash-argv[1]+1) : 0,argv[1]);
            uint8_t *raw=read_file(path,&bytes);
            if (!particles_init(&particles,raw,bytes,&world,&events) || -slot>particles.count) return 2;
            free(raw); def=&particles.defs[-slot-1].physical;
        }
        actor_t x={.def=def};
        if (slot<0) { x.pitch_rate=particles.defs[-slot-1].angular[0]; x.yaw_rate=particles.defs[-slot-1].angular[1]; }
        if (fscanf(f,"%f %f %f %f %f %f",&x.p[0],&x.p[1],&x.p[2],&x.v[0],&x.v[1],&x.v[2])!=6) return 2;
        x.room=world_locate(&world,x.def->room,x.p);
        printf("step,x,y,z,vx,vy,vz,yaw,pitch\n");
        float h; int tick=0;
        while (fscanf(f,"%f",&h)==1) {
            actors_passive_step(&x,&world,h);
            printf("%d,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g,%.9g\n",++tick,x.p[0],x.p[1],x.p[2],x.v[0],x.v[1],x.v[2],x.yaw,x.pitch);
        }
        fclose(f); return 0;
    }
    // Names for bodies whose event object has an ID in MR64_ENTITY_NAMES.
    static const char *body_names[4096];
    static const char *event_names[4096];
    const char *names = getenv("MR64_ENTITY_NAMES");
    for (const char *s = names; have_events && s && *s;) {
        const char *end = strchr(s, ',');
        const size_t len = end ? (size_t)(end - s) : strlen(s);
        char *name = calloc(len + 1, 1);
        memcpy(name, s, len);
        uint32_t h = 0x811C9DC5u;
        for (size_t i = 0; i < len; ++i) h = (h ^ (uint8_t)toupper((unsigned char)name[i])) * 0x01000193u;
        for (int i = 0; i < events.object_count; ++i)
            if (events.objects[i].id == h) {
                if (i<4096) event_names[i]=name;
                if (events.objects[i].instance >= 0 && events.objects[i].instance < 4096)
                    body_names[events.objects[i].instance] = name;
            }
        s = end ? end + 1 : NULL;
    }
    const int start_room=getenv("MR64_START_FIRST") ? 0 : world_find_room(&world, "CANNY");
    if (start_room<0 || start_room>=world.room_count) { fprintf(stderr,"invalid starting room\n"); return 2; }
    const level_room_t *room = &world.rooms[start_room];
    // vis: reads "tick x y z yaw pitch" camera rows on stdin and prints the
    // rooms seen from each (compare with when the original updates objects).
    if (argc >= 4 && !strcmp(argv[3], "vis")) {
        if (getenv("MR64_VIS_DEPTH")) world_vis_depth = atoi(getenv("MR64_VIS_DEPTH"));
        if (getenv("MR64_VIS_FAR")) world_vis_far = strtof(getenv("MR64_VIS_FAR"), 0);
        if (getenv("MR64_VIS_NEAR")) world_vis_near = strtof(getenv("MR64_VIS_NEAR"), 0);
        char line[256];
        int eye_room = world_find_room(&world, "CANNY");
        while (fgets(line, sizeof line, stdin)) {
            unsigned t;
            float e[3], yaw, pitch;
            if (sscanf(line, "%u %f %f %f %f %f", &t, &e[0], &e[1], &e[2], &yaw, &pitch) != 6) continue;
            eye_room = world_locate(&world, eye_room, e);
            int seen[WORLD_MAX_VISIBLE];
            const int n = world_visible_rooms(&world, eye_room, e, yaw, pitch, seen, WORLD_MAX_VISIBLE);
            printf("VIS %u", t);
            for (int k = 0; k < n; ++k) printf(" %.8s", world.rooms[seen[k]].name);
            printf("\n");
        }
        return 0;
    }
    // poses ROOM ENTRY_TICK COUNT: the room's moving bodies tick by tick, with
    // their clocks started at ENTRY_TICK (compare with MONTE_ENTITY_MATRIX traces).
    if (argc >= 7 && !strcmp(argv[3], "poses") && world.bodies) {
        const int r = world_find_room(&world, argv[4]);
        const uint32_t entry = (uint32_t)atoi(argv[5]), count = (uint32_t)atoi(argv[6]);
        for (int k = 0; k < world.room_count; ++k) {
            const level_room_t *b = &world.rooms[k];
            fprintf(stderr, "ROOM %.8s %.2f %.2f %.2f .. %.2f %.2f %.2f\n", b->name, b->min[0], b->min[1],
                    b->min[2], b->max[0], b->max[1], b->max[2]);
        }
        const uint32_t n = (uint32_t)rec[8] << 24 | rec[9] << 16 | rec[10] << 8 | rec[11];
        for (uint32_t t = entry; t < entry + count && t < n; ++t) {
            const uint8_t *q = rec + 12 + 6 * t;
            uint32_t bits = (uint32_t)q[0] << 24 | q[1] << 16 | q[2] << 8 | q[3];
            float dt;
            memcpy(&dt, &bits, 4);
            for (int b = 0; b < bodies.count; ++b) {
                const body_t *body = &bodies.list[b];
                if (body->inst->room != r || !body->inst->path_count) continue;
                const xform_t *x = &body->now;
                printf("POSE %u %d %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f %.5f\n", t, b,
                       x->t[0], x->t[1], x->t[2], x->r[0], x->r[1], x->r[2], x->r[3], x->r[4], x->r[5],
                       x->r[6], x->r[7], x->r[8]);
            }
            bodies_step(&bodies, dt, &r, 1);
        }
        return 0;
    }
    player_t pl;
    {
        char path[1024];
        snprintf(path,sizeof path,"%.*sswimming.bin",
                 (int)(strrchr(argv[1],'/') ? strrchr(argv[1],'/')-argv[1]+1 : 0),argv[1]);
        FILE *swimming=fopen(path,"rb");
        if (swimming) {
            fclose(swimming);int bytes;uint8_t *raw=read_file(path,&bytes);
            if (!player_swim_config(&world,raw,bytes)) return 2;
            free(raw);
        }
    }
    if (events.water_count && world.swim[SWIM_PERIOD]<=0) {
        fprintf(stderr,"FAIL missing swimming config\n");return 2;
    }
    player_spawn(&pl, &world, room->camera, room->camera[3], room->camera[4]);
    const uint32_t ticks = (uint32_t)rec[8] << 24 | rec[9] << 16 | rec[10] << 8 | rec[11];
    uint32_t first = 0, last = ticks;
    route_t route = {0};
    bool driving = false;
    if (argc >= 5 && !strcmp(argv[3], "route")) {
        int size;
        uint8_t *data = read_file(argv[4], &size);
        for (int i = 12; i + 4 <= size; i += 4) swap4(data + i);
        if (!route_init(&route, data, size)) { fprintf(stderr, "bad route\n"); return 1; }
        const float *a = &route.points[0], *b = &route.points[3 * 4];
        player_spawn(&pl, &world, a, atan2f(b[0] - a[0], -(b[2] - a[2])), 0);
        driving = true;
    }
    if (argc >= 14 && !strcmp(argv[3], "from")) {
        // Start from a reference state before tick TICK and run COUNT ticks.
        first = (uint32_t)atoi(argv[4]) - 1;
        const float p[3] = {strtof(argv[5], 0), strtof(argv[6], 0), strtof(argv[7], 0)};
        player_spawn(&pl, &world, p, strtof(argv[11], 0), 0);
        pl.v[0] = strtof(argv[8], 0), pl.v[1] = strtof(argv[9], 0), pl.v[2] = strtof(argv[10], 0);
        pl.yaw_rate = strtof(argv[12], 0);
        // Bounded native comparisons may supply the otherwise hidden swim
        // orientation/clock/vitals. This initialization is confined to `from` mode.
        const char *swim_state=getenv("MR64_FROM_SWIM_STATE");
        if (swim_state) {
            unsigned mode,spent;
            const int fields=sscanf(swim_state,"%f %f %u %u %f %f %f",&pl.swim_pitch,&pl.pitch_rate,
                       &mode,&spent,&pl.jump_timer,&pl.air,&pl.health);
            if ((fields!=5 && fields!=7) || !isfinite(pl.air) || pl.air<0 || pl.air>1 ||
                !isfinite(pl.health) || pl.health<0 || pl.health>1 || !isfinite(pl.swim_pitch) ||
                !isfinite(pl.pitch_rate) || !isfinite(pl.jump_timer) || pl.jump_timer<0 ||
                (mode!=0 && mode!=2 && mode!=3) || spent>1) return 2;
            pl.water_mode=(uint8_t)mode;pl.jump_spent=spent;pl.swim_clock=pl.jump_timer;
        }
        last = first + (uint32_t)atoi(argv[13]);
        if (last > ticks) last = ticks;
        // MR64_CAMERA names a file of reference camera rows ("tick x y z yaw
        // pitch"); bodies are stepped through every earlier tick in the rooms
        // seen from the previous row, so their clocks match the reference.
        const char *camera_path = getenv("MR64_CAMERA");
        FILE *cams = camera_path ? fopen(camera_path, "r") : NULL;
        if (cams) {
            static float cam[200000][5];
            static bool have[200000];
            char line[256];
            while (fgets(line, sizeof line, cams)) {
                unsigned t;
                float c[5];
                if (sscanf(line, "%u %f %f %f %f %f", &t, &c[0], &c[1], &c[2], &c[3], &c[4]) == 6 && t < 200000)
                    memcpy(cam[t], c, sizeof c), have[t] = true;
            }
            fclose(cams);
            int eye_room = world_find_room(&world, "CANNY");
            for (uint32_t t = 0; t < first && world.bodies; ++t) {
                int seen[WORLD_MAX_VISIBLE], n = 0;
                if (have[t]) {
                    eye_room = world_locate(&world, eye_room, cam[t]);
                    n = world_visible_rooms(&world, eye_room, cam[t], cam[t][3], cam[t][4], seen, WORLD_MAX_VISIBLE);
                }
                const uint8_t *p = rec + 12 + 6 * t;
                uint32_t bits = (uint32_t)p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3];
                float dt;
                memcpy(&dt, &bits, 4);
                bodies_step(world.bodies, dt, seen, n);
            }
            if (first < 200000 && have[first]) pl.pitch = cam[first][4];
            player_look(&pl, &world);
        }
    }
    // Feedback mode: a campaign row per tick on stdout, held keys (hex mask
    // of up down left right ctrl shift space z x pageup pagedown) and the
    // tick's dt on stdin, as n64/tools/sim_feedback.py drives the native
    // route fixtures.
    if (argc >= 4 && !strcmp(argv[3], "feedback")) {
        campaign_t campaign;
        char gameplay_path[1024];
        snprintf(gameplay_path, sizeof gameplay_path, "%.*sgameplay.bin",
                 (int)(strrchr(argv[1], '/') ? strrchr(argv[1], '/') - argv[1] + 1 : 0), argv[1]);
        int gameplay_size;
        uint8_t *gameplay = read_file(gameplay_path, &gameplay_size);
        if (!campaign_init(&campaign, &world, &pl, 3, gameplay, gameplay_size)) {
            fprintf(stderr, "bad gameplay metadata\n"); return 1;
        }
        // Optional private integration proof: reset and restore actual Temple
        // progress at selected ticks, then require the unchanged route outcome.
        const char *snapshot_ticks=getenv("MR64_SNAPSHOT_TICKS");
        uint32_t checkpoints[32]; int checkpoint_count=0;
        for (const char *p=snapshot_ticks;p && *p && checkpoint_count<32;) {
            char *end;
            checkpoints[checkpoint_count++]=(uint32_t)strtoul(p,&end,10);
            if (end==p) return 2;
            p=*end==',' ? end+1 : end;
        }
        animations_t animations={0};
        {
            char path[1024]; int bytes;
            const char *slash=strrchr(argv[1],'/');
            const int prefix=slash ? (int)(slash-argv[1]+1) : 0;
            snprintf(path,sizeof path,"%.*sanimations.bin",prefix,argv[1]);
            uint8_t *raw=read_file(path,&bytes);
            if (!animations_init(&animations,raw,bytes,bodies.count)) return 2;
            snprintf(path,sizeof path,"%.*sanimprog.bin",prefix,argv[1]);
            raw=read_file(path,&bytes);
            if (!animations_program(&animations,raw,bytes)) return 2;
        }
        poses_t poses;
        poses_bind(&poses,&bodies,&actors,&events,&animations);
        factories_t factories;
        {
            char path[1024]; int bytes;
            const char *slash=strrchr(argv[1],'/');
            const int prefix=slash ? (int)(slash-argv[1]+1) : 0;
            snprintf(path,sizeof path,"%.*sfactories.bin",prefix,argv[1]);
            uint8_t *raw=read_file(path,&bytes);
            if (!factories_init(&factories,raw,bytes,&world,&events,&actors,&animations)) return 2;
            free(raw);
            raw = read_optional_near(argv[1], "throw-actions.bin", &bytes);
            if (raw && !events_throw_actions(&events,raw,bytes,animations.clip_count)) return 2;
            free(raw);
            raw = read_optional_near(argv[1], "clip-actions.bin", &bytes);
            if (!factories_bind_clips(&factories, raw, bytes)) return 2;
        }
        particles_t particles;
        {
            char path[1024]; int bytes;
            const char *slash=strrchr(argv[1],'/');
            const int prefix=slash ? (int)(slash-argv[1]+1) : 0;
            snprintf(path,sizeof path,"%.*sparticles.bin",prefix,argv[1]);
            uint8_t *raw=read_file(path,&bytes);
            if (!particles_init(&particles,raw,bytes,&world,&events)) return 2;
            free(raw);
        }
        bool particle_voices[1024]={0};
        if(particles.continuous)particles_bind_sound(&particles,particle_voice,particle_voices);
        scene_lights_t scene={0};scene_light_frames_t scene_frames={0};
        {
            int light_size=0,message_size=0;uint8_t *light_data=read_optional_near(argv[1],"scene-lights.bin",&light_size);
            uint8_t *message_data=read_optional_near(argv[1],"light-messages.bin",&message_size);
            if((light_data!=NULL)!=(message_data!=NULL) || !events_light_messages(&events,message_data,message_size)){
                fprintf(stderr,"FAIL scene light asset selection\n");return 2;
            }
            if(light_data){
                if(!scene_lights_init(&scene,light_data,(unsigned)light_size,particles.lighting ? (unsigned)particles.capacity : 0,1) ||
                   !scene_lights_bind_bodies(&scene,&scene_frames,&events) || !scene_lights_bind_messages(&scene,&events)){
                    fprintf(stderr,"FAIL scene light binding\n");return 2;
                }
                if(particles.lighting){
                    int key_size=0;uint8_t *keys=read_optional_near(argv[1],"particle-lights.bin",&key_size);
                    const bool good=keys && particles_bind_light_table(&particles,keys,(unsigned)key_size) && particles_bind_light_order(&particles,&scene.order,scene.count);free(keys);
                    if(!good){fprintf(stderr,"FAIL pooled light binding\n");return 2;}
                }
                world.scene_lights=&scene;
                fprintf(stderr,"MR64 scene controllers=%u messages=%u render=legacy\n",scene.count,events.light_message_count);
            }else if(particles.lighting){fprintf(stderr,"FAIL missing scene light assets\n");return 2;}
            free(light_data);free(message_data);
        }
        static const uint16_t key_actions[11] = {ACT_FORWARD, ACT_BACK, ACT_LEFT, ACT_RIGHT, ACT_JUMP,
                                                 ACT_PUNCH, ACT_KICK, ACT_SLIDE_LEFT, ACT_SLIDE_RIGHT,
                                                 ACT_GLANCE_UP, ACT_GLANCE_DOWN};
        setvbuf(stdout, NULL, _IOLBF, 0);
        printf("tick,player_x,player_y,player_z,yaw,pitch,level,room,campaign_index,campaign_enabled,"
               "replay,checkpoint,lives,score,treasure,health,stage_seconds,state,exit_flag,vx,vy,vz,locomotion,deaths,air,level_mode,rope_horizontal,combat_phase,enemies_killed,enemy_total\n");
        float stage = 0;
        uint32_t first_tick=1;
        const char *pak_note=getenv("MR64_PAK_NOTE_IMPORT");
        const char *import_note=pak_note ? pak_note : getenv("MR64_SNAPSHOT_IMPORT");
        if (import_note) {
            // Host-exported notes use their original feedback tick as generation.
            snapshot_state_t state={&world,&events,&actors,&animations,&campaign,&pl,0};
            int size;
            uint8_t *note=read_file(import_note,&size);
            const size_t base=size>=SNAPSHOT_HEADER ? pak_note_be32(note+8) : 0;
            pak_motion_t motion;
            const bool loaded=base>=SNAPSHOT_HEADER && base<=SNAPSHOT_DENSE_LIMIT &&
                size<=SNAPSHOT_MAX && base<=(size_t)size && (pak_note || base==(size_t)size) &&
                stage_save_id(argv[1],&state.asset_id) &&
                pak_read_motion(note,base,(size_t)size-base,&motion) && snapshot_read(&state,note,base,&first_tick);
            if (loaded) pak_apply_motion(&pl,&motion);
            free(note);
            if (!loaded || !first_tick) { fprintf(stderr,"FAIL cold snapshot import\n"); return 2; }
            stage=campaign.seconds;
            fprintf(stderr,"MR64 cold snapshot tick=%u bytes=%d\n",first_tick,size);
        }
        const bool trace_player_pose=getenv("MR64_PLAYER_POSE_TRACE")!=NULL;
#ifndef MR64_PLAYER_OPENING
        if (trace_player_pose) {
            fprintf(stderr,"Player pose tracing requires MR64_PLAYER_OPENING=1 when building the simulator\n");
            return 2;
        }
#endif
        const char *path_room=getenv("MR64_PATH_TRACE_ROOM");
        const int path_room_index=path_room && strlen(path_room)<=sizeof world.rooms[0].name
            ? world_find_room(&world,path_room) : -1;
        const bool trace_view=getenv("MR64_RECOVERY_VIEW_TRACE")!=NULL;
        const bool trace_events = getenv("MR64_EVENT_TRACE") != NULL;
        const bool trace_treasure=getenv("MR64_TREASURE_ENTITIES")!=NULL;
        const bool trace_attachments=getenv("MR64_ATTACHMENT_ENTITIES")!=NULL;
        bool *reported = calloc((size_t)(actors.pickup_count + 1), sizeof(bool));
        for (uint32_t t = first_tick;; ++t) {
            if (trace_player_pose)
                fprintf(stderr,"MR64 player pose tick=%u jump=%.9f walking=%u gait=%u frame=%.9f strike=%u\n",
                        t,pl.jump_pose_seconds,pl.walking,pl.walk_variant,
                        pl.walking || pl.walk_variant>=GAIT_RIGHT_REST ? pl.walk_frame : 0.0f,pl.strike_pose);
            if (trace_view && pl.dizzy_elapsed>0) {
                float yaw,pitch,roll;
                player_view_angles(&pl,&yaw,&pitch,&roll);
                fprintf(stderr,"MR64 displayed recovery %u %d %.7f %.7f %.7f\n",t,pl.view_settling,yaw,pitch,roll);
            }
            if (getenv("MR64_PARTICLE_TRACE")) particles_trace(&particles,t,diagnostic);
            if (getenv("MR64_FACTORY_FRAME_TRACE") && t==1)
                for (int i=0;i<events.object_count;++i) if (events.objects[i].kind==8 && events.objects[i].instance>=0) {
                    const body_t *b=&bodies.list[events.objects[i].instance];
                    fprintf(stderr,"MR64FRAME %08x",events.objects[i].id);
                    for (int k=0;k<9;++k) fprintf(stderr," %.9g",b->now.r[k]/b->scale);
                    for (int k=0;k<3;++k) fprintf(stderr," %.9g",b->now.t[k]);
                    fputc('\n',stderr);
                }
            if (getenv("MR64_CONVEYOR_TRACE") && !strcmp(world.rooms[pl.room].name,"CONVOY"))
                for (int i=0;i<bodies.count;++i) {
                    const body_t *b=&bodies.list[i];
                    if (b->inst->path[0].kind!=PATH_CONVEYOR) continue;
                    const xform_t frame=bodies_model_frame(b,&b->now);
                    fprintf(stderr,"MR64CV %u %d %u %.9g",t,i,b->enabled,b->linear[0]);
                    for (int k=0;k<9;++k) fprintf(stderr," %.9g",frame.r[k]);
                    for (int k=0;k<3;++k) fprintf(stderr," %.9g",frame.t[k]);
                    fputc('\n',stderr);
                }
            if (path_room_index>=0) for (int i=0;i<bodies.count;++i) {
                const body_t *b=&bodies.list[i];
                if (!b->path_moving || b->inst->room!=path_room_index) continue;
                fprintf(stderr,"MR64PATH %u %d %u %d",t,i,b->enabled,b->awake);
                for (int k=0;k<3;++k) fprintf(stderr," %.9g",b->theta[k]);
                for (int k=0;k<9;++k) fprintf(stderr," %.9g",b->now.r[k]);
                for (int k=0;k<3;++k) fprintf(stderr," %.9g",b->now.t[k]);
                fputc('\n',stderr);
            }
            if (getenv("MR64_POSE_TRACE") && (t==601 || t==1201 || t==1251))
                for (int i=0;i<bodies.count;++i) if (bodies.list[i].inst->flags & 0xfcu) {
                    const xform_t *x=&bodies.list[i].now;
                    fprintf(stderr,"MR64POSE %u %d",t,i);
                    for (int k=0;k<9;++k) fprintf(stderr," %.6f",x->r[k]);
                    for (int k=0;k<3;++k) fprintf(stderr," %.6f",x->t[k]);
                    fprintf(stderr,"\n");
                }
            for (int checkpoint=0;checkpoint<checkpoint_count;++checkpoint) if (t==checkpoints[checkpoint]) {
                uint8_t saved[SNAPSHOT_MAX],restored[SNAPSHOT_MAX];
                snapshot_state_t state={&world,&events,&actors,&animations,&campaign,&pl,0x12345678};
                const char *export_note=getenv("MR64_SNAPSHOT_EXPORT");
                if (export_note) {
                    if (checkpoint_count!=1 || !stage_save_id(argv[1],&state.asset_id)) return 2;
                }
                const size_t length=snapshot_write(&state,t,saved,sizeof saved);
                xform_t *saved_frames=malloc((size_t)bodies.count*sizeof(xform_t));
                for (int i=0;i<bodies.count;++i) saved_frames[i]=bodies.list[i].now;
                int draw_count=0;
                for (int i=0;i<actors.count;++i) {
                    const int instance=events.objects[actors.list[i].def->event].instance;
                    draw_count+=bodies.models[bodies.list[instance].inst->model].node_count;
                }
                xform_t *saved_draw=malloc((size_t)draw_count*sizeof(xform_t)); int draw_offset=0;
                for (int i=0;i<actors.count;++i) {
                    const int instance=events.objects[actors.list[i].def->event].instance;
                    poses_draw_nodes(&poses,instance,saved_draw+draw_offset);
                    draw_offset+=bodies.models[bodies.list[instance].inst->model].node_count;
                }
                session_restart(&world,&events,&actors,&animations,&campaign,&pl);
                if (!length || !snapshot_read(&state,saved,length,NULL) ||
                    snapshot_write(&state,t,restored,sizeof restored)!=length || memcmp(saved,restored,length)) {
                    fprintf(stderr,"FAIL progress snapshot tick=%u bytes=%zu\n",t,length); return 2;
                }
                for (int i=0;i<bodies.count;++i) if (memcmp(&saved_frames[i],&bodies.list[i].now,sizeof(xform_t))) {
                    fprintf(stderr,"FAIL progress snapshot transform tick=%u body=%d\n",t,i);
                    const float *before=(const float *)&saved_frames[i],*after=(const float *)&bodies.list[i].now;
                    for (int k=0;k<12;++k) fprintf(stderr,"MR64 snapshot frame %d %.9g %.9g\n",k,before[k],after[k]);
                    return 2;
                }
                draw_offset=0;
                for (int i=0;i<actors.count;++i) {
                    const int instance=events.objects[actors.list[i].def->event].instance;
                    const int count=bodies.models[bodies.list[instance].inst->model].node_count;
                    xform_t draw[count]; poses_draw_nodes(&poses,instance,draw);
                    if (memcmp(draw,saved_draw+draw_offset,(size_t)count*sizeof(xform_t))) {
                        fprintf(stderr,"FAIL progress snapshot draw tick=%u actor=%d\n",t,i); return 2;
                    }
                    draw_offset+=count;
                }
                if (export_note) {
                    if (!length || length>SNAPSHOT_DENSE_LIMIT) {
                        fprintf(stderr,"FAIL Pak export needs %zu bytes, budget %u at tick %u\n",
                                length,(unsigned)SNAPSHOT_DENSE_LIMIT,t);
                        return 2;
                    }
                    FILE *note=fopen(export_note,"wbx");
                    if (!note) return 2;
                    bool written=fwrite(saved,1,length,note)==length;
                    if (fclose(note) || !written) { remove(export_note);return 2; }
                }
                free(saved_draw); free(saved_frames);
                fprintf(stderr,"MR64 snapshot restored tick=%u bytes=%zu score=%d treasure=%d hats=%d\n",
                        t,length,events.points,actors.treasure,campaign.lives);
            }
            // Report only collectible treasure still present in the level.
            // Attached pickups move with their parent and need its current pose.
            for (int k=0;trace_treasure && have_actors && k<actors.pickup_count;++k) {
                const pickup_def_t *item=&actors.pickups[k];
                if (!(item->flags&PICKUP_TREASURE) || actors.taken[k] ||
                    (item->event>=0 && !events.enabled[item->event])) continue;
                float pos[3];
                actors_pickup_position(item,&events,pos);
                printf("ENT,TREASURE,%.4f,%.4f,%.4f,0,0,0,0,1,%.8s,%d,0,0,1\n",
                       pos[0],pos[1],pos[2],world.rooms[item->room].name,k);
            }
            for (int k = 0; trace_events && have_actors && k < actors.pickup_count; ++k) {
                if (!actors.taken[k] || reported[k]) continue;
                reported[k] = true;
                const pickup_def_t *p = &actors.pickups[k];
                float pos[3];
                actors_pickup_position(p,&events,pos);
                fprintf(stderr, "MR64 pickup tick=%u event=%d room=%.8s points=%.0f pos=%.3f,%.3f,%.3f\n",
                        t, p->event, world.rooms[p->room].name, p->points, pos[0], pos[1], pos[2]);
            }
            if (getenv("MR64_DEPTH_TRACE")) for (int i=0;i<actors.count;++i) {
                const actor_t *a=&actors.list[i];
                if (a->alive || a->death_remaining<=0 || !events.enabled[a->def->event]) continue;
                const int instance=events.objects[a->def->event].instance;
                const object_model_t *model=&bodies.models[bodies.list[instance].inst->model];
                xform_t draw[model->node_count]; poses_draw_nodes(&poses,instance,draw);
                poses_trace_draw(&poses,instance,t,draw,diagnostic);
            }
            // Enemies first, as ENT rows (id x y z vx vy vz health active).
            for (int k = 0; have_actors && k < actors.count; ++k) {
                const actor_t *x = &actors.list[k];
                if (!x->generation) continue;
                if (getenv("MR64_FACTORY_TRACE") && (x->death_remaining>0 || x->generation>1 || x->def->kind==ACTOR_MOVABLE || (x->def->flags&ACTOR_TEMPLATE)))
                    fprintf(stderr,"MR64L %u %d %u %d %d %d %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f\n",
                            t,k,x->generation,x->alive,events.enabled[x->def->event],
                            actors_children_enabled(&events,x->def->event),x->death_remaining,x->death_elapsed,
                            x->p[0],x->p[1],x->p[2],x->v[0],x->v[1],x->v[2],x->yaw,x->health,x->pitch,x->pitch_rate,x->yaw_rate);
                bool enabled=true;
                if(have_events) for(int event=x->def->event;event>=0;event=events.objects[event].parent)
                    enabled&=events.enabled[event];
                printf("ENT,%.16s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%d,%.8s,%d:%u,%.6f,%d,%d\n", x->def->name, x->p[0], x->p[1], x->p[2],
                       x->v[0], x->v[1], x->v[2], x->health, x->awake ? 1 : 0, world.rooms[x->room].name,k,x->generation,x->def->health,x->def->kind,enabled);
            }
            // Moving bodies (path objects), named when MR64_ENTITY_NAMES lists their ID.
            for (int m = 0; world.bodies && m < world.bodies->moving_count; ++m) {
                const int b = world.bodies->moving[m];
                const body_t *body = &world.bodies->list[b];
                // Actor roots are already emitted under their IDs. A duplicate
                // anonymous rat can be mistaken for a nearby moving platform
                // by feedback fixtures that identify geometry by its bounds.
                if (!body->path_moving) {
                    bool visible_attachment=false;
                    if (trace_attachments && (body->inst->flags&0xfcu)) {
                        const object_model_t *model=&bodies.models[body->inst->model];
                        const object_node_t *nodes=(const object_node_t *)(bodies.data+model->nodes);
                        for (int n=0;n<model->node_count;++n) visible_attachment|=nodes[n].batch_count>0;
                    }
                    if (!visible_attachment) continue;
                }
                printf("ENT,%s,%.4f,%.4f,%.4f,0,0,0,0,%d,%.8s,body:%d,0,0", body_names[b] ? body_names[b] : "", body->now.t[0],
                       body->now.t[1], body->now.t[2],body->enabled,world.rooms[body->inst->room].name,b);
                if (getenv("MR64_ENTITY_FRAMES")) {
                    printf(",%d",body->enabled);
                    for (int k=0;k<9;++k) printf(",%.9g",body->now.r[k]/fmaxf(body->scale,1e-6f));
                }
                putchar('\n');
            }
            for (int i=0;i<events.object_count && i<4096;++i)
                if (event_names[i] && (events.objects[i].instance<0 ||
                    (!bodies.list[events.objects[i].instance].path_moving &&
                     poses.actor_of[events.objects[i].instance]<0))) {
                    float position[3];events_position(&events,i,position);
                    printf("ENT,%s,%.4f,%.4f,%.4f,0,0,0,0,%d,%.8s\n",event_names[i],position[0],position[1],position[2],events.enabled[i],world.rooms[events.objects[i].room].name);
                }
            if (getenv("MR64_INVENTORY_TRACE")) for (int i=0;i<events.inventory_items;++i)
                fprintf(stderr,"MR64I %u %08x %u\n",t,events.inventory_names[i],events.inventory_counts[i]);
            if (getenv("MR64_ROPE_TRACE")) fprintf(stderr,"MR64H %u %d %.9g %.9g %.9g %.9g\n",
                t,pl.rope,pl.v[0],pl.v[1],pl.v[2],pl.rope_cooldown);
            const char *contact_first=getenv("MR64_CONTACT_FIRST"), *contact_last=getenv("MR64_CONTACT_LAST");
            if (contact_first && contact_last && t>=(unsigned)atoi(contact_first) && t<=(unsigned)atoi(contact_last)) {
                fprintf(stderr,"MR64CONTACT %u %u %d %.9g %.9g %.9g",t,pl.grounded,pl.contact_count,
                        pl.ground_v[0],pl.ground_v[1],pl.ground_v[2]);
                for (int c=0;c<pl.contact_count;++c) {
                    const contact_t *x=&pl.contacts[c];
                    fprintf(stderr," %.9g %.9g %.9g %.9g %.9g %.9g %.9g",x->n[0],x->n[1],x->n[2],
                            x->depth,x->v[0],x->v[1],x->v[2]);
                }
                fputc('\n',stderr);
            }
            if (getenv("MR64_SWIM_ORIENTATION_TRACE"))
                fprintf(stderr,"MR64A %u %.9g %.9g %.9g %.9g %u\n",t,pl.pitch,pl.swim_pitch,pl.yaw_rate,pl.pitch_rate,pl.water_mode);
            if (getenv("MR64_SWIM_ORIENTATION_TRACE")) fprintf(stderr,"MR64V %u %.9g %.9g\n",t,pl.air,pl.health);
            if (world.swim[SWIM_PERIOD]>0 && getenv("MR64_SWIM_TRACE"))
                fprintf(stderr,"MR64W %u %.6f %.6f %.6f %u\n",t,pl.air,pl.swim_clock,pl.pitch_rate,pl.water_mode);
            if (getenv("MR64_BUMPER_TRACE")) for (int i=0;i<events.bumper_count;++i) {
                const int event=events.bumpers[i].event;
                if (events.counter[event]) fprintf(stderr,"MR64BP %u %d %ld %.6f %.6f %.6f %.6f %.6f %.6f\n",
                    t,event,(long)events.counter[event],pl.p[0],pl.p[1],pl.p[2],pl.v[0],pl.v[1],pl.v[2]);
            }
            rope_sample_t attached;
            const bool horizontal = pl.rope >= 0 && world.rope_sample &&
                world.rope_sample(world.rope_ctx, pl.rope, 1, 0, &attached) && !(attached.flags & ROPE_VERTICAL);
            printf("%u,%.6f,%.6f,%.6f,%.6f,%.6f,%s,%.8s,0,1,0,%d,%d,%d,%d,%.4f,%.6f,%d,0,%.6f,%.6f,%.6f,%d,%d,%.6f,0,%d,%u,%lu,%lu\n", t, pl.p[0],
                   pl.p[1], pl.p[2], pl.yaw, pl.pitch, getenv("MR64_LEVEL_NAME") ? getenv("MR64_LEVEL_NAME") : "t1", world.rooms[pl.room].name, have_events && events.checkpoint,
                   campaign.lives,
                   have_events ? events.points : 0,
                   have_actors ? actors.treasure : 0, pl.health, stage, have_events && events.complete ? 4 : campaign.time_limit && campaign_finished(&campaign) ? 6 : 3,
                   pl.v[0], pl.v[1], pl.v[2],
                   PLAYER_LOCOMOTION(&pl), campaign.deaths,pl.air,horizontal,pl.attack_phase,
                   (unsigned long)actors.enemies.killed,(unsigned long)actors.enemies.total);
            char line[64];
            if (!fgets(line, sizeof line, stdin) || !strncmp(line, "STOP", 4) || campaign_finished(&campaign)) break;
            unsigned mask = 0;
            float dt = 0.016f;
            int stick_x, stick_y;
            const int fields = sscanf(line, "%x %f %d %d", &mask, &dt, &stick_x, &stick_y);
            if (fields == 3 || (fields == 4 && (stick_x < -128 || stick_x > 127 ||
                                                stick_y < -128 || stick_y > 127))) {
                fprintf(stderr, "FAIL expected two signed stick bytes after mask and dt\n");
                return 2;
            }
            input_t in = {.dt = dt};
            for (int k = 0; k < 11; ++k) if (mask >> k & 1) in.held |= key_actions[k];
            in.move = (in.held & ACT_FORWARD ? 1.f : 0.f) - (in.held & ACT_BACK ? 1.f : 0.f);
            in.turn = (in.held & ACT_RIGHT ? 1.f : 0.f) - (in.held & ACT_LEFT ? 1.f : 0.f);
            if (fields == 4) input_apply_stick(&in, stick_x, stick_y);
            if (!particles_tick(&particles,&pl,in.dt)) { fprintf(stderr,"FAIL particles\n"); return 2; }
            player_tick(&pl, &world, &in);
            if (have_events) events_tick(&events, in.dt, pl.p);
            if (have_actors) {
                if (getenv("MR64_HIT_TRACE") || getenv("MR64_DEPTH_TRACE")) actors_audit_hits(&actors,t+1,diagnostic);
                actors_tick(&actors, &world, &pl, &events, in.dt);
            }
            campaign_tick(&campaign, &pl, &world, in.dt, actors.treasure, actors.treasure_total);
            poses_step(&poses,in.dt,pl.seen,pl.seen_count);
            if(events.light_failed || (scene.count && (!scene_light_frames_visible(&scene_frames,pl.seen,(unsigned)pl.seen_count) || !scene_lights_tick(&scene,in.dt)))){
                fprintf(stderr,"FAIL scene light update\n");return 2;
            }
            if (!factories_tick(&factories)) { fprintf(stderr,"FAIL factory slot occupied\n"); return 2; }
            stage += dt;
        }
        if (getenv("MR64_FACTORY_TRACE"))
            fprintf(stderr,"MR64 factories produced=%u rejected=%u\n",factories.produced,factories.rejected);
        if (getenv("MR64_DAMAGE_TRACE"))
            fprintf(stderr,"MR64 zones samples=%u health_loss=%.7f\n",events.damage_samples,events.damage_integral);
        if (getenv("MR64_COLLISION_STATS")) for (int model=0;model<bodies.model_count;++model) {
            uint64_t work=0;uint32_t queries=0,candidates=0;
            for (int i=0;i<bodies.count;++i) if (bodies.list[i].inst->model==model) {
                queries+=bodies.list[i].query_requests;candidates+=bodies.list[i].query_candidates;
                work+=(uint64_t)bodies.list[i].query_requests*bodies.list[i].tri_count;
            }
            if (queries) fprintf(stderr,"MR64 collision model=%.8s queries=%u triangles=%llu candidates=%u\n",
                                 bodies.models[model].name,queries,(unsigned long long)work,candidates);
        }
        return 0;
    }
    int last_room = -1;
    for (uint32_t t = first; t < last; ++t) {
        const uint8_t *p = rec + 12 + 6 * t;
        uint32_t bits = (uint32_t)p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3];
        input_t in;
        memcpy(&in.dt, &bits, 4);
        in.held = p[4] << 8 | p[5];
        in.move = (in.held & ACT_FORWARD ? 1.f : 0.f) - (in.held & ACT_BACK ? 1.f : 0.f);
        in.turn = (in.held & ACT_RIGHT ? 1.f : 0.f) - (in.held & ACT_LEFT ? 1.f : 0.f);
        if (driving) autopilot(&route, &pl, &in);
        player_tick(&pl, &world, &in);
        if (have_events) events_tick(&events, in.dt, pl.p);
        if (pl.room != last_room) {
            printf("MR64 room tick=%u %.8s\n", t + 1, world.rooms[pl.room].name);
            last_room = pl.room;
        }
        if (getenv("MR64_SWIM_ORIENTATION_TRACE"))
            fprintf(stderr,"MR64A %u %.9g %.9g %.9g %.9g %u\n",t+1,pl.pitch,pl.swim_pitch,pl.yaw_rate,pl.pitch_rate,pl.water_mode);
        if (getenv("MR64_SWIM_ORIENTATION_TRACE")) fprintf(stderr,"MR64V %u %.9g %.9g\n",t+1,pl.air,pl.health);
        printf("MR64T %u %.4f %.4f %.4f %.4f %d %d %04x\n", t + 1, pl.p[0], pl.p[1], pl.p[2], pl.yaw,
               pl.grounded, pl.contact_count, in.held);
        // MR64_TRACE_BODY=index: that body's origin after each tick.
        if (getenv("MR64_TRACE_BODY") && world.bodies) {
            const body_t *b = &world.bodies->list[atoi(getenv("MR64_TRACE_BODY"))];
            printf("MR64B %u %.4f %.4f %.4f\n", t + 1, b->now.t[0], b->now.t[1], b->now.t[2]);
        }
    }
    if (driving) printf("MR64 waypoint=%u/%u\n", route.next, route.count);
    if (have_events) printf("MR64 events fired=%u points=%d\n", events.fired, events.points);
    return 0;
}
