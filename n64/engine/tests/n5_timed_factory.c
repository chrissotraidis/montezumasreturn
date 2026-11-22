#include "../harness.h"
#define main factory_run
#include "../../host/factory_probe.c"
#undef main
int main(void) {
    harness_init("timed factory lifecycle");
    int result=factory_run();
    harness_done(result ? "fail timed factory lifecycle" : "ok timed factory lifecycle");
}
