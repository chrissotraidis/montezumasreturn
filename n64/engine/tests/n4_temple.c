// N4 integration probe: replay controller actions from the host Temple run.
// No player positions or enemy outcomes are supplied by the replay.
#include "../stage_paths.h"
#if defined(MR64_ASSEMBLED) && defined(MR64_LIVE)
#include "../campaign_stage.h"
#include <malloc.h>
#endif
#include <libdragon.h>
#include <math.h>
#include "../actors.h"
#include "../factories.h"
static factories_t factories;
#ifdef MR64_SWIM_PROBE
static uint16_t swim_targets[16];
static int swim_target_count;
static unsigned swim_modes;
static float swim_min_air=1;
#endif
#include "../particles.h"
static particles_t particles;
#include "../scene_light_frames.h"
#include "../harness.h"
static scene_lights_t scene_lights;
static scene_light_frames_t scene_frames;
static bool render_scene_lights;
static uint64_t scene_light_cpu_us;
static uint32_t scene_light_cpu_ticks;
static void prime_scene_lights(const player_t *player){
    if(!render_scene_lights)return;
    if(!scene_light_frames_visible(&scene_frames,player->seen,(unsigned)player->seen_count) || !scene_lights_prime(&scene_lights))harness_done("fail initial room lights");
}
static void step_scene_lights(const player_t *player,events_t *events,float dt){
    if(events->light_failed)harness_done("fail light message dispatch");
    if(!scene_lights.count)return;
    const uint32_t began=(uint32_t)get_ticks_us();
    if(!scene_light_frames_visible(&scene_frames,player->seen,(unsigned)player->seen_count) ||
       !scene_lights_tick(&scene_lights,dt))harness_done("fail scene light update");
    scene_light_cpu_us+=(uint32_t)get_ticks_us()-began;
    ++scene_light_cpu_ticks;
}
#include "../camera.h"
#include "../campaign.h"
#include "../input.h"
#include "../input_n64.h"
#include "../level.h"
#include "../objects.h"
#include "../hud.h"
#if defined(MR64_FRONTEND) || defined(MR64_HUD_ROUTE) || defined(MR64_DRAGONFLY_HUD) || defined(MR64_CIRCUS_FINISH) || defined(MR64_CIRCUS_ALTERNATE)
#include "../frontend.h"
#endif
#ifdef MR64_FRONTEND
static frontend_t frontend;
#ifdef MR64_ASSEMBLED
static joypad_buttons_t stage_last_buttons;
static bool stage_interface_ready;
static bool initial_player_pending=true;
_Static_assert((int)STAGE_COUNT==CAMPAIGN_MAP_STAGES,"snapshot stage count must match the campaign map");
static void restore_map_progress(const campaign_map_t *map) {
    if (map->unlocked>frontend.unlocked) frontend.unlocked=(menu_stage_t)map->unlocked;
    frontend.bonus_access|=map->bonus_access;
    frontend.perfect_bonuses|=map->perfect_bonuses;
    for (unsigned i=0;i<STAGE_COUNT;++i)
        if (map->best_bonus_percent[i]>frontend.best_bonus_percent[i])
            frontend.best_bonus_percent[i]=map->best_bonus_percent[i];
    if ((map->boss_access&(1u<<STAGE_HALLS)) && !map->boss[STAGE_HALLS].treasure) frontend.halls_cleared=true;
    for (unsigned i=0;i<STAGE_COUNT;++i)
        if ((map->boss_access&(1u<<i)) && (map->boss[i].treasure>frontend.boss[i].treasure ||
            (map->boss[i].treasure==frontend.boss[i].treasure && map->boss[i].score==frontend.boss[i].score &&
             map->boss[i].seconds==frontend.boss[i].seconds && map->boss[i].total==frontend.boss[i].total &&
             !frontend.boss[i].enemies.known && map->boss[i].enemies.known)))
            frontend.boss[i]=map->boss[i];
    if (map->unlocked || map->bonus_access || map->score) frontend.map_score=map->score;
}
static void apply_boss_checkpoint(events_t *events,actors_t *actors,campaign_t *campaign) {
    const boss_checkpoint_t *saved=&frontend.boss[frontend.stage];
    events->points=saved->score;
    actors->enemies=saved->enemies;
    if (!saved->treasure) actors->enemies=(enemy_counts_t){.known=true};
    actors->treasure=saved->treasure;
    actors->treasure_total=saved->total;
    campaign->map.unlocked=frontend.unlocked;
    campaign->map.boss_access=1u<<frontend.stage;
    campaign->map.active_boss=frontend.stage+1;
    campaign->map.enemy_stats=true;
    campaign->map.boss[frontend.stage]=*saved;
    campaign->seconds=(float)saved->seconds;
    campaign->lives=1;
}
static menu_action_t stage_entry;
#ifdef MR64_LIVE
#include "../finale.h"
static uint8_t *ending_state;
static size_t ending_bytes;
static bool ending_requested;
static unsigned ending_frames;
static float ending_audio_position;
static void ending_picture(void *ctx,int frame,float seconds,fmv_control_t *control) {
    (void)ctx;
    if (!finale_sync_audio(control,seconds,&ending_audio_position)) harness_done("fail campaign ending audio");
#if defined(MR64_FINALE_RETURN_PROBE) || defined(MR64_CHAIN_ENDING)
    if (frame!=(int)ending_frames) harness_done("fail campaign ending frame order");
    if (frame==1529) {
        debugf("MR64 campaign final audio position=%.3f playing=%d\n",ending_audio_position,mixer_ch_playing(0));
        if (seconds<101.f || ending_audio_position<101.8f || mixer_ch_playing(0))
            harness_done("fail campaign ending final picture or audio");
    }
#endif
    ++ending_frames;
    if (!(frame%150) || frame==1529) debugf("MR64 campaign ending frame=%d seconds=%.3f audio=%.3f\n",frame,seconds,ending_audio_position);
}
#endif
static const char *next_stage;
#endif
static surface_t menu_scene_history;
#endif
static surface_t *previous_frame;
#include "../session.h"
#include "../music.h"
#include "../effects.h"
#include "../pak.h"
#include "../render_clock.h"
#ifdef MR64_AV
#include "../av_capture.h"
#endif
#ifdef MR64_PROFILE
#include "../profile.h"
#define TIMED(section, call) do { const uint32_t began=(uint32_t)get_ticks_us(); call; \
    profile_step(section,(uint32_t)get_ticks_us()-began,replay.next); } while (0)
#else
#define TIMED(section, call) do { call; } while (0)
#endif
#ifdef MR64_COLD_PAK_PROBE
#include "cold_pak_probe.h"
#endif
#ifdef MR64_PAK_FS_PROBE
#include "pak_fs_probe.h"
#endif
#ifdef MR64_PAK_SENTINEL
#include "pak_sentinel.h"
#endif

#ifndef MR64_LIVE
#ifdef MR64_PROFILE
// Retain every state row, then transmit after timing/audio have stopped.
// ISViewer output and framebuffer dumps otherwise perturb the measured run.
typedef struct {
    float p[3], yaw, pitch, health, stage;
    int points;
    uint16_t room;
    uint8_t state, checkpoint, treasure, lives, deaths;
} trace_row_t;
static uint32_t trace_count, trace_capacity;
static void trace_print(const world_t *w,uint32_t tick,const trace_row_t *r) {
    debugf("MR64C %lu %.6f %.6f %.6f %.6f %.6f %.8s %d %d %d %.4f %d %.6f %d %d\n",
           (unsigned long)tick,r->p[0],r->p[1],r->p[2],r->yaw,r->pitch,w->rooms[r->room].name,
           r->points,r->state,r->checkpoint,r->health,r->treasure,r->stage,r->lives,r->deaths);
}
#ifndef MR64_STREAM_TRACE
static trace_row_t *trace_rows;
static void trace_dump(const world_t *w) {
    for (uint32_t i=0;i<trace_count;++i) trace_print(w,i+1,&trace_rows[i]);
}
#endif
#endif
#if defined(MR64_RING_PROBE) || defined(MR64_MONKEY_SOCKET) || defined(MR64_CIRCUS_WEST_KEY) || defined(MR64_WATER_BUBBLES)
static uint32_t inventory_stock(const events_t *events,uint32_t name) {
    for (int i=0;i<events->inventory_items;++i)
        if (events->inventory_names[i]==name) return events->inventory_counts[i];
    return 0;
}
#endif
static void trace(uint32_t tick, float stage, const player_t *p, const world_t *w,
                  const events_t *e, const actors_t *a, const campaign_t *c) {
#ifdef MR64_PROFILE
    (void)w;
    if (trace_count>=trace_capacity || tick!=trace_count+1) harness_done("fail profile trace capacity/order");
    const trace_row_t row={.p={p->p[0],p->p[1],p->p[2]},.yaw=p->yaw,.pitch=p->pitch,
        .health=p->health,.stage=stage,.room=p->room,.points=e->points,.state=e->complete ? 4 : c->time_limit && campaign_finished(c) ? 6 : 3,
        .checkpoint=e->checkpoint,.treasure=a->treasure,.lives=c->lives,.deaths=c->deaths};
#ifdef MR64_STREAM_TRACE
    trace_print(w,++trace_count,&row);
#else
    trace_rows[trace_count++]=row;
#endif
#else
    debugf("MR64C %lu %.6f %.6f %.6f %.6f %.6f %.8s %d %d %d %.4f %d %.6f %d %d\n",
           (unsigned long)tick, p->p[0], p->p[1], p->p[2], p->yaw, p->pitch,
           w->rooms[p->room].name, e->points, e->complete ? 4 : c->time_limit && campaign_finished(c) ? 6 : 3,
           e->checkpoint, p->health, a->treasure, stage, c->lives, c->deaths);
    if (w->swim[SWIM_PERIOD]>0)
        debugf("MR64W %lu %.6f %.6f %.6f %u\n",(unsigned long)tick,p->air,p->swim_clock,p->pitch_rate,p->water_mode);
#ifdef MR64_SWIM_PROBE
    if (w->swim[SWIM_TURN_MAX]>0) {
        debugf("MR64A %lu %.9g %.9g %.9g %.9g %u\n",(unsigned long)tick,
               p->pitch,p->swim_pitch,p->yaw_rate,p->pitch_rate,p->water_mode);
        debugf("MR64V %lu %.9g %.9g\n",(unsigned long)tick,p->air,p->health);
    }
    swim_modes|=1u<<p->water_mode;
    if (p->air<swim_min_air) swim_min_air=p->air;
    for (int i=0;i<swim_target_count;++i) {
        const int index=swim_targets[i];float position[3];events_position(e,index,position);
        debugf("MR64Z %lu %08lx %u %.6f %.6f %.6f\n",(unsigned long)tick,
            (unsigned long)e->objects[index].id,e->enabled[index],position[0],position[1],position[2]);
    }
#endif
#ifdef MR64_ROPE_PROBE
    debugf("MR64H %lu %d %.9g %.9g %.9g %.9g\n",(unsigned long)tick,p->rope,p->v[0],p->v[1],p->v[2],p->rope_cooldown);
#endif
#ifdef MR64_CONVEYOR_PROBE
    if (!strcmp(w->rooms[p->room].name,"CONVOY")) for (int i=0;i<w->bodies->count;++i) {
        const body_t *b=&w->bodies->list[i];
        if (b->inst->path[0].kind!=PATH_CONVEYOR) continue;
        const xform_t frame=bodies_model_frame(b,&b->now);
        debugf("MR64CV %lu %d %u %.9g",(unsigned long)tick,i,b->enabled,b->linear[0]);
        for (int k=0;k<9;++k) debugf(" %.9g",frame.r[k]);
        for (int k=0;k<3;++k) debugf(" %.9g",frame.t[k]);
        debugf("\n");
    }
#endif
#ifdef MR64_MODEL_FACE_PROBE
    for (int i=0;i<w->bodies->count;++i) {
        const body_t *b=&w->bodies->list[i];
        if (!b->path_moving || !b->inst->path_count || b->theta[0]==0 ||
            strcmp(w->rooms[b->inst->room].name,"BOOJUMP")) continue;
        debugf("MR64PATH %lu %d %u %d",(unsigned long)tick,i,b->enabled,b->awake);
        for (int k=0;k<3;++k) debugf(" %.6f",b->theta[k]);
        for (int k=0;k<9;++k) debugf(" %.6f",b->now.r[k]);
        for (int k=0;k<3;++k) debugf(" %.6f",b->now.t[k]);
        debugf("\n");
    }
#endif
#ifdef MR64_GUARD_PROBE
    for (int i=0;i<a->count;++i) {
        const actor_t *x=&a->list[i];
        if (strcmp(x->def->name,"SKG_GUARD")) continue;
        debugf("MR64GUARD %lu %.6f %.6f %.6f %.6f %u %u\n",(unsigned long)tick,
               x->p[0],x->p[1],x->p[2],x->health,x->awake,x->alive);
    }
#endif
#if defined(MR64_INVENTORY_PROBE) || defined(MR64_GUARD_PROBE) || defined(MR64_WRAPPED_BUMPER_PROBE) || defined(MR64_WATER_WHEEL_PROBE) || defined(MR64_APPEARANCE_PROBE)
    for (int i=0;i<e->inventory_items;++i)
        debugf("MR64I %lu %08lx %lu\n",(unsigned long)tick,(unsigned long)e->inventory_names[i],(unsigned long)e->inventory_counts[i]);
#endif
#ifdef MR64_INVENTORY_PROBE
    for (int i=0;i<e->inventory_gates;++i) {
        const int event=e->inventory_gate[i].event;
#ifdef MR64_RING_PROBE
        if (!e->inside[event]) continue;
#endif
        debugf("MR64G %lu %u %u\n",(unsigned long)tick,event,e->inside[event]);
        if (!e->inside[event]) continue;
        const event_object_t *gate=&e->objects[event];
        for (int list=0;list<gate->lists[EV_ENTER][1];++list) {
            const event_action_t *action=&e->actions[gate->lists[EV_ENTER][0]+list];
            for (int target=0;target<action->target_count;++target) {
                const int index=e->targets[action->first_target+target];float position[3];events_position(e,index,position);
                debugf("MR64J %lu %08lx %u %.6f %.6f %.6f\n",(unsigned long)tick,
                    (unsigned long)e->objects[index].id,e->enabled[index],position[0],position[1],position[2]);
            }
        }
    }
#endif
#ifdef MR64_RING_PROBE
    if (!strcmp(w->rooms[p->room].name,"MAZER")) for (int i=0;i<e->object_count;++i) {
        const event_object_t *object=&e->objects[i];
        if (!object->id || object->instance<0 || object->room<0 ||
            strcmp(w->rooms[object->room].name,"MAZER")) continue;
        float position[3];events_position(e,i,position);
        debugf("MR64R %lu %08lx %u %.6f %.6f %.6f\n",(unsigned long)tick,
               (unsigned long)object->id,e->enabled[i],position[0],position[1],position[2]);
    }
#endif
#ifdef MR64_BUMPER_PROBE
    for (int i=0;i<e->bumper_count;++i) {
        const int event=e->bumpers[i].event;
        if (e->counter[event]) debugf("MR64BP %lu %d %ld %.6f %.6f %.6f %.6f %.6f %.6f\n",
            (unsigned long)tick,event,(long)e->counter[event],p->p[0],p->p[1],p->p[2],p->v[0],p->v[1],p->v[2]);
    }
#endif
#endif
}
#endif

#ifdef MR64_FRONTEND
static void retain_menu_scene(void) {
    if(previous_frame && previous_frame!=&menu_scene_history){
        if(!menu_scene_history.buffer)menu_scene_history=surface_alloc(FMT_RGBA16,320,240);
        assertf(menu_scene_history.buffer,"frontend: scene history allocation");
        rdpq_attach(&menu_scene_history,NULL);rdpq_set_mode_copy(false);
        rdpq_tex_blit(previous_frame,0,0,NULL);rdpq_detach_wait();
        previous_frame=&menu_scene_history;
    }
}
#endif

#ifdef MR64_PLAYER_OPENING
#include "../player_opening.h"
#endif

static uint32_t draw(level_t *level, objects_t *objects, const player_t *p, T3DViewport *viewport,
                     const events_t *events, const actors_t *actors, const campaign_t *campaign,
                     bool paused, bool live) {
    const uint32_t start = (uint32_t)get_ticks_us();
    music_pump();
#ifdef MR64_FRONTEND
    if(live && frontend_blocked(&frontend)){
        // Preserve the last 3D frame before menus reuse the display buffers.
        // The original renderer retains uncovered pixels; neither menu pixels
        // nor a new black clear should replace that scene history on resume.
        retain_menu_scene();
        surface_t *menu_fb=display_get();rdpq_attach(menu_fb,NULL);
        if(frontend_over_scene(frontend.screen)){
            if(menu_scene_history.buffer && (frontend.screen==MENU_COMPLETE || frontend.screen==MENU_GAME_OVER)){
                // Frame the room below the gameplay HUD so no clipped hearts
                // or treasure digits peek out around the results tablet.
                rdpq_set_mode_standard();
                rdpq_tex_blit(&menu_scene_history,0,0,&(rdpq_blitparms_t){
                    .s0=32,.t0=48,.width=256,.height=192,.scale_x=1.25f,.scale_y=1.25f
                });
            }else if(menu_scene_history.buffer){
                rdpq_set_mode_copy(false);
                rdpq_tex_blit(&menu_scene_history,0,0,NULL);
            }else rdpq_clear(RGBA32(0,0,0,255));
        }
        frontend_draw(&frontend,events->points,campaign->lives,actors->treasure,actors->treasure_total,
                      (unsigned)campaign->seconds,events->checkpoint);
#if defined(MR64_LIVE_FINISH_PROBE) && !defined(MR64_ASSEMBLED)
        if(retain_results){
            rdpq_detach_wait();
            earned_results=surface_alloc(FMT_RGBA16,320,240);
            if(!earned_results.buffer)harness_done("fail results framebuffer allocation");
            memcpy(earned_results.buffer,menu_fb->buffer,240*menu_fb->stride);
            earned_frame=harness_frame_number();
            retain_results=false;
            harness_frame(NULL);display_show(menu_fb);
            return (uint32_t)get_ticks_us()-start;
        }
#endif
        const bool dumping=harness_wants_dump();
        if(dumping){rdpq_detach_wait();harness_frame(menu_fb);display_show(menu_fb);}
        else {harness_frame(NULL);rdpq_detach_show();}
        return (uint32_t)get_ticks_us()-start;
    }
#endif
    level_resident(level,p->room);
    float eye[3];
    player_eye(p, eye);
    camera_t cam = {.x=eye[0],.y=eye[1],.z=eye[2]};
    player_view_angles(p,&cam.yaw,&cam.pitch,&cam.roll);
#ifdef MR64_CONTROL_PROBE
    if (!paused && (harness_frame_number()==251 || harness_frame_number()==252))
        harness_dump_at(harness_frame_number());
    if (harness_wants_dump())
        debugf("MR64 control_view frame=%lu eye=%.9f,%.9f,%.9f yaw=%.9f pitch=%.9f room=%.8s paused=%d\n",
            (unsigned long)harness_frame_number(),cam.x,cam.y,cam.z,cam.yaw,cam.pitch,
            level->world.rooms[p->room].name,paused);
#endif
    float forward[3];camera_apply(viewport,&cam,forward);
    objects_begin_frame(objects);
    objects_set_view(objects, eye, forward);
#ifdef MR64_PROFILE
    uint32_t section_start=(uint32_t)get_ticks_us();
#endif
    surface_t *fb = display_get();
#ifdef MR64_PROFILE
    profile_step(PROF_DISPLAY,(uint32_t)get_ticks_us()-section_start,0);
    section_start=(uint32_t)get_ticks_us();
#endif
    rdpq_attach(fb, display_get_zbuf());
    if (previous_frame && previous_frame!=fb) {
        rdpq_set_mode_copy(false);
        rdpq_tex_blit(previous_frame,0,0,NULL);
    } else if (!previous_frame) rdpq_clear(RGBA32(0,0,0,255));
    previous_frame=fb;
    t3d_frame_start();
    t3d_viewport_attach(viewport);
    level_begin_frame(level,viewport,eye);
    // Preserve the original framebuffer history; clear depth every draw.
    render_clear_depth();
    t3d_light_set_ambient((uint8_t[4]){255, 255, 255, 255});
    t3d_light_set_count(0);
    rdpq_mode_filter(FILTER_BILINEAR);
    int rooms[WORLD_MAX_RENDER_ROOMS];
    const int eye_room=world_locate(&level->world,p->room,eye);
    const float render_pitch=fmaxf(-1.5697f,fminf(1.5697f,cam.pitch));
    int room_count=world_render_rooms(&level->world,eye_room,eye,cam.yaw,render_pitch,cam.roll,
                                      rooms,WORLD_MAX_RENDER_ROOMS);
    if (room_count<0) harness_done("fail render room capacity");
    bool own=false;
    for (int i=0;i<room_count;++i) own|=rooms[i]==p->room;
    if (!own && room_count<WORLD_MAX_RENDER_ROOMS) rooms[room_count++]=p->room;
    // Rendering through distant portals must not activate simulation there.
    for (int i=0;i<room_count;++i) {
        const int room=rooms[i];
        // Mesh bounds do not include actors, attached parts or particles.
        bool draw_mesh=room==p->room || level_room_in_view(level,room,viewport);
#ifdef MR64_AC_PACING
        if (room<0 || room>=WORLD_MAX_RENDER_ROOMS) harness_done("fail pacing room index");
        const uint32_t submit_start=(uint32_t)get_ticks_us();
#endif
        if (draw_mesh) level_draw_room(level,room);
#ifdef MR64_AC_PACING
        const uint32_t objects_start=(uint32_t)get_ticks_us();
#endif
        objects_draw_room(objects,level,room);
#ifdef MR64_AC_PACING
        if (ac_used>ac_warm) {
            ac_room_cost[room].objects_us+=(uint32_t)get_ticks_us()-objects_start;
            ac_room_cost[room].mesh_us+=objects_start-submit_start;
            ac_room_cost[room].visits++;
            ac_room_cost[room].meshes+=draw_mesh;
        }
#endif
    }
#if defined(MR64_PLAYER_OPENING) && !defined(MR64_PLAYER_VIEW_HIDDEN)
#ifdef MR64_PLAYER_VIEW_REFERENCE
    player_opening_draw(p, level, campaign->seconds, objects->frame, NULL);
#else
    player_opening_draw(p, level, campaign->seconds, objects->frame, viewport);
#endif
#endif
#ifdef MR64_PROFILE
    profile_step(PROF_SCENE,(uint32_t)get_ticks_us()-section_start,0);
    section_start=(uint32_t)get_ticks_us();
#endif
    hud_draw(p, events, actors, campaign, level->world.rooms[p->room].name, paused, live);
#ifdef MR64_PROFILE
    profile_step(PROF_HUD,(uint32_t)get_ticks_us()-section_start,0);
    section_start=(uint32_t)get_ticks_us();
#endif
    music_pump();
#ifdef MR64_PROFILE
    profile_step(PROF_AUDIO_DRAW,(uint32_t)get_ticks_us()-section_start,0);
    section_start=(uint32_t)get_ticks_us();
#ifdef MR64_PIPELINED_PROFILE
    // Match production overlap. Only the four retained framebuffers need
    // a CPU wait; every other completion is timed by the RDP callback.
    level_end_frame(level);
    const bool capture=av_frame_pending();
    profile_present(fb,capture);
    const uint32_t elapsed=(uint32_t)get_ticks_us()-start;
    if (capture) av_frame(fb);
    harness_frame(NULL);
    return elapsed;
#else
    // Serialized diagnostic bounds the queued RSP/RDP completion latency.
    rdpq_detach_wait();
    level_end_frame(level);
    profile_step(PROF_FENCE,(uint32_t)get_ticks_us()-section_start,0);
    const uint32_t elapsed=(uint32_t)get_ticks_us()-start;
#ifdef MR64_AV
    av_frame(fb);
#endif
    harness_frame(NULL);
    display_show(fb);
    return elapsed;
#endif
#else
#ifdef MR64_PLAYER_VIEW_PROBE
    rdpq_detach_wait();
    level_end_frame(level);
    const uint32_t *pixels = fb->buffer;
    uint32_t hash = 2166136261u;
    for (size_t i = 0; i < (size_t)fb->height * fb->stride / sizeof(*pixels); ++i)
        hash = (hash ^ pixels[i]) * 16777619u;
    debugf("MR64 player_view frame=%lu stage=%.6f room=%.8s attack=%u pose=%u hash=%08lx jump=%.6f kind=%u walking=%u stride=%.6f shuffle=%u\n",
           (unsigned long)harness_frame_number(), campaign->seconds, level->world.rooms[p->room].name,
           p->attack_phase, p->strike_pose, (unsigned long)hash, p->jump_pose_seconds,p->attack_kind,p->walking,p->walk_frame,p->walk_variant);
#ifdef MR64_SHORT_FRAME_ROWS
    const unsigned frame=harness_frame_number();
    if (frame==558 || frame==562 || frame==566 || frame==570 ||
        frame==596 || frame==600 || frame==606 ||
        frame==785 || frame==790 || frame==792 || frame==800 ||
        frame==835 || frame==872 || frame==905 || frame==940 ||
        frame==851 || frame==883 || frame==915 || frame==949) harness_dump_saved(fb,frame);
#endif
    harness_frame(NULL);
    display_show(fb);
    return (uint32_t)get_ticks_us() - start;
#endif
    const bool dumping = harness_wants_dump();
    if (dumping) rdpq_detach_wait();
    level_end_frame(level);
    // Exclude ISViewer framebuffer transmission from the frame measurement.
    const uint32_t elapsed = (uint32_t)get_ticks_us() - start;
    if (dumping) {
        harness_frame(fb);
        display_show(fb);
    } else {
        harness_frame(NULL);
        rdpq_detach_show();
    }
    return elapsed;
#endif
}

#ifdef MR64_IDLE_FEET_PROBE
static void check_idle_feet(const player_t *player,uint32_t ticks) {
    debugf("MR64 feet ticks=%lu pos=%.6f,%.6f,%.6f yaw=%.6f pitch=%.6f foot=%u frame=%.6f\n",
           (unsigned long)ticks,player->p[0],player->p[1],player->p[2],player->yaw,player->pitch,
           player->walk_variant,player->walk_frame);
    if (player->pitch>=0 || player->walking || player->walk_variant<GAIT_RIGHT_REST)
        harness_done("fail stationary foot pose");
}
#endif
#ifdef MR64_LIVE_IDLE_PROBE
#ifndef MR64_IDLE_WARM_TICKS
#define MR64_IDLE_WARM_TICKS 1000u
#define MR64_IDLE_MEASURE_TICKS 1000u
#define MR64_IDLE_LABEL "idle"
#endif
_Static_assert(MR64_IDLE_WARM_TICKS%2==0 && MR64_IDLE_MEASURE_TICKS%2==0,
               "live measurement boundaries must cover whole rendered frames");
#endif
#ifdef MR64_LIVE
#ifdef MR64_FRONTEND
static void finish_menu(const events_t *events, const campaign_t *campaign, const player_t *player,
                        const actors_t *actors) {
    if (frontend.screen!=MENU_PLAY) return;
#ifdef MR64_ASSEMBLED
    if (events->complete && frontend.stage==STAGE_HALLS && !frontend.in_bonus) ending_requested=true;
#endif
    frontend_finish(&frontend,events->complete || campaign->bonus_perfect,
                    campaign->time_limit!=0,player->health,campaign->lives);
#ifdef MR64_ASSEMBLED
    if (frontend.in_bonus) frontend_bonus_result(&frontend,actors->treasure,actors->treasure_total);
    if (events->complete && !campaign->time_limit)
        frontend_earned_exit(&frontend,events->points,actors->treasure,actors->treasure_total);
#endif
}
#endif
#ifndef MR64_ASSEMBLED
__attribute__((noreturn))
#endif
static void live_loop(level_t *level, objects_t *objects, player_t *player, events_t *events,
                      actors_t *actors, campaign_t *campaign, T3DViewport *viewport,
                      snapshot_state_t *save_state) {
#ifdef MR64_ASSEMBLED
    #ifdef MR64_LIVE_FINISH_PROBE
    const bool cat=!strcmp(stage_rom_root(),"rom:/rec/");
#endif
#else
    joypad_init();
#endif
    uint32_t due = (uint32_t)get_ticks_us(), window = due, ticks = 0, drawn = 0;
    render_clock_t draw_clock={0};
    uint16_t last_held = 0;
    joypad_buttons_t last_buttons = {};
#ifdef MR64_ASSEMBLED
    last_buttons=stage_last_buttons;
#endif
    bool paused = false;
#ifdef MR64_FRONTEND
#ifdef MR64_ASSEMBLED
    if (!stage_interface_ready) {
        frontend_init(&frontend);
        const int boss_file=dfs_open("/t1x/saveid.bin");
        frontend.boss_layouts=boss_file>=0;
        if (boss_file>=0) dfs_close(boss_file);
        frontend_art_init();
        stage_interface_ready=true;
    } else if (ending_state) {
        if (!snapshot_read(save_state,ending_state,ending_bytes,NULL)) harness_done("fail Halls results restore");
        free(ending_state); ending_state=NULL;
        hud_reset_feedback();effects_loaded(player,actors,campaign);
        debugf("MR64 campaign ending results score=%d treasure=%d hats=%d\n",events->points,actors->treasure,campaign->lives);
    } else if (stage_entry==MENU_RETURN_MAP) {
        frontend.in_bonus=false;frontend.in_boss=false;
        frontend.selected=frontend.stage;
        frontend.screen=MENU_STAGE_MAP;
        frontend.wait_neutral=true;
        frontend.notice=NULL;
        hud_reset_feedback();
    } else if (stage_entry==MENU_ENTER_STAGE || stage_entry==MENU_ENTER_BONUS || stage_entry==MENU_ENTER_BOSS) {
        frontend.in_bonus=stage_entry==MENU_ENTER_BONUS;
        frontend.stage=(menu_stage_t)frontend.selected;
        frontend.in_boss=stage_entry==MENU_ENTER_BOSS;
        if (frontend.in_boss) apply_boss_checkpoint(events,actors,campaign);
        frontend.earned_map=frontend.in_bonus;
        frontend.notice=NULL;
        frontend.screen=MENU_PLAY;
        hud_reset_feedback();
    } else if (stage_entry==MENU_LOAD_OTHER_STAGE || stage_entry==MENU_LOAD_BOSS) {
        uint32_t generation=0;
        music_io_hold(true);
        const pak_result_t result=pak_load(save_state,&generation);
        if (result==PAK_OK) {
            hud_reset_feedback();
            music_reset();effects_loaded(player,actors,campaign);music_room(player->room);
        }
        music_io_hold(false);
        frontend_stage_load_result(&frontend,result==PAK_OK,pak_message(result,false));
        if (result==PAK_OK) {
            frontend.in_boss=stage_entry==MENU_LOAD_BOSS;
            frontend.in_bonus=false;
            restore_map_progress(&campaign->map);
        }
        if (result!=PAK_OK) {
            // The original title still owns the selector and its failure notice.
            // Rebuild that stage before accepting Back, retry or a new game.
            next_stage=frontend.in_boss ? frontend_boss_directory(frontend.stage) : frontend_stage_directory(frontend.stage);
            stage_entry=MENU_NONE;
            return;
        }
        debugf("MR64 title restored %s generation=%lu stage=%.6f\n",stage_rom_root(),(unsigned long)generation,campaign->seconds);
    }
    stage_entry=MENU_NONE;
    paused=frontend_blocked(&frontend);
#else
    frontend_init(&frontend);frontend_art_init();paused=true;
#endif
    // An assembled handoff already consumed the confirmation in the old stage.
    // The next sample belongs to play, including movement and newly pressed attacks.
    bool entering_play=paused;
    uint16_t held_menu_actions=(last_buttons.a ? ACT_JUMP : 0)|(last_buttons.b ? ACT_KICK : 0);
#ifdef MR64_LIVE_FINISH_PROBE
#ifdef MR64_ASSEMBLED
    if (frontend.stage==STAGE_TEMPLE)
#endif
        live_finish_open();
#endif
#ifdef MR64_FEEDBACK_PROBE
    float feedback_paused_at=0;
#endif
#ifdef MR64_FRONTEND_PROBE
    unsigned menu_seen=0,menu_saves=0,menu_loads=0;
    float menu_saved_stage=0,menu_saved_position[3]={0};
    harness_dump_at(0);
#endif
#endif
#ifdef MR64_LIVE_IDLE_PROBE
    uint32_t idle_start=0,idle_frames=0;
    bool idle_room_ok=true;
#endif
#ifdef MR64_CONTROL_PROBE
    float paused_stage = 0;
    float paused_position[3] = {};
    const uint32_t probe_start = due;
#if defined(MR64_PAK_CONTROL_PROBE) && !defined(MR64_PAK_MISSING_PROBE)
    float pak_saved_stage=0;
#endif
#endif
#ifdef MR64_MUSIC_PROBE
    static int16_t recording[4 * 32000 * 2];
    uint32_t probe_ticks = 500, capture_ms = 0;
    const int config = dfs_open("music-probe.bin");
    if (config >= 0) {
        struct { char magic[8]; uint32_t ticks, start_ms; } settings;
        if (dfs_read(&settings, sizeof settings, 1, config) != sizeof settings ||
            memcmp(settings.magic, "MR64MP01", 8) || !settings.ticks || settings.ticks > 30000)
            harness_done("fail music probe settings");
        dfs_close(config);
        probe_ticks = settings.ticks; capture_ms = settings.start_ms;
        debugf("MR64 music probe synthetic_settings=1 ticks=%lu capture_ms=%lu\n",
               (unsigned long)probe_ticks, (unsigned long)capture_ms);
    }
    music_capture_at(recording, 4 * 32000, (uint64_t)capture_ms * audio_get_frequency() / 1000);
#ifdef MR64_EFFECTS_PROBE
    music_reset();
    uint32_t role = 0;
    const int effect_config = dfs_open("effects-probe.bin");
    if (effect_config >= 0) {
        if (dfs_read(&role, sizeof role, 1, effect_config) != sizeof role)
            harness_done("fail effects probe settings");
        dfs_close(effect_config);
    }
    if (!effects_probe((int)role)) harness_done("fail synthetic effect cue");
    debugf("MR64 effects probe synthetic=1 role=%lu\n",(unsigned long)role);
#endif
#elif defined(MR64_CONTROL_PROBE)
    harness_dump_at(0);
#endif
    for (;;) {
        music_pump();
        const uint32_t now = (uint32_t)get_ticks_us();
        if ((int32_t)(now - due) < 0) { wait_ticks(TICKS_FROM_US(due - now)); continue; }
        due += 16000;
        float tick_dt = .016f;
#ifdef MR64_CATCHUP
        // Like the original's variable timestep: when a whole further tick
        // is already overdue during play, simulate both 16 ms ticks as one
        // 32 ms tick. Every step keeps its 10 substeps, so this costs about
        // one tick and keeps game speed real-time in slow rooms.
        bool merged = false;
        if ((int32_t)(now - due) >= 0 && frontend.screen == MENU_PLAY && !paused
#ifdef MR64_AC_PACING
            && ac_used >= ac_warm && !(ac_used & 1) && ac_used + 2 <= ac_count
#endif
            ) { due += 16000; tick_dt = .032f; merged = true; }
#endif
        // Do not turn a debugger/framebuffer capture stall into a physics burst.
        if ((int32_t)(now - due) > 100000) due = now + 16000;
        input_t input;
        joypad_poll();
        joypad_inputs_t pad = joypad_get_inputs(JOYPAD_PORT_1);
#ifdef MR64_LIVE_IDLE_PROBE
        if (pad.btn.raw || pad.stick_x || pad.stick_y)
            harness_done("fail idle probe received controller input");
#ifdef MR64_IDLE_FEET_PROBE
        if (ticks>=760) pad.btn.c_down=1;
        if (ticks>=840 && ticks<865) pad.stick_y=80;
        if (ticks>=920 && ticks<945) pad.stick_y=-80;
#endif
#endif
#ifdef MR64_CONTROL_PROBE
        // Synthetic controller samples, not physical-controller evidence.
        pad = (joypad_inputs_t){};
        if (ticks >= 30 && ticks < 150) pad.stick_x = 40;
        if (ticks >= 150 && ticks < 240) pad.stick_y = 60;
        if (ticks == 300 || ticks == 450 || ticks == 600) pad.btn.start = 1;
        if (ticks == 650) pad.btn.b = 1;
        if (ticks >= 680 && ticks < 750) pad.btn.c_up = 1; // Full down-to-up sweep takes one second.
        if (ticks >= 750 && ticks < 790) pad.btn.c_down = 1;
#ifdef MR64_PAK_CONTROL_PROBE
        if (ticks == 610) pad.btn.l = 1;
        if (ticks == 630) pad.btn.r = 1;
#endif
#endif
#ifdef MR64_FRONTEND_PROBE
        // Synthetic controller samples run the production frontend and Pak path.
        pad=(joypad_inputs_t){};
        if(ticks==30 || ticks==300 || ticks==370 || ticks==430 || ticks==500 || ticks==540)pad.btn.start=1;
        if(ticks>=90 && ticks<150)pad.stick_x=40;
        if(ticks>=150 && ticks<240)pad.stick_y=60;
        if(ticks==250 || ticks==60 || ticks==322 || ticks==342 || ticks==346 || ticks==398 || ticks==402 ||
           ticks==446 || ticks==520 || ticks==524 || ticks==552 || ticks==580 || ticks==600)pad.btn.a=1;
        if(ticks==320 || ticks==340 || ticks==344 || ticks==390 || ticks==392 || ticks==394 || ticks==396 ||
           ticks==400 || ticks==440 || ticks==442 || ticks==444 || ticks==510 || ticks==512 || ticks==514 ||
           ticks==516 || ticks==518 || ticks==522 || ticks==550)pad.stick_y=-60;
#ifdef MR64_ASSEMBLED
        // Title Load opens the stage selector before reading the Temple note.
        if(ticks==554)pad.btn.a=1;
#endif
        if(ticks==460)pad.btn.r=1;
        if(ticks==470 || ticks==480)pad.btn.b=1;
        // Carry a deflection into Pause, release, then hover around the
        // engagement threshold. One deliberate hold should repeat on schedule.
        if(ticks==610)pad.btn.start=1;
        if(ticks>=610 && ticks<=613)pad.stick_y=-55;
        if(ticks>=615 && ticks<=640)pad.stick_y=(ticks&1) ? -37 : -33;
        if(ticks==641)pad.stick_y=50;
        if(ticks==643){pad.stick_y=60;pad.btn.d_down=1;}
        // Resume with B held, move and punch, then release and press B again.
        if(ticks>=644 && ticks<=648)pad.btn.b=1;
        if(ticks>=645 && ticks<=650){pad.stick_y=60;pad.btn.z=1;}
        if(ticks==650)pad.btn.b=1;
        if(ticks==570 || ticks==590){
            // Explicit end-screen fixtures; these do not claim gameplay exits.
            frontend_finish(&frontend,ticks==570,false,player->health,campaign->lives);harness_dump_at(harness_frame_number());
            debugf("MR64 menu synthetic_end_screen complete=%d\n",ticks==570);
        }
#endif
#ifdef MR64_FEEDBACK_PROBE
        pad=feedback_pad(ticks);
#endif
#ifdef MR64_AC_PACING
        pad=ac_pad(frontend.screen,ticks);
#ifdef MR64_CATCHUP
        if (merged) {
            const joypad_inputs_t second = ac_pad(frontend.screen, ticks);
            pad.btn.raw |= second.btn.raw;
            pad.stick_x = second.stick_x; pad.stick_y = second.stick_y;
        }
#endif
#endif
#ifdef MR64_LIVE_FINISH_PROBE
        pad=live_finish_pad(frontend.screen,ticks);
#endif
#ifdef MR64_CLEARED_BOSS_PROBE
        pad=cleared_boss_pad(&frontend,player,events,actors,campaign,level->world.rooms[player->room].name);
#endif
#ifdef MR64_PLAYERS_PROBE
        pad=players_pad(&frontend,campaign);
#endif
#ifdef MR64_MAP_PAK_PROBE
        pad=map_pak_pad(&frontend);
#endif
#ifdef MR64_BONUS_MAP_PROBE
        pad=bonus_map_pad(&frontend,ticks,campaign,actors);
#endif
#ifdef MR64_COLD_PAK_PROBE
        pad=cold_pad();
#endif
#ifdef MR64_EARNED_STAGE_TRANSFER
        pad=transfer_pad(&frontend,ticks);
#endif
#ifdef MR64_FINALE_RETURN_PROBE
        pad=finale_test_pad(&frontend,ticks,events,actors,campaign);
#endif
#ifdef MR64_CHAIN_ROUTE
        pad=chain_pad(&frontend,ticks);
#endif
#ifdef MR64_CAT_LAIR_TRANSFER
        pad=cat_lair_pad(&frontend,ticks);
#endif
#ifdef MR64_PLAYER_VIEW_PROBE
        pad = (joypad_inputs_t){0};
        if (ticks == 30 || ticks == 60) pad.btn.start = 1;
        if (ticks == 758 || ticks == 780 || ticks == 840 || ticks == 900) pad.btn.z = 1;
        if (ticks == 810 || ticks == 870 || ticks == 930 || ticks == 965) pad.btn.b = 1;
        if (ticks >= 835 && ticks <= 875) pad.stick_x = -60;
        if (ticks >= 895 && ticks <= 935) pad.stick_x = 60;
        if (ticks == 750 || ticks == 957 || ticks == 1008) pad.btn.a = 1;
        if (ticks >= 990 && ticks < 1030) pad.btn.c_down = 1;
        if (ticks == 1015) pad.btn.b = 1;
        if (ticks >= 1060) pad.btn.c_down = 1;
        if (ticks >= 1100 && ticks < 1150) pad.stick_y = 80;
        if (ticks >= 1180 && ticks < 1230) pad.stick_y = -80;
        if (ticks >= 1280 && ticks < 1330) pad.stick_x = -80;
        if (ticks >= 1330 && ticks < 1346) pad.stick_x = 80;
        if (ticks >= 1380 && ticks < 1430) pad.stick_x = 80;
        if (ticks >= 1450 && ticks < 1464) pad.btn.c_right = 1;
        if (ticks >= 1506 && ticks < 1520) pad.btn.c_left = 1;
        if (ticks >= 1566 && ticks < 1580) pad.btn.c_right = 1;
        if (ticks >= 1580 && ticks < 1600) pad.btn.c_left = 1;
        for (int d=0;d<4;++d) {
            int start=1660+64*d;
            if (ticks>=start && ticks<start+16) {
                pad.stick_y=d%2 ? -80 : 80;
                pad.btn.c_right=d==0 || d==3;
                pad.btn.c_left=d==1 || d==2;
            }
        }
        if (ticks == 1920) harness_done(frontend.screen == MENU_PLAY && campaign->seconds > 15 &&
            !strncmp(level->world.rooms[player->room].name, "NGCAVE", 8) ?
            "ok first-person view" : "fail first-person route");
#endif
        input_from_joypad(&input, &pad, tick_dt);
        const joypad_buttons_t pressed = {.raw = pad.btn.raw & ~last_buttons.raw};
        last_buttons = pad.btn;
        bool changed = false, restarted_now = false;
#ifdef MR64_FRONTEND
        const menu_screen_t previous_menu=frontend.screen;
#ifdef MR64_FRONTEND_PROBE
        const float before_menu_stage=campaign->seconds;
#endif
        const unsigned previous_selection=frontend.selected,previous_page=frontend.controls_page;
        if(events->complete || campaign_finished(campaign))finish_menu(events,campaign,player,actors);
#ifdef MR64_ASSEMBLED
        if (ending_requested) {
            retain_menu_scene();
            ending_state=malloc(SNAPSHOT_MAX);
            if (!ending_state || !(ending_bytes=snapshot_write(save_state,0,ending_state,SNAPSHOT_MAX)))
                harness_done("fail campaign ending state");
            next_stage=frontend.in_boss ? frontend_boss_directory(STAGE_HALLS) : frontend_stage_directory(STAGE_HALLS);
            stage_last_buttons=last_buttons;
            return;
        }
#endif
        unsigned buttons=(pressed.a ? MENU_A : 0)|(pressed.b ? MENU_B : 0)|
            (pressed.start ? MENU_START : 0)|(pressed.l ? MENU_L : 0)|(pressed.r ? MENU_R : 0);
        const int vertical=frontend_vertical(&frontend,pad.stick_y,pad.btn.d_up,pad.btn.d_down);
        #ifdef MR64_ASSEMBLED
        if (pressed.d_left) buttons|=MENU_LEFT;
        if (pressed.d_right) buttons|=MENU_RIGHT;
#endif
        const menu_action_t action=frontend_step(&frontend,buttons,vertical);
#ifdef MR64_ASSEMBLED
        if (initial_player_pending && previous_menu==MENU_ATTRACT && frontend.screen==MENU_TITLE) {
            // Accessory detection is asynchronous after joypad_init. Read on
            // the first controller-driven title entry, after input polling.
            music_io_hold(true);
            const pak_result_t result=pak_players_read(&frontend.players);
            music_io_hold(false);
            if (result==PAK_OK && frontend.players.selected)
                strcpy(frontend.active_name,frontend.players.names[frontend.players.selected-1]);
            pak_use_player(&frontend.players);
            initial_player_pending=false;
            debugf("MR64 initial player result=%d selected=%u count=%u\n",result,frontend.players.selected,frontend.players.count);
        }
        if (previous_menu==MENU_PLAYER_NAME && buttons) changed=true;
        if (action==MENU_READ_PLAYERS) {
            music_io_hold(true);
            const pak_result_t result=pak_players_read(&frontend.players);
            music_io_hold(false);
            if (result!=PAK_OK) {
                frontend.screen=MENU_TITLE;frontend.selected=3;frontend.notice=pak_message(result,false);
            } else frontend.selected=frontend.players.selected;
            changed=true;
        }
        if (action==MENU_SWITCH_PLAYER) {
            const char *choice=frontend_player_choice(&frontend);
            const bool switching=strcmp(frontend.active_name,choice)!=0;
            music_io_hold(true);
            const pak_result_t result=pak_player_select(choice,&frontend.players);
            music_io_hold(false);
            if (result!=PAK_OK) frontend.notice=pak_message(result,false);
            else if (switching) {
                pak_use_player(&frontend.players);
                frontend_close_map();
                frontend_player_changed(&frontend);
                next_stage=frontend_stage_directory(STAGE_TEMPLE);
                stage_entry=MENU_NONE;stage_last_buttons=last_buttons;
                return;
            } else {
                frontend.screen=MENU_TITLE;frontend.selected=0;frontend.notice=NULL;
            }
            changed=true;
        }
        if (previous_menu==MENU_STAGE_MAP && action!=MENU_NONE) frontend_close_map();
        if (action==MENU_ENTER_BOSS) {
            next_stage=frontend_boss_directory(frontend.selected);
            stage_entry=action;stage_last_buttons=last_buttons;
            return;
        }
        if (action==MENU_RETURN_MAP || action==MENU_ENTER_BONUS) {
            next_stage=action==MENU_RETURN_MAP ? frontend_stage_directory(frontend.stage) :
                                                 frontend_bonus_directory(frontend.selected);
            stage_entry=action;stage_last_buttons=last_buttons;
            return;
        }
        if (action==MENU_LOAD_OTHER_STAGE || action==MENU_LOAD_BOSS) {
            next_stage=action==MENU_LOAD_BOSS ? frontend_boss_directory(frontend.selected) : frontend_stage_directory(frontend.selected);
            stage_entry=action;stage_last_buttons=last_buttons;
            static const char *const loading[STAGE_COUNT]={"Loading The Temple...","Loading Cat Caves...","Loading Lair...","Loading Dragonfly...","Loading Monkey Madness...","Loading Aztec Circus...","Loading Spikes...","Loading Rat Race...","Loading Halls..."};
            frontend.notice=loading[frontend.selected];
            draw(level,objects,player,viewport,events,actors,campaign,true,true);
            return;
        }
        if (action==MENU_ENTER_STAGE) {
            next_stage=frontend_stage_directory(frontend.selected);stage_entry=action;
            stage_last_buttons=last_buttons;
            debugf("MR64 earned %s map score=%d treasure=%d/%d hats=%d\n",frontend.stage==STAGE_TEMPLE ? "Temple" : frontend_stage_name(frontend.stage),events->points,actors->treasure,actors->treasure_total,campaign->lives);
            return;
        }
#endif
        if(action==MENU_NEW_GAME){
            hud_reset_feedback();
            previous_frame=NULL; // A fresh session starts with fresh scene history.
            session_restart(&level->world,events,actors,&objects->animations,campaign,player);
#ifdef MR64_ASSEMBLED
            if (frontend.in_boss) apply_boss_checkpoint(events,actors,campaign);
#endif
            prime_scene_lights(player);music_reset();effects_reset(player,actors);music_room(player->room);
            restarted_now=true;changed=true;
            debugf("MR64 menu new_game stage=%.6f score=%d\n",campaign->seconds,events->points);
        }
        if(action==MENU_SAVE_GAME || action==MENU_LOAD_GAME){
            const bool saving=action==MENU_SAVE_GAME;uint32_t generation=0;
            music_io_hold(true);
#ifdef MR64_FRONTEND_PROBE
            if(saving){menu_saved_stage=campaign->seconds;memcpy(menu_saved_position,player->p,sizeof menu_saved_position);}
#endif
#ifdef MR64_ASSEMBLED
            if (saving) {
                campaign->map=(campaign_map_t){.unlocked=frontend.unlocked,.bonus_access=frontend.bonus_access,
                                                .perfect_bonuses=frontend.perfect_bonuses,.score=frontend.map_score,
                                                .enemy_stats=frontend.boss_layouts, .active_boss=frontend.in_boss ? frontend.stage+1 : 0};
                memcpy(campaign->map.best_bonus_percent,frontend.best_bonus_percent,sizeof frontend.best_bonus_percent);
                for (unsigned i=0;i<STAGE_COUNT;++i) if (frontend.boss[i].treasure ||
                        (frontend.in_boss && i==(unsigned)frontend.stage) ||
                        (i==STAGE_HALLS && frontend.boss_layouts && frontend.halls_cleared)) {
                    campaign->map.boss_access|=1u<<i;
                    campaign->map.boss[i]=frontend.boss[i];
                }
            }
#endif
            const pak_result_t result=saving ? pak_save(save_state,&generation) : pak_load(save_state,&generation);
#ifdef MR64_FRONTEND_PROBE
            if(result!=PAK_OK)harness_done("fail frontend Pak operation");
            if(saving)++menu_saves;
            else {
                ++menu_loads;
                if(campaign->seconds!=menu_saved_stage || memcmp(menu_saved_position,player->p,sizeof menu_saved_position))
                    harness_done("fail frontend Pak restore");
            }
#endif
#ifdef MR64_FEEDBACK_PROBE
            if(result!=(saving ? PAK_OK : PAK_EMPTY))harness_done("fail unexpected Pak result");
#endif
            if(!saving && result==PAK_OK){
#ifdef MR64_ASSEMBLED
                restore_map_progress(&campaign->map);
#endif
                hud_reset_feedback();
                music_reset();effects_loaded(player,actors,campaign);music_room(player->room);restarted_now=true;
            }
            music_io_hold(false);
            frontend_result(&frontend,!saving,result==PAK_OK,pak_message(result,saving));
            due=(uint32_t)get_ticks_us()+16000;changed=true;
            debugf("MR64 menu pak saving=%d result=%d generation=%lu stage=%.6f\n",saving,result,(unsigned long)generation,campaign->seconds);
        }
        paused=frontend_blocked(&frontend);
        if(previous_menu!=frontend.screen || previous_selection!=frontend.selected || previous_page!=frontend.controls_page){
            changed=true;entering_play=frontend.screen==MENU_PLAY;
            debugf("MR64 menu screen=%d selection=%u stage=%.6f\n",frontend.screen,frontend.selected,campaign->seconds);
#ifdef MR64_FRONTEND_PROBE
            harness_dump_at(harness_frame_number());
#endif
        }
        if(entering_play){
            // A and B also jump and kick. Consume the menu sample, then
            // suppress each shared button only until its own release.
            held_menu_actions=input.held&(ACT_JUMP|ACT_KICK);
            input.held=0;input.move=0;input.turn=0;
            entering_play=false;
        } else {
            held_menu_actions&=input.held;
            input.held&=~held_menu_actions;
        }
#else
        if (pressed.start && !events->complete && !campaign_finished(campaign)) {
            paused = !paused; changed = true;
            debugf("MR64 live pause=%d stage=%.6f\n", paused, campaign->seconds);
        }
        if ((paused && pressed.b) || ((events->complete || campaign_finished(campaign)) && pressed.a)) {
            session_restart(&level->world, events, actors, &objects->animations, campaign, player);
            prime_scene_lights(player);
            music_reset();
            effects_reset(player,actors);
            hud_notice(NULL);
            paused = false; changed = true; restarted_now = true;
            debugf("MR64 live restart score=%d hats=%d stage=%.6f pos=%.6f,%.6f,%.6f\n",
                   events->points, campaign->lives, campaign->seconds, player->p[0], player->p[1], player->p[2]);
        }
        if (paused && (pressed.l || pressed.r)) {
            const bool saving=pressed.l;
            uint32_t generation=0;
            music_io_hold(true);
            const pak_result_t result=saving ? pak_save(save_state,&generation) : pak_load(save_state,&generation);
            if (!saving && result==PAK_OK) {
                music_reset(); effects_loaded(player,actors,campaign);
                music_room(player->room);
            }
            music_io_hold(false);
            hud_notice(pak_message(result,saving));
#ifdef MR64_PAK_CONTROL_PROBE
#ifdef MR64_PAK_MISSING_PROBE
            if (result!=PAK_MISSING) harness_done("fail missing Pak menu result");
#else
            if (result!=PAK_OK) harness_done("fail Pak pause-menu operation");
            if (saving) pak_saved_stage=campaign->seconds;
            else if (pak_saved_stage<=0 || campaign->seconds!=pak_saved_stage)
                harness_done("fail Pak pause-menu progress restore");
#endif
#endif
            changed=true;
            due=(uint32_t)get_ticks_us()+16000;
            debugf("MR64 live pak saving=%d result=%d generation=%lu score=%d stage=%.6f\n",
                   saving,result,(unsigned long)generation,events->points,campaign->seconds);
        }
#endif
#ifdef MR64_PAK_CONTROL_PROBE
        if (ticks==620) {
            // Synthetic reset between real L-save and R-load menu presses.
            session_restart(&level->world,events,actors,&objects->animations,campaign,player);
            if (!paused || campaign->seconds!=0) harness_done("fail Pak menu reset fixture");
        }
#endif
        if (!paused && !events->complete && !campaign_finished(campaign) && !restarted_now) {
#ifdef MR64_ASSEMBLED
            const uint32_t previous_boss_save=events->boss_save_serial;
#endif
#if defined(MR64_PROFILE) && defined(MR64_AC_PACING)
            uint32_t live_t=(uint32_t)get_ticks_us();
#define LIVE_SECTION(s) do { const uint32_t n_=(uint32_t)get_ticks_us(); profile_step((s),n_-live_t,0); live_t=n_; } while (0)
#else
#define LIVE_SECTION(s) do {} while (0)
#endif
            if (!particles_tick(&particles,player,input.dt)) harness_done("fail particles");
            LIVE_SECTION(PROF_PARTICLES);
            player_tick(player, &level->world, &input);
            LIVE_SECTION(PROF_PLAYER);
            events_tick(events, input.dt, player->p);
            LIVE_SECTION(PROF_EVENTS);
            actors_tick(actors, &level->world, player, events, input.dt);
            LIVE_SECTION(PROF_ACTORS);
            campaign_tick(campaign, player, &level->world, input.dt, actors->treasure, actors->treasure_total);
            LIVE_SECTION(PROF_CAMPAIGN);
#ifdef MR64_ASSEMBLED
            if (frontend.boss_layouts && !frontend.in_bonus && !frontend.in_boss &&
                previous_boss_save!=events->boss_save_serial && actors->treasure>frontend.boss[frontend.stage].treasure) {
                frontend.boss[frontend.stage]=(boss_checkpoint_t){events->points,(uint32_t)campaign->seconds,
                                                                 actors->treasure,actors->treasure_total,actors->enemies};
            }
#endif
            objects_step_animations(objects, input.dt, player->seen, player->seen_count);
            LIVE_SECTION(PROF_ANIMATION);
            step_scene_lights(player,events,input.dt);
            LIVE_SECTION(PROF_IDLE_AUDIO);
            if (!factories_tick(&factories)) harness_done("fail factory occupied");
            LIVE_SECTION(PROF_FACTORIES);
#ifndef MR64_EFFECTS_PROBE
            effects_tick(objects,player,events,actors,campaign,input.dt);
            music_room(player->room);
            LIVE_SECTION(PROF_EFFECTS);
#endif
#undef LIVE_SECTION
        }
#ifdef MR64_MUSIC_PROBE
        if (ticks == probe_ticks) {
            level_report(level);
            music_report();
            effects_report();
            music_dump_capture();
            harness_dump_at(harness_frame_number());
            draw(level, objects, player, viewport, events, actors, campaign, paused, true);
            harness_done("ok room music captured from AI buffers");
        }
#endif
#ifdef MR64_CONTROL_PROBE
        if (ticks == 300) {
            paused_stage = campaign->seconds;
            memcpy(paused_position, player->p, sizeof(paused_position));
            if (!paused || fabsf(player->yaw - campaign->initial_yaw) < .1f)
                harness_done("fail controller movement/pause");
        }
        if (ticks == 449 && (campaign->seconds != paused_stage ||
                            memcmp(paused_position, player->p, sizeof(paused_position))))
            harness_done("fail paused state changed");
        if (ticks == 650 && (paused || events->points || campaign->lives != 3 ||
                            actors->treasure || events->checkpoint || campaign->seconds != 0))
            harness_done("fail controller restart");
        if (ticks == 749 || ticks == 789) {
            const bool up=ticks==749;
            if (up ? player->pitch<1.5f : player->pitch>-.3f)
                harness_done("fail controller glance");
            debugf("MR64 control_glance tick=%lu up=%d pitch=%.9f frame=%lu\n",
                (unsigned long)ticks,up,player->pitch,(unsigned long)harness_frame_number());
            harness_dump_at(harness_frame_number());
        }
        if (ticks == 800) {
            music_report(); effects_report();
            debugf("MR64 controls synthetic=1 ticks=%lu emulated_us=%lu paused_seconds=%.6f fresh_seconds=%.6f\n",
                   (unsigned long)ticks, (unsigned long)(now - probe_start), paused_stage, campaign->seconds);
            harness_done("ok controller samples pause resume restart");
        }
#endif
#ifdef MR64_FRONTEND
        if(events->complete || campaign_finished(campaign)){
            finish_menu(events,campaign,player,actors);paused=frontend_blocked(&frontend);
#ifdef MR64_ASSEMBLED
            if (ending_requested) {
#if defined(MR64_CHAIN_ENDING) || defined(MR64_CHAIN_HALLS_BONUS)
                chain_check(&frontend,level,player,events,actors,campaign);
#endif
                continue;
            }
#endif
        }
#endif
#ifdef MR64_EARNED_STAGE_TRANSFER
        if (transfer_check(&frontend,ticks,level,player,events,actors,campaign)) changed=true;
#endif
#ifdef MR64_CHAIN_ROUTE
        if (chain_check(&frontend,level,player,events,actors,campaign)) changed=true;
#endif
#ifdef MR64_CAT_LAIR_TRANSFER
        if (cat_lair_check(&frontend,ticks,level,player,events,actors,campaign)) changed=true;
#endif
#ifdef MR64_FRONTEND_PROBE
        if(previous_menu!=MENU_PLAY && frontend_blocked(&frontend) &&
           action!=MENU_NEW_GAME && action!=MENU_LOAD_GAME && campaign->seconds!=before_menu_stage)
            harness_done("fail frontend menu advanced game clock");
        menu_seen|=1u<<frontend.screen;
        if(ticks<60 && campaign->seconds!=0)harness_done("fail frontend title advanced game clock");
        if(ticks==460 || ticks==322)harness_dump_at(harness_frame_number());
        if(ticks>=610 && ticks<=643){
            unsigned expected=0;
            if(ticks>=615)expected=1;
            if(ticks>=633)expected=2;
            if(ticks>=639)expected=3;
            if(ticks>=641)expected=2;
            if(ticks==643)expected=3;
            if(frontend.screen!=MENU_PAUSE || frontend.selected!=expected){
                debugf("MR64 stick tick=%lu selected=%u expected=%u\n",(unsigned long)ticks,frontend.selected,expected);
                harness_done("fail menu stick selection");
            }
        }
        if(ticks==470 && (frontend.screen!=MENU_PAUSE || frontend.selected!=3))
            harness_done("fail controls return selection");
        if(ticks>=645 && ticks<=650){
            const unsigned expected=ACT_FORWARD|ACT_PUNCH|(ticks==650 ? ACT_KICK : 0);
            if(frontend.screen!=MENU_PLAY || input.held!=expected || input.move!=.75f){
                debugf("MR64 resume tick=%lu actions=%x expected=%x move=%f\n",
                       (unsigned long)ticks,(unsigned)input.held,expected,input.move);
                harness_done("fail overlapping resume controls");
            }
        }
        if(ticks==651){
            music_report();effects_report();
            debugf("MR64 frontend screens=%u saves=%u loads=%u synthetic=1\n",menu_seen,menu_saves,menu_loads);
            unsigned expected_screens=(1u<<(MENU_GAME_OVER+1))-1;
#ifdef MR64_ASSEMBLED
            expected_screens|=1u<<MENU_STAGE_SAVES;
#endif
            harness_done(menu_seen==expected_screens && menu_saves==1 && menu_loads==2 ? "ok frontend navigation and Pak" : "fail frontend coverage");
        }
#endif
#ifdef MR64_LIVE_FINISH_PROBE
#ifdef MR64_ASSEMBLED
        if (cat) {
            static float spawn_yaw,paused_at;
            if (!ticks) {
                spawn_yaw=player->yaw;
                if (player->room!=0 || strcmp(level->world.rooms[0].name,"SEEYA") ||
                    events->points || actors->treasure || campaign->lives!=3) harness_done("fail Cat opening state");
                harness_dump_at(harness_frame_number());changed=true;
            }
            if (ticks==60) {
                if (frontend.screen!=MENU_PAUSE || player->yaw==spawn_yaw) harness_done("fail Cat turn or pause");
                paused_at=campaign->seconds;harness_dump_at(harness_frame_number());changed=true;
            }
            if (ticks==69 && campaign->seconds!=paused_at) harness_done("fail Cat paused clock");
            if (ticks==85) {
                music_report();
                debugf("MR64 Cat input accepted room=%.8s hats=%d yaw=%.6f stage=%.6f used=%u\n",level->world.rooms[player->room].name,campaign->lives,player->yaw,campaign->seconds,(unsigned)mallinfo().uordblks);
                harness_done(frontend.screen==MENU_PLAY && campaign->seconds>paused_at ?
                             "ok Temple map to playable Cat Caves" : "fail Cat resume");
            }
        } else {
#endif
#if defined(MR64_TEMPLE_LIFT_GEMS) || defined(MR64_TEMPLE_PERFECT)
        static int previous_treasure;
        if (!restarting && actors->treasure!=previous_treasure) {
            debugf("MR64 live pickup input=%u room=%.8s count=%d score=%d locomotion=%d\n",
                   route_used,level->world.rooms[player->room].name,actors->treasure,events->points,PLAYER_LOCOMOTION(player));
            previous_treasure=actors->treasure;
        }
#endif
        if(route_used && (route_used%500==0 || (frontend.screen==MENU_COMPLETE && !result_ticks)))
            debugf("MR64 live-route samples=%u room=%.8s pos=%.6f,%.6f,%.6f score=%d hats=%d treasure=%d stage=%.6f\n",
                   route_used,level->world.rooms[player->room].name,player->p[0],player->p[1],player->p[2],
                   events->points,campaign->lives,actors->treasure,campaign->seconds);
        if(frontend.screen==MENU_COMPLETE && !result_ticks){
            if(route_used!=route_count || !events->complete || !events->checkpoint ||
               strcmp(level->world.rooms[player->room].name,"SEEYA") || events->points!=FINISH_POINTS ||
               campaign->lives!=FINISH_HATS || actors->treasure!=FINISH_TREASURE)
                harness_done("fail live Temple finish");
#ifdef MR64_ASSEMBLED
            if (strcmp(frontend_item(&frontend,0),"Stage Map")) harness_done("fail first results action");
#endif
            debugf("MR64 results base=%d health=%.9f health_points=%d hats=%d hat_points=%d total=%d\n",
                   events->points,player->health,frontend.health_points,campaign->lives,frontend.hat_points,
                   events->points+frontend.health_points+frontend.hat_points);
#ifdef MR64_ASSEMBLED
            harness_dump_at(harness_frame_number());
#else
            retain_results=true;
#endif
            changed=true;
        }
#ifdef MR64_ASSEMBLED
        }
#else
        if(restarting && frontend.screen==MENU_PLAY && campaign->seconds>.12f){
            music_report();effects_report();
            if(!earned_results.buffer)harness_done("fail missing results capture");
            harness_dump_saved(&earned_results,earned_frame);
            harness_done(!events->complete && !events->points && !actors->treasure && campaign->lives==3 ?
                         "ok earned Temple results and Play Again" : "fail live Temple Play Again");
        }
#endif
#endif
#ifdef MR64_FEEDBACK_PROBE
        feedback_check(ticks,&frontend,campaign->seconds,&feedback_paused_at);
#endif
        if (input.held != last_held) {
            debugf("MR64 live input=%04x pos=%.6f,%.6f,%.6f yaw=%.6f stage=%.6f\n",
                   input.held, player->p[0], player->p[1], player->p[2], player->yaw, campaign->seconds);
            last_held = input.held;
        }
#ifdef MR64_COLD_PAK_PROBE
        if(cold_check(level,player,campaign)) changed=true;
#endif
        ++ticks;
        if (render_clock_step(&draw_clock,input.dt) || changed) {
#ifdef MR64_CONTROL_PROBE
            if (changed) harness_dump_at(harness_frame_number());
#endif
            draw(level, objects, player, viewport, events, actors, campaign, paused, true);
            ++drawn;
#ifdef MR64_LIVE_IDLE_PROBE
            if (idle_start) ++idle_frames;
#endif
        }
#ifdef MR64_AC_PACING
        ac_after_draw(level,player,campaign->seconds,previous_frame);
#endif
#ifdef MR64_LIVE_IDLE_PROBE
        if (ticks==MR64_IDLE_WARM_TICKS) {
#ifdef MR64_IDLE_FEET_PROBE
            check_idle_feet(player,ticks);
#endif
            rspq_wait();
            idle_start=(uint32_t)get_ticks_us();
        }
        if (idle_start) idle_room_ok &= !strcmp(level->world.rooms[player->room].name,"NGCAVE");
        if (ticks==MR64_IDLE_WARM_TICKS+MR64_IDLE_MEASURE_TICKS) {
            // Include completion of every measured draw. The retained image
            // is submitted afterwards and cannot inflate or stall this window.
            rspq_wait();
            const uint32_t elapsed=(uint32_t)get_ticks_us()-idle_start;
#ifdef MR64_IDLE_FEET_PROBE
            check_idle_feet(player,ticks);
#endif
            const float fps=idle_frames*1000000.0f/elapsed;
            debugf("MR64 " MR64_IDLE_LABEL " warm_ticks=%u measured_ticks=%u frames=%lu elapsed_us=%lu fps=%.6f room=%s room_ok=%d drained=1\n",
                   MR64_IDLE_WARM_TICKS,MR64_IDLE_MEASURE_TICKS,
                   (unsigned long)idle_frames,(unsigned long)elapsed,fps,
                   level->world.rooms[player->room].name,idle_room_ok);
            harness_dump_at(harness_frame_number());
            draw(level,objects,player,viewport,events,actors,campaign,false,true);
            harness_done(idle_room_ok && idle_frames==MR64_IDLE_MEASURE_TICKS/2 && fps>=30 ?
                         "ok live idle performance" : "fail live idle performance");
        }
#endif
        if (now - window >= 5000000) {
            debugf("MR64 live fps=%.2f stage=%.6f pos=%.6f,%.6f,%.6f paused=%d hats=%d\n",
                   drawn * 1000000.0f / (now - window), campaign->seconds,
                   player->p[0], player->p[1], player->p[2], paused, campaign->lives);
            drawn = 0; window = now;
        }
    }
}
#endif

#ifdef MR64_PROFILE
static uint32_t physics_clock(void) { return (uint32_t)get_ticks_us(); }
#endif
int main(void) {
#ifdef MR64_MUSIC_PROBE
    harness_init("n4_music");
#elif defined(MR64_CONTROL_PROBE)
    harness_init("n4_controls");
#elif defined(MR64_LIVE)
    harness_init("n4_play");
#elif defined(MR64_RESTART_PROBE)
    harness_init("n4_restart");
#elif defined(MR64_PAK_PROBE)
    harness_init("n4_pak");
#elif defined(MR64_TORCH_PROBE)
    harness_init("n4_torch");
#elif defined(MR64_DEPTH_TEMPLE_PROBE)
    harness_init("n4_depth_temple");
#elif defined(MR64_DEPTH_PROBE)
    harness_init("n4_depth");
#elif defined(MR64_SOUND_FACTORY_PROBE)
    harness_init("n4_factory_sounds");
#elif defined(MR64_PARTICLE_PROBE)
    harness_init("n4_particles");
#elif defined(MR64_RING_PROBE)
    harness_init("n5_ring");
#elif defined(MR64_GUARD_PROBE)
    harness_init("n5_guard");
#elif defined(MR64_MODEL_FACE_PROBE)
    harness_init("n5_boojump");
#elif defined(MR64_WELL_PROBE)
    harness_init("n5_well");
#elif defined(MR64_INVENTORY_PROBE)
    harness_init("n5_inventory");
#elif defined(MR64_BUMPER_PROBE)
    harness_init("n5_bumpers");
#elif defined(MR64_SWIM_PROBE)
    harness_init("n5_swim");
#elif defined(MR64_LEVEL_PROBE)
    harness_init("n5_level");
#elif defined(MR64_FACTORY_PROBE)
    harness_init("n4_factory");
#elif defined(MR64_FIRE_PROBE)
    harness_init("n4_fire");
#else
    harness_init("n4_temple");
#endif
#ifdef MR64_ASSEMBLED
    stage_directory("t1");
#endif
    dfs_init(DFS_DEFAULT_LOCATION);
    display_init(RESOLUTION_320x240, DEPTH_16_BPP, 3, GAMMA_NONE, FILTERS_RESAMPLE);fz_profile_hint();
    rdpq_init();
#ifdef MR64_FRONTEND
    if(get_memory_size()<8u*1024*1024){
        frontend_art_init();
        surface_t *screen=display_get();
        rdpq_attach(screen,NULL);
        frontend_draw_expansion_pak();
        rdpq_detach_wait();
        display_show(screen);
        harness_done("Expansion Pak required");
    }
#endif
#if defined(MR64_ASSEMBLED) && defined(MR64_LIVE)
    joypad_init();
#endif
    t3d_init((T3DInitParams){});
#ifdef MR64_CATCHUP
    level_light_half_rate=true;
    animations_fast_draw=true;
#endif
#ifdef MR64_PROFILE
    player_clock=physics_clock;
#endif
#if defined(MR64_ASSEMBLED) && defined(MR64_LIVE)
load_stage:
    ;
    stage_assets_t stage_assets={0};
#endif
    static level_t level;
    static objects_t objects;
    static events_t events;
    static actors_t actors;
    if (!level_load(&level, STAGE_ROM("level.bin")) ||
        !objects_load(&objects, &level.world, STAGE_ROM("objects.bin"))) harness_done("fail load");
#ifndef MR64_LIVE
    replay_t replay;
    if (!replay_open(&replay, STAGE_ROM("temple.bin"))) harness_done("fail replay load");
#ifdef MR64_PROFILE
    trace_capacity=replay.ticks+1;
#ifndef MR64_STREAM_TRACE
    trace_rows=malloc(trace_capacity*sizeof *trace_rows);
    if (!trace_rows) harness_done("fail profile trace allocation");
#endif
#endif
#endif
    int size;
    uint8_t *data = asset_load(STAGE_ROM("portals.bin"), &size);
    if (!world_set_portals(&level.world, data, size)) harness_done("fail portals");
    data = asset_load(STAGE_ROM("events.bin"), &size);
#if defined(MR64_ASSEMBLED) && defined(MR64_LIVE)
    stage_assets.events=data;
#endif
    if (!events_init(&events, data, size, objects.bodies)) harness_done("fail events");
    const int force_file=dfs_open(STAGE_DFS("forces.bin"));
    uint8_t *force_data=NULL;int force_size=0;
    if (force_file>=0) { dfs_close(force_file);force_data=asset_load(STAGE_ROM("forces.bin"),&force_size); }
    const bool forces_loaded=events_forces(&events,force_data,force_size);free(force_data);
    if (!forces_loaded) harness_done("fail force config");
    const int bumper_file=dfs_open(STAGE_DFS("bumpers.bin"));
    uint8_t *bumper_data=NULL;int bumper_size=0;
    if (bumper_file>=0) { dfs_close(bumper_file);bumper_data=asset_load(STAGE_ROM("bumpers.bin"),&bumper_size); }
    const bool bumpers_loaded=events_bumpers(&events,bumper_data,bumper_size);free(bumper_data);
    if (!bumpers_loaded) harness_done("fail bumper config");
    const int inventory_file=dfs_open(STAGE_DFS("inventory.bin"));
    uint8_t *inventory_data=NULL;int inventory_size=0;
    if (inventory_file>=0) { dfs_close(inventory_file);inventory_data=asset_load(STAGE_ROM("inventory.bin"),&inventory_size); }
    const bool inventory_loaded=events_inventory(&events,inventory_data,inventory_size);free(inventory_data);
    if (!inventory_loaded) harness_done("fail inventory config");
    events_bind_world(&events,&level.world);
    data = asset_load(STAGE_ROM("actors.bin"), &size);
#if defined(MR64_ASSEMBLED) && defined(MR64_LIVE)
    stage_assets.actors=data;
#endif
    if (!actors_init(&actors, data, size, &level.world)) harness_done("fail actors");
    data=asset_load(STAGE_ROM("combat.bin"),&size);
    actors.combat=combat_load(data,size,actors.count);free(data);
    if (!actors.combat) harness_done("fail combat recipes");
    level.world.ropes = actors.ropes;
    level.world.rope_count = actors.rope_count;
    actors_bind_events(&actors,&events);
    if (!actors_bind_ropes(&actors,&level.world)) harness_done("fail rope bindings");
#ifdef MR64_SWIM_PROBE
    data=asset_load(STAGE_ROM("swim-targets.bin"),&size);
    if (!data || size<=0 || size>64 || size%4) harness_done("fail swimming targets");
    swim_target_count=size/4;
    for (int i=0;i<swim_target_count;++i) {
        const uint32_t id=((const uint32_t *)data)[i];int found=-1;
        for (int j=0;j<events.object_count;++j) if (events.objects[j].id==id) {
            if (found>=0) harness_done("fail ambiguous swimming target");
            found=j;
        }
        if (found<0) harness_done("fail missing swimming target");
        swim_targets[i]=(uint16_t)found;
    }
    free(data);
#endif
    objects_bind_actors(&objects, &actors, &events);
    if (!objects_load_animations(&objects, STAGE_ROM("animations.bin"))) harness_done("fail animations");
    debugf("MR64 animations clips=%d bindings=%d\n", objects.animations.clip_count,
           objects.animations.binding_count);
    data=asset_load(STAGE_ROM("factories.bin"),&size);
    if (!factories_init(&factories,data,size,&level.world,&events,&actors,&objects.animations)) harness_done("fail factories");
    free(data);
    const int throw_file=dfs_open(STAGE_DFS("throw-actions.bin"));
    if (throw_file>=0) {
        dfs_close(throw_file);
        data=asset_load(STAGE_ROM("throw-actions.bin"),&size);
        if (!data || !events_throw_actions(&events,data,size,objects.animations.clip_count)) harness_done("fail throw action bindings");
        free(data);
    }
    const int clip_file = dfs_open(STAGE_DFS("clip-actions.bin"));
    if (clip_file >= 0) {
        dfs_close(clip_file);
        data = asset_load(STAGE_ROM("clip-actions.bin"), &size);
#if defined(MR64_ASSEMBLED) && defined(MR64_LIVE)
        stage_assets.clips=data;
#endif
        if (!data || !factories_bind_clips(&factories, data, size)) harness_done("fail animation factory bindings");
    }
    data=asset_load(STAGE_ROM("particles.bin"),&size);
    if (!particles_init(&particles,data,size,&level.world,&events)) harness_done("fail particles init");
    free(data);
    if (!objects_bind_particles(&objects,&particles)) harness_done("fail particles render memory");
    const int scene_file=dfs_open(STAGE_DFS("scene-lights.bin")),messages_file=dfs_open(STAGE_DFS("light-messages.bin"));
    if(scene_file>=0)dfs_close(scene_file);
    if(messages_file>=0)dfs_close(messages_file);
    if((scene_file>=0)!=(messages_file>=0))harness_done("fail partial scene light assets");
    uint8_t *message_data=NULL;int message_size=0;
    if(messages_file>=0)message_data=asset_load(STAGE_ROM("light-messages.bin"),&message_size);
    const bool messages_loaded=events_light_messages(&events,message_data,message_size);free(message_data);
    if(!messages_loaded)harness_done("fail light message parameters");
    if(scene_file>=0){
        data=asset_load(STAGE_ROM("scene-lights.bin"),&size);
        const bool loaded=data && size>=0 && scene_lights_init(&scene_lights,data,(unsigned)size,particles.lighting ? (unsigned)particles.capacity : 0,1);free(data);
        if(!loaded || !scene_lights_bind_bodies(&scene_lights,&scene_frames,&events) || !scene_lights_bind_messages(&scene_lights,&events))harness_done("fail scene light binding");
        if(particles.lighting){
            data=asset_load(STAGE_ROM("particle-lights.bin"),&size);
            const bool bound=data && size>=0 && particles_bind_light_table(&particles,data,(unsigned)size) && particles_bind_light_order(&particles,&scene_lights.order,scene_lights.count);free(data);
            if(!bound)harness_done("fail pooled light binding");
        }
        level.world.scene_lights=&scene_lights;
        debugf("MR64 scene controllers=%u messages=%u pooled=%u render=%s\n",scene_lights.count,events.light_message_count,particles.lighting ? (unsigned)particles.capacity : 0,level.world.room_lighting ? "experimental_flat_rooms":"legacy");
    }else if(particles.lighting)harness_done("fail missing scene light assets");
    const int material_file=dfs_open(STAGE_DFS("room-materials.bin")),room_light_file=dfs_open(STAGE_DFS("room-lighting.bin"));
    if(material_file>=0)dfs_close(material_file);
    if(room_light_file>=0)dfs_close(room_light_file);
    if((material_file>=0)!=level.world.room_lighting || (room_light_file>=0)!=level.world.room_lighting)harness_done("fail room material asset selection");
    if(level.world.room_lighting){
        data=asset_load(STAGE_ROM("room-lighting.bin"),&size);
        if(!data || size!=16 || memcmp(data,"MR64RL01",8) || data[12] || data[13] || data[14] || data[15] || !level.world.scene_lights)harness_done("fail room lighting metadata");
        const unsigned pairs=(unsigned)data[8]<<24|(unsigned)data[9]<<16|(unsigned)data[10]<<8|data[11];free(data);
        data=asset_load(STAGE_ROM("room-materials.bin"),&size);
        const bool loaded=data && size>=0 && level_lighting_init(&level,data,(unsigned)size,pairs);free(data);
        if(!loaded)harness_done("fail room material dictionary");
        render_scene_lights=true;
        debugf("MR64 room lighting experimental_flat_faces materials=%u packed_pairs=%u objects=legacy\n",level.light_material_count,pairs);
    }
    objects_prepare(&objects, &level);
    level_prepare(&level);
    player_t player;
    const int swim_file=dfs_open(STAGE_DFS("swimming.bin"));
    if (swim_file>=0) {
        dfs_close(swim_file);
        data=asset_load(STAGE_ROM("swimming.bin"),&size);
        if (!player_swim_config(&level.world,data,size)) harness_done("fail swimming config");
        free(data);
    }
    if (events.water_count && level.world.swim[SWIM_PERIOD]<=0) harness_done("fail missing swimming config");
#if defined(MR64_LEVEL_PROBE) || defined(MR64_ASSEMBLED)
    const level_room_t *start = &level.world.rooms[0];
#else
    // Other stages loaded in the standalone shell (room pacing) start in their first room.
    const int canny = world_find_room(&level.world, "CANNY");
    const level_room_t *start = &level.world.rooms[canny >= 0 ? canny : 0];
#endif
    player_spawn(&player, &level.world, start->camera, start->camera[3], start->camera[4]);
    campaign_t campaign;
    data = asset_load(STAGE_ROM("gameplay.bin"), &size);
#if defined(MR64_ASSEMBLED) && defined(MR64_LIVE)
    stage_assets.gameplay=data;
#endif
    if (!campaign_init(&campaign, &level.world, &player, 3, data, size)) harness_done("fail gameplay");
    prime_scene_lights(&player);
    T3DViewport viewport = t3d_viewport_create_buffered(3);
#if defined(MR64_ASSEMBLED) && defined(MR64_LIVE)
    if (!stage_interface_ready) hud_init(false);
#elif defined(MR64_LEVEL_PROBE)
    hud_init(true);
#else
    hud_init(false);
#endif
#if defined(MR64_HUD_ROUTE) || defined(MR64_CIRCUS_FINISH) || defined(MR64_CIRCUS_ALTERNATE)
    frontend_art_init();
#elif defined(MR64_DRAGONFLY_HUD)
    frontend_hud_art_init();
#endif
    if (!music_init(STAGE_ROM("music.bin"), level.world.room_count)) harness_done("fail music");
    if (!effects_init(STAGE_ROM("effects.bin"), &objects, &events)) harness_done("fail effects");
    effects_reset(&player,&actors);
#ifdef MR64_SOUND_FACTORY_PROBE
    effects_audit_factories(true);
#endif
    data=asset_load(STAGE_ROM("saveid.bin"),&size);
    if (!data || size!=4) harness_done("fail save asset id");
    const uint32_t asset_id=(uint32_t)data[0]<<24 | (uint32_t)data[1]<<16 | (uint32_t)data[2]<<8 | data[3];
#if defined(MR64_ASSEMBLED) && defined(MR64_LIVE)
    free(data);
    debugf("MR64 campaign entered %s room=%.8s asset=%08lx used=%u\n",stage_rom_root(),level.world.rooms[player.room].name,(unsigned long)asset_id,(unsigned)mallinfo().uordblks);
#endif
    snapshot_state_t save_state={&level.world,&events,&actors,&objects.animations,&campaign,&player,asset_id};
#ifndef MR64_LIVE
    (void)save_state;
#endif
    music_room(player.room);
#ifdef MR64_PREVIOUS_TEMPLE_PAK
    joypad_init();
    for (int i=0; i<120; ++i) { joypad_poll(); wait_ms(16); }
    uint32_t generation=0;
    if (pak_load(&save_state,&generation)!=PAK_OK) harness_done("fail previous Temple Pak");
    int previous_size=0;
    const uint8_t *previous=asset_load(STAGE_ROM("previous.sav"),&previous_size);
    uint8_t *restored=malloc(SNAPSHOT_MAX);
    if (!previous || previous_size<SNAPSHOT_HEADER || !restored ||
        snapshot_write(&save_state,generation,restored,SNAPSHOT_MAX)!=(size_t)previous_size ||
        memcmp(previous,restored,12) || memcmp(previous+20,restored+20,previous_size-20) ||
        !memcmp(previous+16,restored+16,4)) harness_done("fail previous Temple state");
    debugf("MR64 previous Temple generation=%lu bytes=%d stage=%.6f room=%.8s lives=%d\n",
           (unsigned long)generation,previous_size,campaign.seconds,level.world.rooms[player.room].name,campaign.lives);
    harness_done("ok previous Temple Pak exact payload");
#endif
#ifdef MR64_LIVE
#ifdef MR64_PAK_FS_PROBE
    pak_fs_probe(&save_state);
#endif
    live_loop(&level, &objects, &player, &events, &actors, &campaign, &viewport,&save_state);
#ifdef MR64_ASSEMBLED
    previous_frame=NULL;
    rspq_wait();
    t3d_viewport_destroy(&viewport);
    campaign_stage_close(&level,&objects,&events,&actors,&factories,&particles,&scene_lights,&stage_assets);
    render_scene_lights=false;
    if (!strcmp(stage_rom_root(),"rom:/t1/")) debugf("MR64 Temple retired used=%u\n",(unsigned)mallinfo().uordblks);
    else if (!strcmp(stage_rom_root(),"rom:/rec/")) debugf("MR64 Cat retired used=%u\n",(unsigned)mallinfo().uordblks);
    else debugf("MR64 %s retired used=%u\n",stage_rom_root(),(unsigned)mallinfo().uordblks);
    if (ending_requested) {
        ending_requested=false;ending_frames=0;ending_audio_position=0;
        display_close();
        audio_init(32000,4);mixer_init(8);
        video_register_codec(&h264_codec);
        finale_play(ending_picture);
#if defined(MR64_FINALE_RETURN_PROBE) || defined(MR64_CHAIN_ENDING)
        if (ending_frames!=1530) harness_done("fail incomplete Halls ending");
#endif
        const int queued=audio_get_queued_buffers();
        int remaining;
        const bool drained=finale_drain_audio(&remaining);
        debugf("MR64 campaign ending audio queue=%d remaining=%d drained=%d\n",
               queued,remaining,drained);
#if defined(MR64_FINALE_RETURN_PROBE) || defined(MR64_CHAIN_ENDING)
        if (!drained) harness_done("fail campaign ending audio drain");
#endif
        mixer_close();audio_close();
        display_init(RESOLUTION_320x240,DEPTH_16_BPP,3,GAMMA_NONE,FILTERS_RESAMPLE);
        debugf("MR64 campaign ending presented=%u\n",ending_frames);
    }
    stage_directory(next_stage);
    goto load_stage;
#endif
#else
    float *last_health = malloc((size_t)actors.count * sizeof(float));
    bool *hit_captured = calloc((size_t)actors.count, sizeof(bool));
    bool *score_captured = calloc((size_t)level.world.room_count, sizeof(bool));
#ifdef MR64_BUMPER_PROBE
    bool bumper_restored=false;
#endif
#ifdef MR64_INVENTORY_PROBE
    bool inventory_restored=false;
#endif
#ifdef MR64_MODEL_FACE_PROBE
    bool model_restored=false;
#endif
#ifdef MR64_GUARD_PROBE
    bool guard_restored=false;
#endif
#ifdef MR64_ORIENTATION_PROBE
    bool orientation_restored=false;
#endif
#ifdef MR64_WATER_WHEEL_PROBE
    bool drowning_restored=false;
#endif
#ifdef MR64_APPEARANCE_PROBE
    unsigned appearance_restored=0;
#endif
#ifdef MR64_ROPE_PROBE
    unsigned rope_attached_ticks=0;
    bool rope_restored=false,rope_was_attached=false;
    uint32_t rope_release_tick=0,rope_restore_tick=0;
#endif
#ifdef MR64_CONVEYOR_PROBE
    uint32_t conveyor_restore_tick=0;
#endif
#ifdef MR64_T2_PROBE
    uint32_t skull_restore_tick=0;
#endif
    for (int i = 0; i < actors.count; ++i) last_health[i] = -999;
#ifdef MR64_FIRE_PROBE
    uint32_t previous_zone_samples=0;
#endif
#ifdef MR64_FACTORY_PROBE
    uint32_t captured_production=0;
#endif
#ifdef MR64_DEPTH_PROBE
    uint8_t *depth_captures=calloc((size_t)actors.count,1);
#endif
    uint32_t logic_total = 0, logic_worst = 0, logic_ticks=0, frame_total = 0, frame_worst = 0, frames = 0;
#ifdef MR64_AV
    av_init();
#ifndef MR64_HALLS_COMPLETION
    av_request(0,1,0);
#endif
#endif
#ifdef MR64_PROFILE
    profile_start();
#ifdef MR64_PIPELINED_PROFILE
    profile_pipeline();
#endif
#endif
    int last_score = -1;
    int last_deaths = 0;
    float stage = 0;
    render_clock_t draw_clock={0};
    input_t in;
#ifdef MR64_PAK_PROBE
    joypad_init();
    for (int i=0;i<120;++i) { joypad_poll(); wait_ms(16); }
    // Four-byte legacy mode keeps the Temple fixture unchanged. An optional
    // five-word record supplies mode/input cursor/score/treasure/copy count.
    uint32_t pak_settings[5]={1,24000,6700,7,1};
    bool custom_pak_checkpoint=false;
    const int pak_config=dfs_open("pak-probe.bin");
    if (pak_config>=0) {
        const int config_size=dfs_size(pak_config);
        if (config_size!=4 && config_size!=(int)sizeof pak_settings)
            harness_done("fail Pak probe configuration size");
        custom_pak_checkpoint=config_size==(int)sizeof pak_settings;
        if (dfs_read(pak_settings,1,config_size,pak_config)!=config_size)
            harness_done("fail Pak probe configuration");
        dfs_close(pak_config);
    }
    const uint32_t pak_mode=pak_settings[0],pak_tick=pak_settings[1],pak_copies=pak_settings[4];
    if (pak_mode<1 || pak_mode>2 || !pak_tick || pak_tick>=replay.ticks ||
        pak_settings[2]>INT32_MAX || pak_settings[3]>(uint32_t)actors.treasure_total ||
        !pak_copies || pak_copies>2) harness_done("fail Pak probe settings");
    #ifdef MR64_PAK_SENTINEL
    music_io_hold(true); pak_sentinel(pak_mode==1); music_io_hold(false);
    #endif
    if (pak_mode==2) {
        uint32_t generation;
        music_io_hold(true);
        const pak_result_t result=pak_load(&save_state,&generation);
        if (result!=PAK_OK || events.points!=(int)pak_settings[2] || !events.checkpoint ||
            actors.treasure!=(int)pak_settings[3] || (custom_pak_checkpoint && generation!=pak_copies))
            harness_done("fail reboot Pak load");
        #ifdef MR64_PAK_SENTINEL
        pak_sentinel(false);
        #endif
        music_reset(); effects_loaded(&player,&actors,&campaign);
        music_room(player.room); music_io_hold(false);
        replay.next=pak_tick; stage=campaign.seconds;
        debugf("MR64 pak reboot generation=%lu input_tick=%lu score=%d hats=%d stage=%.6f\n",
               (unsigned long)generation,(unsigned long)replay.next,events.points,campaign.lives,stage);
        if (custom_pak_checkpoint) debugf("MR64 pak checkpoint rope=%d copies=%lu\n",player.rope,(unsigned long)pak_copies);
    }
#endif
#ifdef MR64_RESTART_PROBE
    bool restarted = false;
#else
    bool restarted = true;
#endif
    if (restarted) {
        trace(replay.next+1, stage, &player, &level.world, &events, &actors, &campaign);
        for (int i = 0; i < actors.count; ++i) if (actors.list[i].def->name[0])
            debugf("MR64E %lu %.16s %.6f\n", (unsigned long)(replay.next+1),actors.list[i].def->name, actors.list[i].health);
    }
#ifdef MR64_PARTICLE_PROBE
    particles_trace(&particles,replay.next+1,debugf);
#endif
#if defined(MR64_LAIR_COMPLETION) || defined(MR64_RAT_COMPLETION) || defined(MR64_MONKEY_COMPLETION)
    int boss_entry_score=-1;
    bool earned_award=false;
#endif
#if defined(MR64_CIRCUS_FINISH) || defined(MR64_CIRCUS_ALTERNATE)
    const actor_t *king=NULL;
    for (int i=0;i<actors.count;++i) if (!strcmp(actors.list[i].def->name,"KINGG")) king=&actors.list[i];
    if (!king || !king->area || king->health!=10) harness_done("fail Circus king setup");
    int arena_score=-1,hammer_hits=0;
    uint32_t last_contact_tick=0;
    float king_health=king->health;
    bool king_award=false;
#endif
#ifdef MR64_CIRCUS_GONG
    const actor_t *ball=NULL;
    int west_gate=-1;
    bool hit_ramp=false;
    for (int i=0;i<actors.count;++i)
        if (!strcmp(actors.list[i].def->name,"TOSSBLOK")) ball=&actors.list[i];
    for (int i=0;i<events.object_count;++i)
        if (events.objects[i].id==0x6ed3b98eu) west_gate=i;  // WLINK
    if (!ball || west_gate<0 || !events.enabled[west_gate]) harness_done("fail Circus launcher setup");
#ifdef MR64_CIRCUS_SHAFT
    int south_gate=-1, east_gate=-1;
    const actor_t *guard=NULL;
    bool hit_south=false, hit_east=false, rode_elevator=false;
#ifdef MR64_CIRCUS_WEST_KEY
    const uint32_t west_key=0xa789e055u;
    bool earned_key=false;
#ifdef MR64_CIRCUS_ARENA
    int block_counter=-1;
    bool raised_blocks=false,reset_blocks=false,cleared_shaft=false;
    for (int i=0;i<events.object_count;++i) if (events.objects[i].id==0x5dfe7868u) block_counter=i;
    if (block_counter<0 || events.counter[block_counter]) harness_done("fail initial Circus block counter");
#endif
    if (inventory_stock(&events,west_key)) harness_done("fail Circus key already present");
#endif
    for (int i=0;i<events.object_count;++i) {
        if (events.objects[i].id==0x64382bdau) south_gate=i;
        if (events.objects[i].id==0xc58a3470u) east_gate=i;
    }
    for (int i=0;i<actors.count;++i)
        if (!strcmp(actors.list[i].def->name,"SQGLEN")) guard=&actors.list[i];
    if (!guard || south_gate<0 || east_gate<0 || !events.enabled[south_gate] || !events.enabled[east_gate])
        harness_done("fail Circus guard and gate setup");
#endif
#endif
#ifdef MR64_MONKEY_SOCKET
    const uint32_t arrow_id=0xb35f0dd1; // TWOARRO
    const uint32_t socket_ids[]={0xe0c7537a,0x40122219,0x3d121d60}; // TARB, TLIZ1, TLIZ2
    int socket_targets[3];
    bool collected_arrow=false, installed_arrow=false;
    for (unsigned i=0;i<3;++i) {
        socket_targets[i]=-1;
        for (int j=0;j<events.object_count;++j)
            if (events.objects[j].id==socket_ids[i]) socket_targets[i]=j;
        if (socket_targets[i]<0 || events.enabled[socket_targets[i]]) harness_done("fail Monkey socket starting targets");
    }
    if (inventory_stock(&events,arrow_id)) harness_done("fail Monkey starting inventory");
#endif
#ifdef MR64_HUD_SWIM_ROUTE
    bool swim_depleted=false;
#endif
#ifdef MR64_DRAGONFLY_FINISH
    const char *water_enemies[]={"BIGMIKE","MMIKE0","MMIKE1","LMIKE0","LMIKE1","LMIKE2","LMIKE3","LMIKE4","LMIKE5"};
    unsigned water_defeats=0;
#endif
    while (replay_next(&replay, &in)) {
        const uint32_t t0 = (uint32_t)get_ticks_us();
#if defined(MR64_PREFIX_PROBE) && defined(MR64_AV) && !defined(MR64_HUD_SWIM_ROUTE) && !defined(MR64_RAT_COMPLETION) && !defined(MR64_HALLS_COMPLETION) && !defined(MR64_MONKEY_SOCKET) && !defined(MR64_CIRCUS_SHAFT) && !defined(MR64_CIRCUS_ALTERNATE)
        // Retain a late view of the behavior the prefix actually tests. Leave
        // enough updates for the paired PCM window to finish before stopping.
        for(unsigned sample=1;sample<4;++sample)
            if(replay.next==(sample==3 && replay.ticks>600 ? replay.ticks-150 : sample*replay.ticks/4))
                av_request((int)sample,replay.next+1,stage);
#endif
        TIMED(PROF_PARTICLES,if (!particles_tick(&particles,&player,in.dt)) harness_done("fail particles"));
        TIMED(PROF_PLAYER,player_tick(&player, &level.world, &in));
        TIMED(PROF_EVENTS,events_tick(&events, in.dt, player.p));
#ifdef MR64_DEPTH_PROBE
        actors_audit_hits(&actors,replay.next+1,debugf);
#endif
        TIMED(PROF_ACTORS,actors_tick(&actors, &level.world, &player, &events, in.dt));
        TIMED(PROF_CAMPAIGN,campaign_tick(&campaign, &player, &level.world, in.dt, actors.treasure, actors.treasure_total));
#ifdef MR64_DRAGONFLY_FINISH
        if (water_defeats!=0x1ff && !strncmp(level.world.rooms[player.room].name,"BMIKES",6)) {
            for (int i=0;i<actors.count;++i) {
                const actor_t *a=&actors.list[i];
                if (!a->generation || a->health>0) continue;
                for (unsigned j=0;j<9;++j)
                    if (!strcmp(a->def->name,water_enemies[j])) water_defeats|=1u<<j;
            }
        }
#endif
        TIMED(PROF_ANIMATION,objects_step_animations(&objects, in.dt, player.seen, player.seen_count));
        step_scene_lights(&player,&events,in.dt);
        TIMED(PROF_FACTORIES,if (!factories_tick(&factories)) harness_done("fail factory occupied"));
#ifdef MR64_TORCH_PROBE
        if (replay.next==600 || replay.next==1200 || replay.next==1250)
            for (int i=0;i<objects.bodies->count;++i) if (objects.bodies->list[i].inst->flags & 0xfcu) {
                const xform_t *x=&objects.bodies->list[i].now;
                debugf("MR64POSE %lu %d",(unsigned long)(replay.next+1),i);
                for (int k=0;k<9;++k) debugf(" %.6f",x->r[k]);
                for (int k=0;k<3;++k) debugf(" %.6f",x->t[k]);
                debugf("\n");
            }
#endif
#ifdef MR64_FACTORY_PROBE
        for (int i=0;i<actors.count;++i) {
            const actor_t *a=&actors.list[i];
            if (!a->generation || (a->death_remaining<=0 && a->generation<=1 && a->def->kind!=ACTOR_MOVABLE && !(a->def->flags&ACTOR_TEMPLATE))) continue;
            debugf("MR64L %lu %d %lu %d %d %d %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f\n",
                   (unsigned long)(replay.next+1),i,(unsigned long)a->generation,a->alive,events.enabled[a->def->event],
                   actors_children_enabled(&events,a->def->event),a->death_remaining,a->death_elapsed,
                   a->p[0],a->p[1],a->p[2],a->v[0],a->v[1],a->v[2],a->yaw,a->health,a->pitch,a->pitch_rate,a->yaw_rate);
        }
#endif
#ifdef MR64_PARTICLE_PROBE
        particles_trace(&particles,replay.next+1,debugf);
#elif defined(MR64_WATER_BUBBLES)
        if (replay.next % 30 == 0) {
            particles_trace(&particles,replay.next+1,debugf);
            debugf("MR64 disc tick=%lu stock=%lu\n", (unsigned long)replay.next+1,
                   (unsigned long)inventory_stock(&events,0xe9944b4cu));
            for (unsigned i=0;i<scene_lights.count;++i) {
                const scene_light_def_t *definition=&scene_lights.defs[i];
                if (!(definition->flags & SCENE_LIGHT_CARRIER)) continue;
                const scene_light_state_t *state=&scene_lights.states[i];
                const float *position=state->candidate.light.position;
                debugf("MR64 carrier tick=%lu event=%u enabled=%u active=%u fraction=%.6f xyz=%.6f,%.6f,%.6f\n",
                    (unsigned long)replay.next+1,definition->event,events.enabled[definition->event],
                    state->candidate.active,state->fraction,position[0],position[1],position[2]);
            }
        }
#endif
        TIMED(PROF_EFFECTS,effects_tick(&objects,&player,&events,&actors,&campaign,in.dt));
#ifdef MR64_ORIENTATION_PROBE
        if (!orientation_restored && player.water_mode && fabsf(player.pitch-player.swim_pitch)>.1f) {
            music_io_hold(true);
            uint8_t *saved=malloc(SNAPSHOT_MAX),*again=malloc(SNAPSHOT_MAX);
            if (!saved || !again) harness_done("fail orientation snapshot memory");
            const float camera=player.pitch,body=player.swim_pitch;
            const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
            session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
            if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) ||
                snapshot_write(&save_state,1,again,SNAPSHOT_MAX)!=bytes || memcmp(saved,again,bytes))
                harness_done("fail orientation snapshot restore");
            debugf("MR64 orientation snapshot tick=%lu bytes=%lu camera=%.9g body=%.9g features=%u\n",
                   (unsigned long)(replay.next+1),(unsigned long)bytes,camera,body,saved[39]);
            free(saved);free(again);orientation_restored=true;
            music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
        }
#endif
#ifdef MR64_WATER_WHEEL_PROBE
        if (!drowning_restored && player.air==0 && player.health>0 && player.health<1 &&
            !strcmp(level.world.rooms[player.room].name,"TANK")) {
            music_io_hold(true);
            uint8_t *saved=malloc(SNAPSHOT_MAX),*again=malloc(SNAPSHOT_MAX);
            if (!saved || !again) harness_done("fail drowning snapshot memory");
            const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
            session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
            if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) ||
                snapshot_write(&save_state,1,again,SNAPSHOT_MAX)!=bytes || memcmp(saved,again,bytes))
                harness_done("fail drowning snapshot restore");
            free(saved);free(again);drowning_restored=true;
            music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
            debugf("MR64 drowning snapshot tick=%lu bytes=%lu health=%.9g air=%.9g\n",
                   (unsigned long)(replay.next+1),(unsigned long)bytes,player.health,player.air);
        }
#endif
#ifdef MR64_GUARD_PROBE
        bool guard_hurt=false;
        for (int i=0;i<actors.count;++i) {
            const actor_t *a=&actors.list[i];
            if (!strcmp(a->def->name,"SKG_GUARD") && a->alive && a->health>0 && a->health<a->def->health-1)
                guard_hurt=true;
        }
        if (!guard_restored && guard_hurt) {
            music_io_hold(true);
            uint8_t *saved=malloc(SNAPSHOT_MAX),*again=malloc(SNAPSHOT_MAX);
            if (!saved || !again) harness_done("fail guard snapshot memory");
            const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
            session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
            if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) ||
                snapshot_write(&save_state,1,again,SNAPSHOT_MAX)!=bytes || memcmp(saved,again,bytes))
                harness_done("fail guard snapshot restore");
            free(saved);free(again);guard_restored=true;
            music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
            debugf("MR64 guard snapshot tick=%lu bytes=%lu\n",(unsigned long)(replay.next+1),(unsigned long)bytes);
        }
#endif
#ifdef MR64_MODEL_FACE_PROBE
        if (!model_restored && !strcmp(level.world.rooms[player.room].name,"BOOJUMP") &&
            player.p[1]>-3.1f && player.p[2]>45.15f && player.p[2]<45.55f) {
            music_io_hold(true);
            uint8_t *saved=malloc(SNAPSHOT_MAX),*again=malloc(SNAPSHOT_MAX);
            if (!saved || !again) harness_done("fail model snapshot memory");
            const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
            session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
            if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) ||
                snapshot_write(&save_state,1,again,SNAPSHOT_MAX)!=bytes || memcmp(saved,again,bytes))
                harness_done("fail model snapshot restore");
            free(saved);free(again);model_restored=true;
            music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
            debugf("MR64 model snapshot tick=%lu bytes=%lu\n",(unsigned long)(replay.next+1),(unsigned long)bytes);
        }
#endif
#ifdef MR64_ROPE_PROBE
        if (player.rope>=0) {
            rope_was_attached=true;++rope_attached_ticks;
            if (!rope_restored && rope_attached_ticks==30) {
                const int rope=player.rope;
                music_io_hold(true);
                uint8_t *saved=malloc(SNAPSHOT_MAX),*again=malloc(SNAPSHOT_MAX);
                if (!saved || !again) harness_done("fail rope snapshot memory");
                const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
                session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
                if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) || player.rope!=rope ||
                    snapshot_write(&save_state,1,again,SNAPSHOT_MAX)!=bytes || memcmp(saved,again,bytes))
                    harness_done("fail attached rope snapshot restore");
                free(saved);free(again);rope_restored=true;rope_restore_tick=replay.next+1;
                music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
                debugf("MR64 rope snapshot tick=%lu bytes=%lu rope=%d\n",
                    (unsigned long)(replay.next+1),(unsigned long)bytes,rope);
            }
        } else if (rope_was_attached && !rope_release_tick) rope_release_tick=replay.next+1;
#endif
#ifdef MR64_CONVEYOR_PROBE
        if (!conveyor_restore_tick && !strcmp(level.world.rooms[player.room].name,"CONVOY") &&
            player.p[0]>125 && player.p[0]<128 && player.p[1]>35) {
            music_io_hold(true);
            uint8_t *saved=malloc(SNAPSHOT_MAX),*again=malloc(SNAPSHOT_MAX);
            if (!saved || !again) harness_done("fail conveyor snapshot memory");
            const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
            session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
            if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) ||
                snapshot_write(&save_state,1,again,SNAPSHOT_MAX)!=bytes || memcmp(saved,again,bytes))
                harness_done("fail conveyor snapshot restore");
            free(saved);free(again);conveyor_restore_tick=replay.next+1;
            music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
            debugf("MR64 conveyor snapshot tick=%lu bytes=%lu\n",
                   (unsigned long)(replay.next+1),(unsigned long)bytes);
        }
#endif
#ifdef MR64_APPEARANCE_PROBE
        for (int k=0;k<2;++k) {
            const uint32_t id=k ? 0x5a9d7b22u : 0xf6dce3c7u;
            if (appearance_restored&(1u<<k)) continue;
            int event=-1;
            for (int j=0;j<events.object_count;++j) if (events.objects[j].id==id) event=j;
            if (event<0) harness_done("fail missing appearance target");
            if (!events.enabled[event]) continue;
            music_io_hold(true);
            uint8_t *saved=malloc(SNAPSHOT_MAX),*again=malloc(SNAPSHOT_MAX);
            if (!saved || !again) harness_done("fail appearance snapshot memory");
            const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
            session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
            if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) || !events.enabled[event] ||
                snapshot_write(&save_state,1,again,SNAPSHOT_MAX)!=bytes || memcmp(saved,again,bytes))
                harness_done("fail appearance snapshot restore");
            free(saved);free(again);appearance_restored|=1u<<k;
            music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
            debugf("MR64 appearance snapshot tick=%lu bytes=%lu target=%08lx\n",
                   (unsigned long)(replay.next+1),(unsigned long)bytes,(unsigned long)id);
        }
#endif
#ifdef MR64_T2_PROBE
        if (!skull_restore_tick && !strcmp(level.world.rooms[player.room].name,"SKBROOM")) {
            int alive=0,dead=0;
            for (int i=0;i<actors.count;++i) {
                const actor_t *a=&actors.list[i];
                if (strcmp(a->def->name,"SKB0") && strcmp(a->def->name,"SKB1") && strcmp(a->def->name,"SKB2")) continue;
                if (a->alive) ++alive; else ++dead;
            }
            if (alive && dead) {
                music_io_hold(true);
                uint8_t *saved=malloc(SNAPSHOT_MAX),*again=malloc(SNAPSHOT_MAX);
                if (!saved || !again) harness_done("fail skull snapshot memory");
                const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
                session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
                if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) ||
                    snapshot_write(&save_state,1,again,SNAPSHOT_MAX)!=bytes || memcmp(saved,again,bytes))
                    harness_done("fail skull snapshot restore");
                free(saved);free(again);skull_restore_tick=replay.next+1;
                music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
                debugf("MR64 skull snapshot tick=%lu bytes=%lu alive=%d dead=%d\n",
                       (unsigned long)(replay.next+1),(unsigned long)bytes,alive,dead);
            }
        }
#endif
#ifdef MR64_INVENTORY_PROBE
#ifdef MR64_RING_PROBE
        if (!inventory_restored && !strcmp(level.world.rooms[player.room].name,"MAZER")) {
            // FNV ID of HDKEY1: restore inside the first consuming lock,
            // before the second key is spent or the brass ring is collected.
            const bool has_key=inventory_stock(&events,0x43113323u)==1;
#else
        if (!inventory_restored && !strcmp(level.world.rooms[player.room].name,"ENDOR")) {
            bool has_key=false;
            for (int i=0;i<actors.pickup_count;++i) if (actors.taken[i] && actors.pickups[i].points==0 &&
                !strcmp(level.world.rooms[actors.pickups[i].room].name,"ENDOR")) has_key=true;
#endif
            if (has_key) {
                music_io_hold(true);
                uint8_t *saved=malloc(SNAPSHOT_MAX),*again=malloc(SNAPSHOT_MAX);
                if (!saved || !again) harness_done("fail inventory snapshot memory");
                const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
                session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
                if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) ||
                    snapshot_write(&save_state,1,again,SNAPSHOT_MAX)!=bytes || memcmp(saved,again,bytes))
                    harness_done("fail inventory snapshot restore");
                free(saved);free(again);inventory_restored=true;
                music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
                debugf("MR64 inventory snapshot tick=%lu bytes=%lu\n",(unsigned long)(replay.next+1),(unsigned long)bytes);
            }
        }
#endif
#ifdef MR64_BUMPER_PROBE
#ifndef MR64_BUMPER_ROOM
#define MR64_BUMPER_ROOM "BOPPER"
#endif
        if (!bumper_restored) for (int i=0;i<events.bumper_count;++i) {
            const int event=events.bumpers[i].event;
            if (!events.counter[event] || strcmp(level.world.rooms[events.objects[event].room].name,MR64_BUMPER_ROOM)) continue;
            music_io_hold(true);
            uint8_t *saved=malloc(SNAPSHOT_MAX),*restored=malloc(SNAPSHOT_MAX);
            if (!saved || !restored) harness_done("fail bumper snapshot memory");
            const size_t bytes=snapshot_write(&save_state,1,saved,SNAPSHOT_MAX);
            session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
            if (!bytes || !snapshot_read(&save_state,saved,bytes,NULL) ||
                snapshot_write(&save_state,1,restored,SNAPSHOT_MAX)!=bytes || memcmp(saved,restored,bytes))
                harness_done("fail bumper snapshot restore");
            free(saved);free(restored);
            music_reset();effects_loaded(&player,&actors,&campaign);music_room(player.room);music_io_hold(false);
            bumper_restored=true;
            debugf("MR64 bumper snapshot tick=%lu bytes=%lu event=%d serial=%ld\n",
                (unsigned long)(replay.next+1),(unsigned long)bytes,event,(long)events.counter[event]);
            break;
        }
#endif
        TIMED(PROF_MUSIC,music_room(player.room); music_pump());
        stage += in.dt;
        const uint32_t logic_us = (uint32_t)get_ticks_us() - t0;
        logic_total += logic_us;
        ++logic_ticks;
        if (logic_us > logic_worst) logic_worst = logic_us;
#ifdef MR64_PAK_PROBE
        if (pak_mode==1 && replay.next==pak_tick) {
            const uint32_t io_start=(uint32_t)get_ticks_us();
            uint32_t generation=0,loaded=0;
            music_io_hold(true);
            for (uint32_t copy=0;copy<pak_copies;++copy)
                if (pak_save(&save_state,&generation)!=PAK_OK) harness_done("fail checkpoint Pak save");
            uint8_t *saved=malloc(SNAPSHOT_MAX),*restored=malloc(SNAPSHOT_MAX);
            const size_t bytes=snapshot_write(&save_state,generation,saved,SNAPSHOT_MAX);
            xform_t *poses=malloc((size_t)objects.bodies->count*sizeof(xform_t));
            for (int i=0;i<objects.bodies->count;++i) poses[i]=objects.bodies->list[i].now;
            session_restart(&level.world,&events,&actors,&objects.animations,&campaign,&player);
            if (pak_load(&save_state,&loaded)!=PAK_OK || loaded!=generation || !bytes ||
                snapshot_write(&save_state,loaded,restored,SNAPSHOT_MAX)!=bytes || memcmp(saved,restored,bytes))
                harness_done("fail checkpoint Pak round-trip");
            for (int i=0;i<objects.bodies->count;++i)
                if (memcmp(&poses[i],&objects.bodies->list[i].now,sizeof(xform_t)))
                    harness_done("fail checkpoint Pak transforms");
            free(saved); free(restored); free(poses);
            #ifdef MR64_PAK_SENTINEL
            pak_sentinel(false);
            #endif
            music_reset(); effects_loaded(&player,&actors,&campaign);
            music_room(player.room); music_io_hold(false);
            debugf("MR64 pak roundtrip generation=%lu bytes=%lu score=%d treasure=%d hats=%d io_us=%lu\n",
                   (unsigned long)generation,(unsigned long)bytes,events.points,actors.treasure,campaign.lives,
                   (unsigned long)((uint32_t)get_ticks_us()-io_start));
        }
#endif
        if (!restarted) {
            if (replay.next == 24000) {
                harness_dump_at(harness_frame_number());
                draw(&level, &objects, &player, &viewport, &events, &actors, &campaign, false, false);
                const int earned = events.points;
                const int treasure = actors.treasure;
                const bool checkpoint = events.checkpoint;
                session_restart(&level.world, &events, &actors, &objects.animations, &campaign, &player);
                music_reset();
                effects_reset(&player,&actors);
#ifdef MR64_SOUND_FACTORY_PROBE
    effects_audit_factories(true);
#endif
                music_room(player.room);
                bool fresh = earned > 0 && treasure > 0 && checkpoint && events.points == 0 && campaign.lives == 3 &&
                             actors.treasure == 0 && !events.checkpoint && !events.complete && campaign.seconds == 0;
                for (int i = 0; i < actors.count; ++i) fresh &= actors.list[i].health == actors.list[i].def->health;
                if (!fresh) harness_done("fail restart state");
                debugf("MR64 restart earned=%d treasure=%d checkpoint=%d score=%d hats=%d fresh=1\n",
                       earned, treasure, checkpoint, events.points, campaign.lives);
                replay.next = 0; stage = 0; restarted = true;
                logic_total = 0; logic_worst = 0; logic_ticks=0; frame_total = 0; frame_worst = 0; frames = 0;
                trace(1, stage, &player, &level.world, &events, &actors, &campaign);
                for (int i = 0; i < actors.count; ++i) if (actors.list[i].def->name[0])
                    debugf("MR64E 1 %.16s %.6f\n", actors.list[i].def->name, actors.list[i].health);
            } else if (!(replay.next & 1)) {
                draw(&level, &objects, &player, &viewport, &events, &actors, &campaign, false, false);
            }
            continue;
        }
        trace(replay.next + 1, stage, &player, &level.world, &events, &actors, &campaign);
        bool capture = replay.next == 1 || events.complete || campaign.deaths != last_deaths;
#ifdef MR64_SWIM_PROBE
        capture|=replay.next==1350 || replay.next==1450 || replay.next==1700 || replay.next==2050 || replay.next==replay.ticks;
        capture|=replay.next==3000 || replay.next==3300 || replay.next==3600;
        capture|=replay.next==4800 || replay.next==5000 || replay.next==5200;
#endif
#ifdef MR64_MODEL_FACE_PROBE
        capture|=!strcmp(level.world.rooms[player.room].name,"BOOJUMP") && replay.next%25==0;
#endif
#ifdef MR64_WATER_WHEEL_PROBE
        capture|=(!strcmp(level.world.rooms[player.room].name,"BOOJUMP") ||
                   !strcmp(level.world.rooms[player.room].name,"TANK")) && replay.next%25==0;
#endif
#ifdef MR64_APPEARANCE_PROBE
        capture|=(!strcmp(level.world.rooms[player.room].name,"MZENTER") ||
                  !strcmp(level.world.rooms[player.room].name,"MCWEST")) && replay.next%100==0;
        capture|=!strcmp(level.world.rooms[player.room].name,"ENDOR") && replay.next>26000 && replay.next%50==0;
#endif
#ifdef MR64_ROPE_PROBE
        capture|=(player.rope>=0 && replay.next%10==0) || replay.next+1==rope_release_tick || replay.next+1==rope_restore_tick;
#endif
#ifdef MR64_CONVEYOR_PROBE
        capture|=(!strcmp(level.world.rooms[player.room].name,"CONVOY") && replay.next%25==0) ||
                  replay.next+1==conveyor_restore_tick;
#endif
#ifdef MR64_T2_PROBE
        capture|=replay.next+1==skull_restore_tick ||
                  (!strcmp(level.world.rooms[player.room].name,"SKBROOM") && replay.next%100==0);
#endif
#ifdef MR64_GUARD_PROBE
        capture|=!strcmp(level.world.rooms[player.room].name,"HDKEE") && replay.next%100==0;
#endif
#ifdef MR64_INVENTORY_PROBE
        capture|=replay.next==7355 || replay.next==8900 || replay.next==10000 || replay.next==10250;
#endif
#ifdef MR64_RING_PROBE
        capture|=(!strcmp(level.world.rooms[player.room].name,"MZRIGHT") ||
                   !strcmp(level.world.rooms[player.room].name,"MAZER")) && replay.next%25==0;
#endif
#ifdef MR64_WRAPPED_BUMPER_PROBE
        capture|=!strcmp(level.world.rooms[player.room].name,"FUNNEL") && replay.next%25==0;
#elif defined(MR64_BUMPER_PROBE)
        capture|=replay.next>=5500 && replay.next%100==0;
#endif
#ifdef MR64_FIRE_PROBE
        capture|=events.damage_samples>0 && previous_zone_samples==0;
        previous_zone_samples=events.damage_samples;
#endif
#ifdef MR64_TORCH_PROBE
        capture|=replay.next==600 || replay.next==1200;
#endif
        if (campaign.deaths != last_deaths) {
            debugf("MR64 regeneration tick=%lu hats=%d deaths=%d pos=%.6f,%.6f,%.6f health=%.4f\n",
                   (unsigned long)(replay.next + 1), campaign.lives, campaign.deaths,
                   player.p[0], player.p[1], player.p[2], player.health);
            last_deaths = campaign.deaths;
        }
        for (int i = 0; i < actors.count; ++i) {
            const actor_t *a = &actors.list[i];
            if (a->def->name[0] && a->health != last_health[i]) {
                debugf("MR64E %lu %.16s %.6f\n", (unsigned long)(replay.next + 1), a->def->name, a->health);
                last_health[i] = a->health;
            }
#ifdef MR64_RAT_COMPLETION
            if (!strcmp(a->def->name,"BOSSRAT") && a->health<a->def->health && a->alive)
                av_request(2,replay.next+1,stage);
#endif
            if (!hit_captured[i] && a->health < a->def->health && a->alive) {
                capture = true;
                hit_captured[i] = true;
#ifdef MR64_AV
#if !defined(MR64_PREFIX_PROBE) && !defined(MR64_HUD_ROUTE)
#ifdef MR64_T2_AV
                if (!strcmp(a->def->name,"SKB0") || !strcmp(a->def->name,"SKB1") || !strcmp(a->def->name,"SKB2"))
                    av_request(2,replay.next+1,stage);
                else av_request(1,replay.next+1,stage);
#elif defined(MR64_CAT_AV)
                if (!strcmp(a->def->name,"JAG0") || !strcmp(a->def->name,"JAG1") || !strcmp(a->def->name,"JAG2"))
                    av_request(2,replay.next+1,stage);
                else av_request(1,replay.next+1,stage);
#else
                if (!memcmp(a->def->name,"GOG",4)) av_request(2,replay.next+1,stage);
                else av_request(1,replay.next+1,stage);
#endif
#endif
#endif
            }
        }
#ifdef MR64_HALLS_COMPLETION
        if (!strncmp(level.world.rooms[player.room].name,"WSTART",8))
            av_request(0,replay.next+1,stage);
        if (events.points>last_score) {
            if (events.points==17500) av_request(1,replay.next+1,stage);
            if (events.points==20500) av_request(2,replay.next+1,stage);
            if (events.points==31500) av_request(3,replay.next+1,stage);
        }
#endif
#ifdef MR64_RAT_COMPLETION
        if (!strncmp(level.world.rooms[player.room].name,"PURDIE",8) && events.points>last_score)
            av_request(1,replay.next+1,stage);
        if (earned_award) av_request(3,replay.next+1,stage);
#endif
        const bool changed = events.points != last_score;
#if defined(MR64_LAIR_COMPLETION) || defined(MR64_RAT_COMPLETION) || defined(MR64_MONKEY_COMPLETION)
#ifdef MR64_RAT_COMPLETION
        const char *boss_room="RBOSS";
#elif defined(MR64_MONKEY_COMPLETION)
        const char *boss_room="TAYCRIB";
#else
        const char *boss_room="HBOSS";
#endif
        if (!strncmp(level.world.rooms[player.room].name,boss_room,8)) {
            if (boss_entry_score<0) boss_entry_score=events.points;
            if (events.points-last_score==5000) earned_award=true;
        }
#endif
#ifdef MR64_AV
#if !defined(MR64_PREFIX_PROBE) && !defined(MR64_HUD_ROUTE)
        if (events.complete) av_request(3,replay.next+1,stage);
#endif
#endif
#if defined(MR64_CIRCUS_FINISH) || defined(MR64_CIRCUS_ALTERNATE)
        const char *boss_room=level.world.rooms[player.room].name;
        if (!strncmp(boss_room,"KGROOM",6)) {
            if (arena_score<0) arena_score=events.points;
            if (king->health<king_health) {
                if (replay.next-last_contact_tick>60) ++hammer_hits;
                last_contact_tick=replay.next;
                king_health=king->health;
                debugf("MR64 Circus hammer pass=%d tick=%lu health=%.4f\n",hammer_hits,
                       (unsigned long)replay.next,king_health);
#ifdef MR64_CIRCUS_ALTERNATE
                if (hammer_hits==1) av_request(1,replay.next+1,stage);
                if (hammer_hits==4) av_request(2,replay.next+1,stage);
#else
                av_request(2,replay.next+1,stage);
#endif
            }
            if (hammer_hits==MR64_EXPECTED_HAMMER_PASSES && !king->alive && events.points==arena_score+5000) king_award=true;
        }
        if (king_award && !strncmp(boss_room,"ENDIT",8)) av_request(3,replay.next+1,stage);
#endif
#ifdef MR64_CIRCUS_GONG
        if (!hit_ramp && !events.enabled[west_gate] && ball->p[2]>126) {
            hit_ramp=true;
            debugf("MR64 Circus west gong tick=%lu ball=%.4f,%.4f,%.4f\n",
                   (unsigned long)replay.next,ball->p[0],ball->p[1],ball->p[2]);
        }
#ifdef MR64_CIRCUS_SHAFT
#ifndef MR64_CIRCUS_ARENA
        if (hit_ramp) av_request(1,replay.next+1,stage);
#endif
        if (!hit_south && !events.enabled[south_gate]) {
            if (!hit_ramp || !events.enabled[east_gate]) harness_done("fail Circus south shot order");
            hit_south=true;
            debugf("MR64 Circus south gong tick=%lu\n",(unsigned long)replay.next);
        }
        if (!hit_east && !events.enabled[east_gate]) {
            if (!hit_south) harness_done("fail Circus east shot order");
            hit_east=true;
            debugf("MR64 Circus east gong tick=%lu\n",(unsigned long)replay.next);
        }
        const char *circus_room=level.world.rooms[player.room].name;
        if (hit_east && !strncmp(circus_room,"SQUIRTUP",8) && !guard->alive && player.p[1]>9) {
            rode_elevator=true;
#ifndef MR64_CIRCUS_ARENA
            av_request(2,replay.next+1,stage);
#endif
        }
#ifdef MR64_CIRCUS_WEST_KEY
        if (!earned_key && inventory_stock(&events,west_key)) {
            if (!rode_elevator || strncmp(circus_room,"LAVA",8)) harness_done("fail Circus key origin");
            earned_key=true;
            debugf("MR64 Circus earned west key tick=%lu\n",(unsigned long)replay.next);
#ifdef MR64_CIRCUS_ARENA
            av_request(1,replay.next+1,stage);
#else
            av_request(3,replay.next+1,stage);
#endif
        }
#ifdef MR64_CIRCUS_ARENA
        if (earned_key && !strncmp(circus_room,"HELP",8) && events.counter[block_counter]==7) {
            raised_blocks=true;
#ifndef MR64_CIRCUS_FINISH
            av_request(2,replay.next+1,stage);
#endif
        }
        if (raised_blocks && !events.counter[block_counter]) reset_blocks=true;
        if (reset_blocks && !strncmp(circus_room,"GONE2",8) && player.p[1]>30) cleared_shaft=true;
#ifndef MR64_CIRCUS_FINISH
        if (cleared_shaft && !strncmp(circus_room,"KGROOM",8)) av_request(3,replay.next+1,stage);
#endif
#endif
#else
        if (rode_elevator && !strncmp(circus_room,"THWACK",8) && player.p[1]>9)
            av_request(3,replay.next+1,stage);
#endif
#endif
#endif
#ifdef MR64_MONKEY_SOCKET
        const char *room_name=level.world.rooms[player.room].name;
        if (!strncmp(room_name,"HUBEAST",sizeof level.world.rooms[0].name)) av_request(1,replay.next+1,stage);
        if (!strncmp(room_name,"GLASSES",sizeof level.world.rooms[0].name) && inventory_stock(&events,arrow_id)==1) {
            if (!collected_arrow) debugf("MR64 Monkey collected arrow tick=%lu\n",(unsigned long)replay.next);
            collected_arrow=true;
            av_request(2,replay.next+1,stage);
        }
        if (collected_arrow && !strncmp(room_name,"TOOTHBAR",sizeof level.world.rooms[0].name) && !inventory_stock(&events,arrow_id) &&
            events.enabled[socket_targets[0]] && events.enabled[socket_targets[1]] && events.enabled[socket_targets[2]]) {
            if (!installed_arrow) debugf("MR64 Monkey installed arrow tick=%lu\n",(unsigned long)replay.next);
            installed_arrow=true;
            av_request(3,replay.next+1,stage);
        }
#elif defined(MR64_HUD_SWIM_ROUTE)
        if (player.water_mode && player.air<.9f) av_request(1,replay.next+1,stage);
        if (player.water_mode && player.air<.65f) {
            swim_depleted=true;
            av_request(2,replay.next+1,stage);
        }
        if (swim_depleted && !player.water_mode && player.air>=1)
            av_request(3,replay.next+1,stage);
#elif defined(MR64_TREASURE_BURST)
        if (actors.treasure==3) av_request(1,replay.next+1,stage);
        if (actors.treasure==6) {
            av_request(2,replay.next+1,stage);
            if (stage>=329.25f) av_request(3,replay.next+1,stage);
        }
#elif defined(MR64_HUD_ROUTE)
        if (actors.treasure>0) av_request(1,replay.next+1,stage);
        if (player.health>0 && player.health<.3f) av_request(2,replay.next+1,stage);
        if (events.checkpoint) av_request(3,replay.next+1,stage);
#endif
        if (changed && !score_captured[player.room]) {
            capture = true;
            score_captured[player.room] = true;
        }
#ifdef MR64_FACTORY_PROBE
        if (factories.produced!=captured_production) {
            captured_production=factories.produced;
            // Inspection camera only: the simulated player/seen rooms stay intact.
            for (int i=0;i<actors.count;++i) {
                const actor_t *a=&actors.list[i];
                if (!a->alive || (a->generation<=1 && a->def->kind!=ACTOR_MOVABLE && !(a->def->flags&ACTOR_TEMPLATE))) continue;
                player_t camera=player;
                memcpy(camera.p,a->p,sizeof camera.p);
                camera.p[1]+=.3f;
                camera.p[2]+=a->def->kind==ACTOR_MOVABLE ? 2 : 4;
                camera.yaw=0; camera.pitch=0; camera.room=a->room;
                camera.seen_count=1; camera.seen[0]=a->room;
                debugf("MR64 factory inspection tick=%lu slot=%d frame=%lu camera_only=1\n",
                       (unsigned long)(replay.next+1),i,(unsigned long)harness_frame_number());
                harness_dump_at(harness_frame_number());
                draw(&level,&objects,&camera,&viewport,&events,&actors,&campaign,false,false);
                break;
            }
        }
#endif
#ifdef MR64_PARTICLE_PROBE
        static int particle_captures;
        if (particles.active>=8 && particle_captures<3 && particles.births>=(uint32_t)(8+particle_captures*10)) {
            for (int i=0;i<particles.capacity;++i) if (particles.list[i].remaining>0) {
                const actor_t *a=&particles.list[i].body;
                player_t camera=player;
                memcpy(camera.p,a->p,sizeof camera.p); camera.p[2]+=2; camera.p[1]+=.2f;
                camera.yaw=0; camera.pitch=0; camera.room=a->room; camera.seen_count=1; camera.seen[0]=a->room;
                debugf("MR64 particle inspection tick=%lu frame=%lu camera_only=1 active=%d\n",(unsigned long)(replay.next+1),(unsigned long)harness_frame_number(),particles.active);
                harness_dump_at(harness_frame_number());
                draw(&level,&objects,&camera,&viewport,&events,&actors,&campaign,false,false);
                ++particle_captures; break;
            }
        }
#endif
#ifdef MR64_DEPTH_PROBE
        const float depth_times[]={.2f,.7f,1.4f};
        const float flyer_times[]={.04f,.16f,.32f};
        for (int i=0;i<actors.count;++i) {
            const actor_t *a=&actors.list[i];
            const float *times=a->def->kind==ACTOR_FLYER ? flyer_times : depth_times;
            if (a->alive || a->death_remaining<=0 ||
                depth_captures[i]>=3 || a->death_elapsed<times[depth_captures[i]]) continue;
            player_t camera=player; memcpy(camera.p,a->p,sizeof camera.p);
            const level_room_t *room=&level.world.rooms[a->room];
            const float dx=.5f*(room->min[0]+room->max[0])-a->p[0],dz=.5f*(room->min[2]+room->max[2])-a->p[2];
            const float distance=fmaxf(.001f,sqrtf(dx*dx+dz*dz));
            const float range=fmaxf(2,4*a->def->radius);
            camera.p[0]+=range*dx/distance; camera.p[2]+=range*dz/distance; camera.p[1]+=.05f;
            camera.yaw=atan2f(a->p[0]-camera.p[0],camera.p[2]-a->p[2]); camera.pitch=0; camera.room=a->room;
            camera.seen_count=1; camera.seen[0]=a->room;
            debugf("MR64 depth inspection tick=%lu actor=%d sample=%u frame=%lu camera_only=1\n",
                   (unsigned long)(replay.next+1),i,depth_captures[i],(unsigned long)harness_frame_number());
            objects_audit_depth(&objects,i,replay.next+1);
            harness_dump_at(harness_frame_number());
            draw(&level,&objects,&camera,&viewport,&events,&actors,&campaign,false,false);
            objects_audit_depth(&objects,-1,0); ++depth_captures[i];
        }
#endif
        // Keep draw cadence when recorded logic dt is 24/32 ms as well as 16.
        const bool draw_due=render_clock_step(&draw_clock,in.dt);
#ifdef MR64_ENTRANCE_FRAMES
        if (draw_due || capture) {
            debugf("MR64 entrance tick=%lu frame=%lu room=%.8s pos=%.6f,%.6f,%.6f yaw=%.6f pitch=%.6f\n",
                   (unsigned long)replay.next, (unsigned long)harness_frame_number(),
                   level.world.rooms[player.room].name, player.p[0], player.p[1], player.p[2], player.yaw, player.pitch);
            capture=true;
        }
#endif
        if (draw_due || capture) {
#ifndef MR64_PROFILE
            if (capture) harness_dump_at(harness_frame_number());
#endif
            last_score = events.points;
            const uint32_t frame_us = draw(&level, &objects, &player, &viewport,
                                           &events, &actors, &campaign, false, false);
            frame_total += frame_us;
            if (frame_us > frame_worst) frame_worst = frame_us;
            ++frames;
#ifdef MR64_PROFILE
            profile_step(PROF_DRAW,frame_us,replay.next);
            profile_frame();
#endif
        }
        if (campaign.game_over && !campaign.time_limit) harness_done("fail no hats remaining");
#ifdef MR64_PROFILE
        profile_pace(in.dt,replay.next);
        if (!(replay.next%1000)) profile_progress(replay.next,stage);
#endif
        if (events.complete || campaign_finished(&campaign)) break;
    }
    heap_stats_t heap;
#ifdef MR64_PROFILE
    profile_report();
    debugf("MR64 physics bodies_us=%lu sweep_us=%lu jump_us=%lu\n",(unsigned long)player_time_bodies,
           (unsigned long)player_time_sweep,(unsigned long)player_time_jump);
#endif
#ifdef MR64_AV
    // Retain the real exit state while its final audio window reaches AI.
    const uint32_t tail_start=(uint32_t)get_ticks_us();
    while (!av_complete() && (uint32_t)get_ticks_us()-tail_start<3000000) {
        music_pump();
        wait_ms(1);
    }
    if (!av_complete()) harness_done("fail AV window collection");
#endif
    level_report(&level);
    if(scene_light_cpu_ticks)debugf("MR64 scene_light_cpu ticks=%lu total_us=%llu average_us=%lu\n",
        (unsigned long)scene_light_cpu_ticks,(unsigned long long)scene_light_cpu_us,
        (unsigned long)(scene_light_cpu_us/scene_light_cpu_ticks));
    music_report();
    effects_report();
    debugf("MR64 factories produced=%lu rejected=%lu\n",(unsigned long)factories.produced,(unsigned long)factories.rejected);
    debugf("MR64 zones samples=%lu health_loss=%.7f\n",(unsigned long)events.damage_samples,events.damage_integral);
    sys_get_heap_stats(&heap);
#ifdef MR64_PROFILE
    music_io_hold(true);
#ifndef MR64_STREAM_TRACE
    trace_dump(&level.world);
#endif
#endif
#ifdef MR64_AV
#if defined(MR64_ALTERNATE_EXIT)
    av_dump((const char *[]){"opening","quarter","half","approach"});
#elif defined(MR64_CIRCUS_ALTERNATE)
    av_dump((const char *[]){"opening","first_hammer","last_hammer","exit"});
#elif defined(MR64_CIRCUS_FINISH)
    av_dump((const char *[]){"opening","west_key","hammer","exit"});
#elif defined(MR64_CIRCUS_ARENA)
    av_dump((const char *[]){"opening","west_key","blocks","arena"});
#elif defined(MR64_CIRCUS_WEST_KEY)
    av_dump((const char *[]){"opening","west_gong","elevator","west_key"});
#elif defined(MR64_CIRCUS_SHAFT)
    av_dump((const char *[]){"opening","west_gong","elevator","thwack"});
#elif defined(MR64_MONKEY_SOCKET)
    av_dump((const char *[]){"opening","far_shore","arrow","socket"});
#elif defined(MR64_HALLS_COMPLETION)
    av_dump((const char *[]){"landing","east_cube","north_cube","boss_key"});
#elif defined(MR64_RAT_COMPLETION)
    av_dump((const char *[]){"opening","placement_key","boss_hit","award"});
#elif defined(MR64_HUD_SWIM_ROUTE)
    av_dump((const char *[]){"opening","swimming","depleted","surfaced"});
#elif defined(MR64_TREASURE_BURST)
    av_dump((const char *[]){"opening","second_pickup","fifth_pickup","total"});
#elif defined(MR64_HUD_ROUTE)
    av_dump((const char *[]){"opening","treasure","low_health","checkpoint"});
#else
    av_dump((const char *[]){"opening","enemy","boss","exit"});
#endif
#endif
    debugf("MR64 campaign ticks=%lu score=%d complete=%d actors=%d pickups=%d ropes=%d lives=%d deaths=%d heap=%d "
           "logic_ticks=%lu logic_avg_us=%lu logic_worst_us=%lu draw_avg_us=%lu draw_worst_us=%lu\n",
           (unsigned long)replay.next, events.points, events.complete, actors.count, actors.pickup_count,
           actors.rope_count, campaign.lives, campaign.deaths, heap.used,
           (unsigned long)logic_ticks,(unsigned long)(logic_total / logic_ticks), (unsigned long)logic_worst,
           (unsigned long)(frame_total / frames), (unsigned long)frame_worst);
#ifdef MR64_BONUS_FINISH
    debugf("MR64 bonus perfect=%d expired=%d remaining=%.6f hats=%d deaths=%d treasure=%d/%d points=%d\n",
           campaign.bonus_perfect,campaign_timed_out(&campaign),campaign.remaining,campaign.lives,campaign.deaths,
           actors.treasure,actors.treasure_total,events.points);
    harness_done(campaign.time_limit && campaign_finished(&campaign) && replay.next==replay.ticks ?
                 "ok bonus result" : "fail bonus result");
#elif defined(MR64_BONUS_TIMEOUT)
    harness_done(campaign_timed_out(&campaign) && !events.complete && replay.next==replay.ticks &&
                 campaign.lives==1 && !campaign.deaths ? "ok bonus clock expired" : "fail bonus clock");
#elif defined(MR64_CIRCUS_ALTERNATE)
    harness_done(replay.next==replay.ticks && king_award && events.complete && !strncmp(level.world.rooms[player.room].name,"ENDIT",8) &&
                 campaign.lives>0 && !particles.rejected && !factories.rejected ? "ok alternate Circus exit" : "fail alternate Circus exit");
#elif defined(MR64_CIRCUS_FINISH)
    harness_done(replay.next==replay.ticks && cleared_shaft && king_award && events.complete &&
                 !inventory_stock(&events,west_key) && !strncmp(level.world.rooms[player.room].name,"ENDIT",8) &&
                 campaign.lives>0 && !particles.rejected && !factories.rejected ? "ok normal Circus exit" : "fail normal Circus exit");
#elif defined(MR64_CIRCUS_ARENA)
    harness_done(replay.next==replay.ticks && cleared_shaft && !inventory_stock(&events,west_key) &&
                 !strncmp(level.world.rooms[player.room].name,"KGROOM",8) && campaign.lives>0 &&
                 !particles.rejected && !factories.rejected ? "ok normal Circus arena entry" : "fail Circus arena entry");
#elif defined(MR64_CIRCUS_WEST_KEY)
    harness_done(replay.next==replay.ticks && hit_east && earned_key && !inventory_stock(&events,west_key) &&
                 !strncmp(level.world.rooms[player.room].name,"SWINGHAL",8) && campaign.lives>0 &&
                 !particles.rejected && !factories.rejected ? "ok normal Circus west key" : "fail Circus west key");
#elif defined(MR64_CIRCUS_SHAFT)
    harness_done(replay.next==replay.ticks && hit_south && hit_east && rode_elevator &&
                 !strncmp(level.world.rooms[player.room].name,"FANBOUNC",8) && campaign.lives>0 &&
                 !particles.rejected && !factories.rejected ? "ok normal Circus launcher and shaft" : "fail Circus shaft");
#elif defined(MR64_CIRCUS_GONG)
    debugf("MR64 Circus returned ball=%.4f,%.4f,%.4f speed=%.4f,%.4f,%.4f\n",
           ball->p[0],ball->p[1],ball->p[2],ball->v[0],ball->v[1],ball->v[2]);
    harness_done(replay.next==replay.ticks && hit_ramp && !events.enabled[west_gate] &&
                 ball->p[2]<110 && ball->p[1]<-5.6f && fabsf(ball->v[2])<.05f &&
                 !strncmp(level.world.rooms[player.room].name,"BASHOOT2",8) && !campaign.deaths &&
                 !particles.rejected && !factories.rejected ? "ok normal Circus gong and ball return" : "fail Circus gong return");
#elif defined(MR64_MONKEY_COMPLETION)
    bool taylor_dead=false;
    for (int i=0;i<actors.count;++i) if (!strncmp(actors.list[i].def->name,"TAYLOR",16))
        taylor_dead=!actors.list[i].alive && actors.list[i].health<=0;
    harness_done(replay.next==replay.ticks && installed_arrow && taylor_dead && earned_award &&
                 events.checkpoint && events.complete && campaign.lives>0 &&
                 !strncmp(level.world.rooms[player.room].name,"GONER",8) &&
                 !particles.rejected && !factories.rejected ? "ok normal Monkey boss and exit" : "fail normal Monkey boss and exit");
#elif defined(MR64_MONKEY_SOCKET)
    harness_done(replay.next==replay.ticks && installed_arrow && !campaign.deaths && campaign.lives==3 &&
                 !particles.rejected && !factories.rejected ? "ok normal Monkey arrow socket" : "fail Monkey arrow socket");
#elif defined(MR64_HALLS_COMPLETION)
    bool defeated=false;
    for (int i=0;i<actors.count;++i)
        if (!strcmp(actors.list[i].def->name,"MBOSS"))
            defeated=!actors.list[i].alive && actors.list[i].health<=0;
    harness_done(replay.next==replay.ticks && events.complete && defeated && events.points==31500 &&
                 actors.treasure==17 && campaign.lives==1 && !strncmp(level.world.rooms[player.room].name,"WSTART",8) &&
                 !particles.rejected && !factories.rejected ? "ok normal Halls boss key and exit" : "fail normal Halls exit");
#elif defined(MR64_RAT_COMPLETION)
    bool boss_dead=false;
    for (int i=0;i<actors.count;++i) if (!strcmp(actors.list[i].def->name,"BOSSRAT"))
        boss_dead=!actors.list[i].alive && actors.list[i].health<=0;
    harness_done(replay.next==replay.ticks && events.complete && events.checkpoint && boss_dead &&
                 earned_award && events.points==boss_entry_score+5000 && campaign.lives>0 &&
                 !strncmp(level.world.rooms[player.room].name,"RATEND",8) && !factories.rejected &&
                 !particles.rejected ? "ok normal Rat Race boss and exit" : "fail normal Rat Race boss and exit");
#elif defined(MR64_DRAGONFLY_FINISH)
    const char *exit_room=level.world.rooms[player.room].name;
    debugf("MR64 Dragonfly enemies known=%u killed=%lu total=%lu\n",actors.enemies.known,
           (unsigned long)actors.enemies.killed,(unsigned long)actors.enemies.total);
    debugf("MR64 Dragonfly defeated_mask=%03x room=%.8s score=%u lives=%d deaths=%u\n",
           water_defeats,exit_room,(unsigned)events.points,campaign.lives,(unsigned)campaign.deaths);
    const bool count_ok=actors.enemies.known && (strncmp(exit_room,"WATENDX",8) ||
                        (actors.enemies.killed==9 && actors.enemies.total==9));
    harness_done(count_ok && replay.next==replay.ticks && events.complete && water_defeats==0x1ff &&
                 (!strncmp(exit_room,"WATEND",8) || !strncmp(exit_room,"WATENDX",8)) &&
                 campaign.lives>0 && !particles.rejected && !factories.rejected ?
                 "ok Dragonfly boss and exit" : "fail Dragonfly boss and exit");
#elif defined(MR64_LAIR_COMPLETION)
    harness_done(replay.next==replay.ticks && events.complete && earned_award &&
                 events.points==boss_entry_score+5000 && !strncmp(level.world.rooms[player.room].name,"UNDONE",8) &&
                 campaign.lives==3 && !campaign.deaths && factories.produced && !factories.rejected &&
                 !particles.rejected ? "ok normal Lair boss and exit" : "fail normal Lair boss and exit");
#elif defined(MR64_ALTERNATE_EXIT)
    harness_done(events.complete && replay.next==replay.ticks && campaign.lives>0 &&
                 !particles.rejected && !factories.rejected ? "ok alternate level exit" : "fail alternate level exit");
#elif defined(MR64_PREFIX_PROBE)
    harness_done(replay.next==replay.ticks && campaign.lives>0 && !particles.rejected && !factories.rejected ?
                 "ok direct level input prefix" : "fail direct level input prefix");
#elif defined(MR64_TORCH_PROBE)
    bool found=false;
    for (int i=0;i<actors.count;++i) if (!strcmp(actors.list[i].def->name,"GCGEORGE2")) {
        const actor_t *a=&actors.list[i];
        const float dx=a->p[0]-a->def->pos[0],dz=a->p[2]-a->def->pos[2];
        found=a->alive && a->health==a->def->health && (a->def->flags&ACTOR_NOT_ENEMY) &&
              (a->def->flags&ACTOR_SCARED) && dx*dx+dz*dz>4;
    }
    harness_done(found && campaign.lives==3 && events.points==0 && player.health==1 ?
                 "ok non-enemy torchbearer retreat" : "fail torchbearer controller");
#elif defined(MR64_PARTICLE_PROBE)
    harness_done(particles.births>=8 && particles.births==particles.expired && !particles.active && !particles.rejected ? "ok finite feather bursts" : "fail feather bursts");
#elif defined(MR64_RING_PROBE)
    harness_done(inventory_restored && inventory_stock(&events,0xf54c2f6bu)==1 && campaign.lives==3 ?
                 "ok ring component" : "fail ring component");
#elif defined(MR64_GUARD_PROBE)
    bool guard_dead=false;
    for (int i=0;i<actors.count;++i) if (!strcmp(actors.list[i].def->name,"SKG_GUARD"))
        guard_dead=!actors.list[i].alive && actors.list[i].health<=0;
    harness_done(guard_restored && guard_dead && campaign.lives==3 ? "ok guard component" : "fail guard component");
#elif defined(MR64_MODEL_FACE_PROBE)
    harness_done(model_restored && campaign.lives==3 ? "ok model-face component" : "fail model-face component");
#elif defined(MR64_WELL_PROBE)
    harness_done(inventory_restored && campaign.lives==3 ? "ok well component" : "fail well component");
#elif defined(MR64_INVENTORY_PROBE)
    harness_done(inventory_restored && campaign.lives==3 ? "ok inventory component" : "fail inventory component");
#elif defined(MR64_BUMPER_PROBE)
    harness_done(bumper_restored && campaign.lives==3 ? "ok bumper component" : "fail bumper component");
#elif defined(MR64_T2_PROBE)
    harness_done(events.complete && skull_restore_tick && conveyor_restore_tick && rope_restored &&
                 appearance_restored==3 && campaign.lives>0 && factories.produced>0 && !factories.rejected ?
                 "ok t2 component" : "fail t2 component");
#elif defined(MR64_CONVEYOR_PROBE)
    harness_done(conveyor_restore_tick && rope_restored && rope_release_tick && appearance_restored==3 &&
                 events.checkpoint && !strcmp(level.world.rooms[player.room].name,"SWITCHD") && campaign.lives>0 ?
                 "ok conveyor component" : "fail conveyor component");
#elif defined(MR64_ROPE_PROBE)
    harness_done(rope_restored && rope_release_tick && appearance_restored==3 && events.checkpoint &&
                 !strcmp(level.world.rooms[player.room].name,"SLIDE") && campaign.lives>0 ?
                 "ok rope component" : "fail rope component");
#elif defined(MR64_APPEARANCE_PROBE)
    harness_done(appearance_restored==3 && events.checkpoint && campaign.lives>0 ?
                 "ok appearance component" : "fail appearance component");
#elif defined(MR64_SWIM_PROBE)
    debugf("MR64 swimming modes=%u min_air=%.6f final_air=%.6f\n",swim_modes,swim_min_air,player.air);
#ifdef MR64_ORIENTATION_PROBE
    if (!orientation_restored) harness_done("fail missing orientation restore");
#endif
#ifdef MR64_WATER_WHEEL_PROBE
    if (!drowning_restored) harness_done("fail missing drowning restore");
#endif
    harness_done((swim_modes&(1u<<2)) && (swim_modes&(1u<<3)) && swim_min_air<1 && campaign.lives>0 ?
                 "ok swimming component" : "fail swimming component");
#elif defined(MR64_PERFECT_STAGE)
    harness_done(replay.next==replay.ticks && events.complete && campaign.lives>0 &&
                 actors.treasure_total>0 && actors.treasure==actors.treasure_total &&
                 !factories.rejected && !particles.rejected ? "ok perfect stage exit" : "fail perfect stage exit");
#elif defined(MR64_LEVEL_PROBE)
    harness_done(events.complete && campaign.lives>0 && factories.produced>0 && !factories.rejected ?
                 "ok direct level factory exit" : "fail direct level factory exit");
#elif defined(MR64_FACTORY_PROBE)
    harness_done(factories.produced>0 && !factories.rejected ? "ok authored factory production" : "fail factory production");
#elif defined(MR64_FIRE_PROBE)
    bool guard_alive=false;
    for (int i=0;i<actors.count;++i) if (!strcmp(actors.list[i].def->name,"GCGEORGE2"))
        guard_alive=actors.list[i].alive && actors.list[i].health>0;
    harness_done(guard_alive && events.damage_samples>=6 && events.damage_integral>0 &&
                 player.health<1 && campaign.lives==3 && events.points==0 ?
                 "ok moving flame contact damage" : "fail fire contact");
#else
    harness_done(events.complete ? "ok Temple complete" : "fail Temple replay exhausted");
#endif
#endif
}
