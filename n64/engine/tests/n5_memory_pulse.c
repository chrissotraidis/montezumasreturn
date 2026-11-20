// Independent transient-allocation lower bound for the memory observer.
#include <libdragon.h>
#include <stdlib.h>
#include <malloc.h>
#include "../harness.h"
#include "../profile.h"
int main(void) {
    harness_init("transient memory footprint");
    profile_start();
    enum { PULSE_BYTES=3*1024*1024 };
    volatile uint8_t *pulse=malloc(PULSE_BYTES);
    if (!pulse) harness_done("fail pulse allocation");
    for (int i=0;i<PULSE_BYTES;i+=4096) pulse[i]=(uint8_t)i;
    const uint32_t lower=(uint32_t)PhysicalAddr(pulse)+PULSE_BYTES+65536;
    debugf("MR64 memory_pulse bytes=%u required_footprint=%lu freed_before_frame=1\n",PULSE_BYTES,(unsigned long)lower);
    free((void *)pulse);
    const int trimmed=malloc_trim(0);
    debugf("MR64 memory_pulse trimmed=%d\n",trimmed);
    profile_frame();
    profile_report();
    harness_done("ok transient memory footprint");
}
