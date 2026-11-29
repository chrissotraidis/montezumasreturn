// The land AI latches an expired request until its action selector accepts it.
#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef struct {
    float remaining;
    bool ready;
} throw_clock_t;

static inline void throw_clock_schedule(throw_clock_t *clock,float minimum,float maximum,uint16_t draw) {
    const float interval=draw*(maximum-minimum)*(1.0f/32767.0f)+minimum;
    clock->remaining=interval+.01f;
    clock->ready=false;
}
static inline void throw_clock_step(throw_clock_t *clock,float dt) {
    if (clock->remaining>0) {
        clock->remaining-=dt;
        if (clock->remaining<0) {
            clock->remaining=0;
            clock->ready=true;
        }
    }
}
static inline bool throw_clock_take(throw_clock_t *clock) {
    const bool ready=clock->ready;
    clock->ready=false;
    return ready;
}
