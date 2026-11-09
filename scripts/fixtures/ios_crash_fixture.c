/* Simulator test only. LLDB detaches before the queued fault runs. */
#include <dispatch/dispatch.h>
#include <stdlib.h>
#include <sys/mman.h>

static void trigger(void *context) {
    (void)context;
#ifdef MONTE_TEST_MEMORY_FAULT
    void *guard = mmap(NULL, 4096, PROT_NONE, MAP_PRIVATE | MAP_ANON, -1, 0);
    if (guard != MAP_FAILED)
        *(volatile unsigned char *)guard = 1;
#endif
    abort();
}

__attribute__((constructor)) static void schedule_fault(void) {
    dispatch_after_f(dispatch_time(DISPATCH_TIME_NOW, 5 * NSEC_PER_SEC),
                     dispatch_get_global_queue(QOS_CLASS_DEFAULT, 0), NULL, trigger);
}
