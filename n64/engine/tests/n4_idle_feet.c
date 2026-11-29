// Use the regular controller mapping and fixed simulation ticks for matched poses.
#define MR64_LIVE 1
#define MR64_LIVE_IDLE_PROBE 1
#define MR64_IDLE_FEET_PROBE 1
#define MR64_IDLE_WARM_TICKS 1200u
#define MR64_IDLE_MEASURE_TICKS 1000u
#define MR64_IDLE_LABEL "idle_feet"
#ifndef MR64_PLAYER_OPENING
#error Build with MR64_PLAYER_OPENING=1 to measure the visible player
#endif
#include "n4_temple.c"
