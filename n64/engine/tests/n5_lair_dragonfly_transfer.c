// Earn Dragonfly through the Lair results screen.
#include "../frontend.h"
static const menu_stage_t source_stage=STAGE_LAIR, target_stage=STAGE_DRAGONFLY;
static const char source_label[]="Lair", tail_file[]="lair-tail.bin";
static const unsigned tail_count=1092;
static const int saved_score=14200, clear_score=19200, clear_treasure=17, clear_lives=3;
static const char saved_room[]="HBOSS", exit_room[]="UNDONE", entry_room[]="WENTER";
static const char results_image[]="Lair-results", map_image[]="Dragonfly-map";
static const char entry_image[]="Dragonfly-entry", pause_image[]="Dragonfly-pause";
static const char success[]="ok earned Lair map to playable Dragonfly";
#include "earned_stage_transfer.h"
