// Normal Controller 1 play, using the same core and renderer as the proof ROM.
#define MR64_LIVE 1
#define MR64_FRONTEND 1
// Players get 32 ms catch-up ticks when a slow room falls behind (see
// n4_temple.c). Fixed-input probes that include this file keep 16 ms ticks.
#if !defined(MR64_FINALE_RETURN_PROBE) && !defined(MR64_PLAYER_VIEW_PROBE)
#define MR64_CATCHUP 1
#endif
#include "n4_temple.c"
