// Earn Halls from the normal Rat Race boss route and reopen its own Pak note.
#include "../frontend.h"
static const menu_stage_t source_stage=STAGE_RAT, target_stage=STAGE_HALLS;
static const char source_label[]="Rat", tail_file[]="christ-tail.bin";
static const unsigned tail_count=2299;
static const int saved_score=11800, clear_score=16800, clear_treasure=13, clear_lives=2;
static const char saved_room[]="RBOSS", exit_room[]="RATEND", entry_room[]="DROPIN";
static const char results_image[]="Rat-results", map_image[]="Halls-map";
static const char entry_image[]="Halls-entry", pause_image[]="Halls-pause";
static const char success[]="ok earned Rat map to playable Halls";
#include "earned_stage_transfer.h"
