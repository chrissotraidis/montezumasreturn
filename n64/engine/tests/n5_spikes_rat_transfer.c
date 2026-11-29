// Earn Rat through the Spikes results screen.
#include "../frontend.h"
static const menu_stage_t source_stage=STAGE_SPIKES, target_stage=STAGE_RAT;
static const char source_label[]="Spikes", tail_file[]="t2-tail.bin";
static const unsigned tail_count=2000;
static const int saved_score=16500, clear_score=16500, clear_treasure=20, clear_lives=3;
static const char saved_room[]="SKBROOM", exit_room[]="T2DOWN", entry_room[]="WELCOME";
static const char results_image[]="Spikes-results", map_image[]="Rat-map";
static const char entry_image[]="Rat-entry", pause_image[]="Rat-pause";
static const char success[]="ok earned Spikes map to playable Rat";
#include "earned_stage_transfer.h"
