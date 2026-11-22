#include "../harness.h"
#define main light_keys_run
#include "../../host/light_keys_probe.c"
#undef main
int main(void) {
    harness_init("light key controller");
    harness_done(light_keys_run() ? "fail light key controller" : "ok light key controller");
}
