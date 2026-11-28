#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef enum {
    MENU_ATTRACT, MENU_TITLE, MENU_PLAY, MENU_PAUSE, MENU_CONTROLS,
    MENU_RESTART, MENU_LEAVE, MENU_LOAD, MENU_COMPLETE, MENU_GAME_OVER
} menu_screen_t;
enum { MENU_A=1, MENU_B=2, MENU_START=4, MENU_L=8, MENU_R=16 };
typedef enum { MENU_NONE, MENU_NEW_GAME, MENU_SAVE_GAME, MENU_LOAD_GAME } menu_action_t;
typedef struct {
    menu_screen_t screen, parent;
    unsigned selected, parent_selection, repeat, controls_page;
    int direction, stick_direction;
    bool wait_neutral;
    const char *notice;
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

// N64 renderer, separate from the portable navigation state machine.
void frontend_art_init(void);
void frontend_draw_expansion_pak(void);
void frontend_draw(const frontend_t *menu, int score, int lives, int treasure, int total, unsigned seconds, bool checkpoint);
