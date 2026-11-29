// Earn Spikes through the Circus results screen.
#include "../frontend.h"
static const menu_stage_t source_stage=STAGE_CIRCUS, target_stage=STAGE_SPIKES;
static const char source_label[]="Circus", tail_file[]="flingy-tail.bin";
static const unsigned tail_count=3548;
static const int saved_score=13500, clear_score=18500, clear_treasure=21, clear_lives=1;
static const char saved_room[]="KGROOM", exit_room[]="ENDIT", entry_room[]="INCOME";
static const char results_image[]="Circus-results", map_image[]="Spikes-map";
static const char entry_image[]="Spikes-entry", pause_image[]="Spikes-pause";
static const char success[]="ok earned Circus map to playable Spikes";
#include "earned_stage_transfer.h"
