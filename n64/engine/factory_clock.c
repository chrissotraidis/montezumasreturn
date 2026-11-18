#include "factory_clock.h"
#include <math.h>

void factory_clock_reset(factory_clock_t *c,float delay,uint32_t seed) {
    *c=(factory_clock_t){.remaining=delay,.random=seed};
}
uint32_t factory_clock_tick(factory_clock_t *c,float period,uint32_t chance,float dt,bool active) {
    if (!active || !isfinite(dt) || dt<=0 || !isfinite(period) || period<=0) return 0;
    c->remaining-=dt;
    uint32_t made=0;
    while (c->remaining<0) {
        c->remaining+=period; ++c->attempts;
        bool produce=true;
        if (chance) {
            c->random=c->random*1664525u+1013904223u;
            produce=(c->random>>8)%chance==0;
        }
        if (produce) { ++made; ++c->products; }
    }
    return made;
}
