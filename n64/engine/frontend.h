#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef enum {
    MENU_ATTRACT, MENU_TITLE, MENU_PLAY, MENU_PAUSE, MENU_CONTROLS,
    MENU_RESTART, MENU_LEAVE, MENU_LOAD, MENU_COMPLETE, MENU_GAME_OVER
#ifdef MR64_ASSEMBLED
    , MENU_STAGE_MAP, MENU_STAGE_SAVES, MENU_PLAYERS, MENU_PLAYER_NAME
#endif
} menu_screen_t;
enum { MENU_A=1, MENU_B=2, MENU_START=4, MENU_L=8, MENU_R=16, MENU_LEFT=32, MENU_RIGHT=64 };
typedef enum { MENU_NONE, MENU_NEW_GAME, MENU_SAVE_GAME, MENU_LOAD_GAME
#ifdef MR64_ASSEMBLED
    , MENU_ENTER_STAGE, MENU_LOAD_OTHER_STAGE, MENU_LOAD_BOSS, MENU_ENTER_BONUS, MENU_ENTER_BOSS, MENU_RETURN_MAP, MENU_READ_PLAYERS, MENU_SWITCH_PLAYER
#endif
} menu_action_t;
#ifdef MR64_ASSEMBLED
typedef enum { STAGE_TEMPLE, STAGE_CAT, STAGE_LAIR, STAGE_DRAGONFLY, STAGE_MONKEY, STAGE_CIRCUS, STAGE_SPIKES, STAGE_RAT, STAGE_HALLS, STAGE_COUNT } menu_stage_t;
#include "campaign.h"
#include "player_names.h"
const char *frontend_boss_directory(menu_stage_t stage);
const char *frontend_stage_directory(menu_stage_t stage);
const char *frontend_stage_name(menu_stage_t stage);
#endif
typedef struct {
    menu_screen_t screen, parent;
    unsigned selected, parent_selection, repeat, controls_page;
    int direction, stick_direction;
    bool wait_neutral;
    const char *notice;
#ifdef MR64_ASSEMBLED
    menu_stage_t stage, unlocked;
    bool earned_map, in_bonus, in_boss, boss_layouts, halls_cleared, perfect_stage;
    boss_checkpoint_t boss[STAGE_COUNT];
    uint16_t bonus_access, perfect_bonuses;
    uint8_t best_bonus_percent[STAGE_COUNT];
    int map_score;
    player_names_t players;
    char editing_name[PLAYER_NAME_LENGTH+1], active_name[PLAYER_NAME_LENGTH+1];
#endif
    bool stage_bonus;
    int health_points, hat_points;
} frontend_t;

void frontend_init(frontend_t *menu);
bool frontend_blocked(const frontend_t *menu);
bool frontend_over_scene(menu_screen_t screen);
unsigned frontend_count(const frontend_t *menu);
int frontend_vertical(frontend_t *menu, int stick_y, bool up, bool down);
menu_action_t frontend_step(frontend_t *menu, unsigned pressed, int vertical);
void frontend_result(frontend_t *menu, bool loading, bool success, const char *message);
void frontend_finish(frontend_t *menu, bool complete, bool timed, float health, int hats);
const char *frontend_item(const frontend_t *menu, unsigned item);

#ifdef MR64_ASSEMBLED
void frontend_bonus_result(frontend_t *menu,int treasure,int total);
const char *frontend_player_choice(const frontend_t *menu);
void frontend_player_changed(frontend_t *menu);
extern const char frontend_letters[];
void frontend_earned_exit(frontend_t *menu,int score,int treasure,int total);
const char *frontend_bonus_directory(menu_stage_t stage);
bool frontend_leave_to_map(const frontend_t *menu);
bool frontend_boss_available(const frontend_t *menu);
bool frontend_bonus_available(const frontend_t *menu);
void frontend_stage_load_result(frontend_t *menu,bool success,const char *message);
#endif

// N64 renderer, separate from the portable navigation state machine.
#ifdef MR64_ASSEMBLED
void frontend_close_map(void);
#endif
void frontend_art_init(void);
void frontend_hud_art_init(void);
void frontend_draw_expansion_pak(void);
void frontend_draw(const frontend_t *menu, int score, int lives, int treasure, int total, unsigned seconds, bool checkpoint);
