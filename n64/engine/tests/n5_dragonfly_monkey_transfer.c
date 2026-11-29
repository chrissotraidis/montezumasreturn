// Earn Monkey Madness through the Dragonfly results screen.
#include "../frontend.h"
static const menu_stage_t source_stage=STAGE_DRAGONFLY, target_stage=STAGE_MONKEY;
static const char source_label[]="Dragonfly", tail_file[]="water-tail.bin";
static const unsigned tail_count=3729;
static const int saved_score=30000, clear_score=32500, clear_treasure=24, clear_lives=1;
static const char saved_room[]="BMIKES", exit_room[]="WATEND", entry_room[]="INAPE";
static const char results_image[]="Dragonfly-results", map_image[]="Monkey-map";
static const char entry_image[]="Monkey-entry", pause_image[]="Monkey-pause";
static const char success[]="ok earned Dragonfly map to playable Monkey";
#include "earned_stage_transfer.h"
