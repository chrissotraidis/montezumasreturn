#include "hud.h"
#include <libdragon.h>
#include <math.h>

static const char *notice;
static const char *complete_title, *play_again, *restart_label;
void hud_notice(const char *message) { notice=message; }

void hud_init(bool generic_level) {
    complete_title=generic_level ? "LEVEL COMPLETE" : "TEMPLE COMPLETE";
    play_again=generic_level ? "A  PLAY LEVEL AGAIN" : "A  PLAY TEMPLE AGAIN";
    restart_label=generic_level ? "B      RESTART LEVEL" : "B      RESTART TEMPLE";
    rdpq_font_t *font = rdpq_font_load_builtin(FONT_BUILTIN_DEBUG_VAR);
    rdpq_font_style(font, 0, &(rdpq_fontstyle_t){.color=RGBA32(255,225,158,255)});
    rdpq_text_register_font(1, font);
}

static void box(int x0, int y0, int x1, int y1, color_t color) {
    rdpq_set_mode_fill(color);
    rdpq_fill_rectangle(x0, y0, x1, y1);
}

void hud_draw(const player_t *p, const events_t *e, const actors_t *a,
              const campaign_t *c, const char *room, bool paused, bool live) {
    rdpq_mode_push();
    const color_t dark = RGBA32(35,24,17,255), gold = RGBA32(182,131,49,255);
    box(0,0,320,34,dark); box(0,33,320,35,gold);
    box(0,221,320,240,dark); box(0,220,320,222,gold);
    const unsigned seconds = (unsigned)c->seconds;
    rdpq_text_printf(NULL,1,8,12,"SCORE %06d",e->points);
    rdpq_text_printf(NULL,1,136,12,"HATS %d",c->lives);
    rdpq_text_printf(NULL,1,228,12,"TIME %u:%02u",seconds/60,seconds%60);
    rdpq_text_print(NULL,1,8,27,"HEALTH");
    box(59,18,168,29,RGBA32(108,72,32,255));
    box(61,20,166,27,RGBA32(48,40,30,255));
    const int width = (int)(105 * fminf(1,fmaxf(0,p->health)));
    if (width) box(61,20,61+width,27,p->health>.3f ? RGBA32(129,189,77,255) : RGBA32(218,68,39,255));
    rdpq_text_printf(NULL,1,185,27,"TREASURE %d/%d",a->treasure,a->treasure_total);
    rdpq_text_printf(NULL,1,8,234,"%.8s",room);
    if (e->checkpoint) rdpq_text_print(NULL,1,90,234,"BOSS CHECKPOINT");
    else if (p->water_mode || p->air<1)
        rdpq_text_printf(NULL,1,90,234,"AIR %d%%",(int)(100*fminf(1,fmaxf(0,p->air))));
    if (live) rdpq_text_print(NULL,1,235,234,"START: PAUSE");
    if (paused || e->complete || c->game_over) {
        const int bottom=paused && live ? 204 : 173;
        box(35,65,285,bottom,gold); box(38,68,282,bottom-3,dark);
        const char *title = e->complete ? complete_title : c->game_over ? "NO HATS LEFT" : "PAUSED";
        rdpq_text_print(NULL,1,86,96,title);
        if (live) {
            rdpq_text_print(NULL,1,60,116,paused ? "START  RESUME" : play_again);
            rdpq_text_print(NULL,1,60,134,paused ? restart_label : "");
            if (paused) {
                rdpq_text_print(NULL,1,60,152,"L      SAVE TO PAK");
                rdpq_text_print(NULL,1,60,170,"R      LOAD FROM PAK");
                if (notice) rdpq_text_print(NULL,1,46,191,notice);
            }
        } else rdpq_text_printf(NULL,1,81,127,"SCORE %d   HATS %d",e->points,c->lives);
    }
    rdpq_mode_pop();
}
