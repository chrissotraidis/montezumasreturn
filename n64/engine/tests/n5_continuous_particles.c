#include "../harness.h"
#include <stdio.h>
#define printf debugf
#define puts(s) debugf("%s\n",s)
#define main continuous_run
#include "../../host/continuous_particle_probe.c"
#undef main
#undef printf
#undef puts
int main(void) {
    harness_init("continuous particle scheduler");
    int result=continuous_run();
    harness_done(result ? "fail continuous particle scheduler" : "ok continuous particle scheduler");
}
