#include "profile.h"
#include <libdragon.h>
#include <malloc.h>
#include "music.h"
#include "player.h"

extern char *__heap_end;
extern int __heap_top_allocated_size;
static uint32_t arena_peak, used_peak, footprint_peak, allocations, frames;
static bool observing;
static uint64_t totals[PROF_COUNT];
static uint32_t worst[PROF_COUNT], counts[PROF_COUNT], worst_tick[PROF_COUNT];
static timer_link_t *sampler;
static volatile uint32_t samples, rsp_active, rdp_active, max_gap, previous_us;
static volatile uint32_t previous_clock, previous_busy, previous_pipe;
static volatile uint64_t dp_clock_ticks, dp_busy_ticks, dp_pipe_ticks;
static volatile uint32_t busy_drops, busy_max;
static uint32_t started;
static uint32_t current_tick;
static double due_us;
static bool pipelined;
static volatile uint32_t completed,capture_waits;
typedef struct { surface_t *fb;uint32_t start,tick;volatile bool used; } presentation_t;
static presentation_t presentations[3];

volatile unsigned attr_phase;
uint32_t attr_room_draw, attr_object_draw;
extern void attr_shader_counts(uint32_t result[6]);
static volatile uint32_t phase_samples[ATTR_PHASES], phase_rsp[ATTR_PHASES], phase_rdp[ATTR_PHASES];
static volatile uint32_t last_presented, gap_max, over_budget;
typedef struct {
    uint32_t tick, elapsed, due, frames, presented, gaps_over, max_gap;
    uint32_t section[PROF_COUNT], bodies, sweep, jump, room_draw, object_draw, shading[6];
    uint32_t cpu[ATTR_PHASES], rsp[ATTR_PHASES], rdp[ATTR_PHASES];
} window_t;
static window_t windows[510]; static unsigned nwin;
void attr_snapshot(uint32_t tick) {
    assertf(nwin<510,"attr window overflow");
    window_t *r=&windows[nwin++];
    disable_interrupts();
    r->tick=tick; r->elapsed=(uint32_t)get_ticks_us()-started;
    r->due=(uint32_t)due_us; r->frames=frames; r->presented=completed;
    r->gaps_over=over_budget; r->max_gap=gap_max; gap_max=0;
    for(int i=0;i<PROF_COUNT;i++)r->section[i]=(uint32_t)totals[i];
    r->bodies=player_time_bodies;r->sweep=player_time_sweep;r->jump=player_time_jump;
    for(int i=0;i<ATTR_PHASES;i++){
        r->cpu[i]=phase_samples[i];r->rsp[i]=phase_rsp[i];r->rdp[i]=phase_rdp[i];
    }
    enable_interrupts();
    r->room_draw=attr_room_draw;r->object_draw=attr_object_draw;attr_shader_counts(r->shading);
}
static void attr_report(void) {
    for(unsigned n=0;n<nwin;n++) {
        const window_t *r=&windows[n];
        debugf("AS %lu %lu %lu %lu %lu %lu %lu %lu %lu %lu",(unsigned long)r->tick,(unsigned long)r->elapsed,(unsigned long)r->due,(unsigned long)r->frames,(unsigned long)r->presented,(unsigned long)r->gaps_over,(unsigned long)r->max_gap,(unsigned long)r->bodies,(unsigned long)r->sweep,(unsigned long)r->jump);
        for(int i=0;i<PROF_COUNT;i++)debugf(" %lu",(unsigned long)r->section[i]);
        for(int i=0;i<ATTR_PHASES;i++)debugf(" %lu %lu %lu",(unsigned long)r->cpu[i],(unsigned long)r->rsp[i],(unsigned long)r->rdp[i]);
        debugf(" %lu %lu",(unsigned long)r->room_draw,(unsigned long)r->object_draw);
        for(int i=0;i<6;i++) debugf(" %lu",(unsigned long)r->shading[i]);
        debugf("\n");
    }
}

static void memory_observe(bool sample_used) {
    if (observing) return;
    observing=true;
    const uint32_t base=(uintptr_t)HEAP_START_ADDR;
    const uint32_t arena=__heap_end ? (uintptr_t)__heap_end-base : 0;
    const uint32_t top=(uint32_t)__heap_top_allocated_size;
    const uint32_t footprint=base-0x80000000u+arena+top+65536;
    if (arena>arena_peak) arena_peak=arena;
    if (footprint>footprint_peak) footprint_peak=footprint;
    // The RAM gate uses the conservative arena/top bound above on every
    // allocation. mallinfo walks allocator state and distorts cold frames;
    // live-used bytes are only an observed diagnostic, sampled at frames.
    if (sample_used) {
        heap_stats_t heap;
        sys_get_heap_stats(&heap);
        if ((uint32_t)heap.used>used_peak) used_peak=(uint32_t)heap.used;
    }
    observing=false;
}

void *__real_sbrk(int);
void *__wrap_sbrk(int size) {
    void *p=__real_sbrk(size); memory_observe(false); return p;
}
void *__real_sbrk_top(int);
void *__wrap_sbrk_top(int size) {
    void *p=__real_sbrk_top(size); memory_observe(false); return p;
}
void *__real_malloc(size_t);
void *__wrap_malloc(size_t size) {
    void *p=__real_malloc(size); ++allocations; memory_observe(false); return p;
}
void *__real_calloc(size_t,size_t);
void *__wrap_calloc(size_t count,size_t size) {
    void *p=__real_calloc(count,size); ++allocations; memory_observe(false); return p;
}
void *__real_realloc(void *,size_t);
void *__wrap_realloc(void *old,size_t size) {
    void *p=__real_realloc(old,size); ++allocations; memory_observe(false); return p;
}
void *__real_memalign(size_t,size_t);
void *__wrap_memalign(size_t alignment,size_t size) {
    void *p=__real_memalign(alignment,size); ++allocations; memory_observe(false); return p;
}

static void sample(int overflow) {
    (void)overflow;
    const uint32_t now=(uint32_t)get_ticks_us(), gap=now-previous_us;
    previous_us=now;
    if (gap>max_gap) max_gap=gap;
    ++samples;
    const unsigned work_rsp=!(*SP_STATUS & SP_STATUS_HALTED);
    rsp_active+=work_rsp;
    const unsigned work_rdp=!!(*DP_STATUS & (DP_STATUS_BUSY|DP_STATUS_PIPE_BUSY));
    rdp_active+=work_rdp;
    phase_samples[attr_phase]++; phase_rsp[attr_phase]+=work_rsp; phase_rdp[attr_phase]+=work_rdp;
    const uint32_t clock=*DP_CLOCK, busy=*DP_BUSY, pipe=*DP_PIPE_BUSY;
    dp_clock_ticks+=(clock-previous_clock)&0xffffff;
    if (busy>busy_max) busy_max=busy;
    if (busy<previous_busy && previous_busy<0xf00000) ++busy_drops;
    else dp_busy_ticks+=(busy-previous_busy)&0xffffff;
    if (pipe>=previous_pipe || previous_pipe>0xf00000)
        dp_pipe_ticks+=(pipe-previous_pipe)&0xffffff;
    previous_clock=clock; previous_busy=busy; previous_pipe=pipe;
}

void profile_start(void) {
    timer_init();
    started=previous_us=(uint32_t)get_ticks_us();
    due_us=0;
    previous_clock=*DP_CLOCK; previous_busy=*DP_BUSY; previous_pipe=*DP_PIPE_BUSY;
    sampler=new_timer(TIMER_TICKS(1000),TF_CONTINUOUS,sample);
    memory_observe(true);
    debugf("MR64 heap_observer footprint=allocation used=frame\n");
    debugf("MR64 profile start sample_us=1000 rcp_hz=%lu\n",(unsigned long)RCP_FREQUENCY);
}

static void record(int section,uint32_t elapsed,uint32_t tick) {
    totals[section]+=elapsed;++counts[section];
    if (elapsed>worst[section]) { worst[section]=elapsed;worst_tick[section]=tick; }
}
void profile_step(int section,uint32_t elapsed,uint32_t tick) {
    if (tick) current_tick=tick;else tick=current_tick;
    record(section,elapsed,tick);
}
void profile_pipeline(void) { pipelined=true; }
static void presented(void *ctx) {
    presentation_t *p=ctx;
    record(PROF_FENCE,(uint32_t)get_ticks_us()-p->start,p->tick);
    const uint32_t now=(uint32_t)get_ticks_us();
    if(last_presented) {
        const uint32_t delta=now-last_presented;
        if(delta>gap_max)gap_max=delta;
        if(delta>33333)over_budget++;
    }
    last_presented=now;
    ++completed;display_show(p->fb);p->used=false;
}
void profile_present(surface_t *fb,bool wait) {
    presentation_t *p=NULL;
    for (int i=0;i<3;++i) if (!presentations[i].used) { p=&presentations[i];break; }
    assertf(p,"profile: presentation slots exhausted");
    p->fb=fb;p->start=(uint32_t)get_ticks_us();p->tick=current_tick;p->used=true;
    if (wait) {
        ++capture_waits;rdpq_detach_wait();presented(p);
    } else rdpq_detach_cb(presented,p);
}
void profile_frame(void) { ++frames; memory_observe(true); }
void profile_pace(float dt,uint32_t tick) {
    due_us+=(double)dt*1000000;
    const uint32_t due=started+(uint32_t)due_us;
    for (;;) {
        const uint32_t now=(uint32_t)get_ticks_us();
        if ((int32_t)(due-now)<=0) break;
        music_pump();
        profile_step(PROF_IDLE_AUDIO,(uint32_t)get_ticks_us()-now,tick);
        const int32_t left=(int32_t)(due-(uint32_t)get_ticks_us());
        if (left>0) wait_ticks(TICKS_FROM_US(left>1000 ? 1000 : left));
    }
}
void profile_progress(uint32_t tick,float stage) {
    debugf("MR64 profile progress=%lu stage=%.6f elapsed_us=%lu frames=%lu\n",
           (unsigned long)tick,stage,(unsigned long)((uint32_t)get_ticks_us()-started),(unsigned long)frames);
}

void profile_report(void) {
    if (pipelined) rspq_wait(); // Include completion of every submitted frame.
    const uint32_t elapsed=(uint32_t)get_ticks_us()-started;
    delete_timer(sampler);
    attr_report();
    if (pipelined) {
        assertf(completed==frames,"profile: incomplete presentation %lu/%lu",(unsigned long)completed,(unsigned long)frames);
        debugf("MR64 profile pipeline=1 presented=%lu submitted=%lu capture_waits=%lu\n",
               (unsigned long)completed,(unsigned long)frames,(unsigned long)capture_waits);
    }
    memory_observe(true);
    static const char *names[]={"player","events","actors","campaign","animation","effects","music","draw",
                                "display","scene","hud","draw_audio","completion_fence","idle_audio","particles","factories"};
    debugf("MR64 profile schema=2 sections=%d\n",PROF_COUNT);
    for (int i=0;i<PROF_COUNT;++i)
        debugf("MR64 profile section=%s count=%lu total_us=%llu worst_us=%lu worst_tick=%lu\n",names[i],
               (unsigned long)counts[i],(unsigned long long)totals[i],(unsigned long)worst[i],(unsigned long)worst_tick[i]);
    debugf("MR64 profile elapsed_us=%lu frames=%lu samples=%lu rsp_active=%lu rdp_active=%lu max_gap_us=%lu "
           "dp_clock=%llu dp_busy=%llu dp_pipe=%llu\n",(unsigned long)elapsed,(unsigned long)frames,
           (unsigned long)samples,(unsigned long)rsp_active,(unsigned long)rdp_active,(unsigned long)max_gap,
           (unsigned long long)dp_clock_ticks,(unsigned long long)dp_busy_ticks,(unsigned long long)dp_pipe_ticks);
    debugf("MR64 profile dp_busy_counter_valid=%d raw_max=%lu nonwrap_drops=%lu\n",
           busy_max>1 && !busy_drops,(unsigned long)busy_max,(unsigned long)busy_drops);
    debugf("MR64 memory static_end=%lu arena_peak=%lu used_observed_peak=%lu footprint_peak=%lu "
           "stack_reserved=65536 ram=%d allocation_calls=%lu\n",(unsigned long)((uintptr_t)HEAP_START_ADDR-0x80000000u),
           (unsigned long)arena_peak,(unsigned long)used_peak,(unsigned long)footprint_peak,get_memory_size(),
           (unsigned long)allocations);
}
