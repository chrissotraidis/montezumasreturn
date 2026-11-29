// Earn Aztec Circus through the Monkey Madness results screen.
#include "../frontend.h"
static const menu_stage_t source_stage=STAGE_MONKEY, target_stage=STAGE_CIRCUS;
static const char source_label[]="Monkey", tail_file[]="platter-tail.bin";
static const unsigned tail_count=1800;
static const int saved_score=12600, clear_score=18600, clear_treasure=19, clear_lives=1;
static const char saved_room[]="APE", exit_room[]="GONER", entry_room[]="FIVEJUMP";
static const char results_image[]="Monkey-results", map_image[]="Circus-map";
static const char entry_image[]="Circus-entry", pause_image[]="Circus-pause";
static const char success[]="ok earned Monkey map to playable Circus";
#include "earned_stage_transfer.h"
