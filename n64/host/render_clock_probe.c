#include "render_clock.h"
#include <stdio.h>
static unsigned constant(float dt,unsigned ticks) {
    render_clock_t clock={0};unsigned frames=0;
    for (unsigned t=0;t<ticks;++t) frames+=render_clock_step(&clock,dt);
    return frames;
}
int main(void) {
    bool good=constant(.016f,1000)==500 && constant(.024f,1000)==750 && constant(.032f,1000)==1000;
    render_clock_t mixed={0};unsigned frames=0;
    for (int t=0;t<500;++t) {
        frames+=render_clock_step(&mixed,.016f);frames+=render_clock_step(&mixed,.024f);
        frames+=render_clock_step(&mixed,.032f);
    }
    good&=frames==1125 && mixed.pending>=0 && mixed.pending<.032;
    render_clock_t clock={0};
    good&=render_clock_step(&clock,.096f);
    for (int t=0;t<3;++t) good&=render_clock_step(&clock,.016f);
    good&=clock.pending>.01599 && clock.pending<.01601;
    const double saved=clock.pending;
    good&=!render_clock_step(&clock,0) && !render_clock_step(&clock,-.016f) &&
          !render_clock_step(&clock,NAN) && !render_clock_step(&clock,INFINITY) && clock.pending==saved;
    puts(good ? "ok elapsed-time render cadence" : "FAIL elapsed-time render cadence");
    return good ? 0 : 1;
}
