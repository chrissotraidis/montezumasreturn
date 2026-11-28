#include "stage_paths.h"
#include "hud.h"
#include <libdragon.h>
#include <math.h>
#include <stdarg.h>
#include <string.h>

// Bounded CPU text layouts; font commands consume the glyph data immediately.
enum { HUD_LABELS=9, HUD_TEXT_BYTES=64 };
typedef struct {
    char text[HUD_TEXT_BYTES];
    bool valid;
    rspq_block_t *commands;
    union {
        uint64_t alignment;
        uint8_t bytes[sizeof(rdpq_paragraph_t)+HUD_TEXT_BYTES*sizeof(rdpq_paragraph_char_t)];
    } storage;
} hud_label_t;
static hud_label_t labels[HUD_LABELS];
static rspq_syncpoint_t labels_last_use;
static bool labels_submitted;
static bool retail_skin;
static void label(int slot,float x,float y,const char *format,...) {
    char text[HUD_TEXT_BYTES];
    va_list args;va_start(args,format);
    const int length=vsnprintf(text,sizeof text,format,args);va_end(args);
    if (length<0) return;
    if (length>=(int)sizeof text) {
        va_start(args,format);rdpq_text_vprintf(NULL,retail_skin ? 4 : 1,x,y,format,args);va_end(args);
        return;
    }
    hud_label_t *cache=&labels[slot];
    rdpq_paragraph_t *layout=(rdpq_paragraph_t *)cache->storage.bytes;
    if (!cache->valid || strcmp(cache->text,text)) {
        // Only the previous HUD can reference the old block. Waiting for its
        // syncpoint avoids draining this frame's newly submitted scene too.
        // Font atlases remain owned by the HUD for the whole game session.
        if (cache->commands) {
            if (labels_submitted) rspq_syncpoint_wait(labels_last_use);
            rspq_block_free(cache->commands);cache->commands=NULL;
        }
        layout->capacity=HUD_TEXT_BYTES;
        rdpq_paragraph_builder_begin(NULL,retail_skin ? 4 : 1,layout);
        rdpq_paragraph_builder_span(text,length);
        rdpq_paragraph_builder_end();
        memcpy(cache->text,text,(size_t)length+1);cache->valid=true;
        rspq_block_begin();
        rdpq_paragraph_render(layout,x,y);
        cache->commands=rspq_block_end();
    }
    rspq_block_run(cache->commands);
}

static const char *notice;
static const char *complete_title, *play_again, *restart_label;
void hud_notice(const char *message) { notice=message; }
static sprite_t *health_atlas;
void hud_use_retail_skin(void) {
    if (!health_atlas) health_atlas=sprite_load(MENU_ROM("health.sprite"));
    assertf(health_atlas,"HUD: missing retail health rail");
    retail_skin=true;
}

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

static struct {
    bool initialized, checkpoint;
    int treasure, pickup_count;
    float pickup_until, checkpoint_until;
} feedback;

// A restored save or a new game establishes a fresh HUD baseline.
void hud_reset_feedback(void) {
    memset(&feedback, 0, sizeof feedback);
}

// Fixed silhouettes keep changing digits and meter fills clean on the
// history-preserving renderer. All live indicators sit inside TV margins.
static void temple_hud(const player_t *p, const actors_t *a, bool checkpoint, float seconds) {
    if (feedback.initialized) {
        if (a->treasure > feedback.treasure) {
            const int gained=a->treasure-feedback.treasure;
            feedback.pickup_count=seconds<feedback.pickup_until ? feedback.pickup_count+gained : gained;
            feedback.pickup_until=seconds+1.25f;
        }
        if (checkpoint && !feedback.checkpoint) feedback.checkpoint_until=seconds+2.5f;
    }
    feedback.initialized=true;
    feedback.checkpoint=checkpoint;
    feedback.treasure=a->treasure;
    const bool pickup=seconds<feedback.pickup_until;

    const color_t shadow=RGBA32(35,22,17,255), brass=RGBA32(190,140,62,255);
    const int health=(int)ceilf(50*fminf(1,fmaxf(0,p->health)));
    // One upload holds the empty and full rail. Restore the entire meter on
    // every retained frame, then reveal the gradient across its five cells.
    const surface_t meter=sprite_get_pixels(health_atlas);
    rdpq_set_mode_standard();
    rdpq_tex_upload(TILE0,&meter,NULL);
    rdpq_texture_rectangle(TILE0,20,18,92,32,0,0);
    if(health>0){
        const int width=health+(health-1)/10;
        rdpq_texture_rectangle(TILE0,29,23,29+width,28,9,19);
    }
    // Stepped heart and faceted turquoise stone read at native resolution.
    box(13,18,17,21,shadow);box(18,18,22,21,shadow);
    box(12,20,23,25,shadow);box(14,25,21,27,shadow);box(16,27,19,29,shadow);
    box(14,20,17,22,RGBA32(255,167,116,255));
    box(19,20,21,22,RGBA32(255,167,116,255));
    box(14,22,21,24,RGBA32(215,63,45,255));box(16,24,19,26,RGBA32(215,63,45,255));
    box(247,17,305,33,shadow);
    if(p->water_mode || p->air<1){
        label(0,250,29,"AIR %d%%",(int)(100*fminf(1,fmaxf(0,p->air))));
    }else if(seconds<feedback.checkpoint_until){
        box(247,17,305,18,brass);
        label(2,248,29,"Checkpoint");
    }else{
        if(pickup){
            box(247,17,305,18,brass);
            box(247,32,305,33,brass);
            box(249,24,260,25,RGBA32(255,232,138,255));
        }
        box(251,21,258,28,RGBA32(15,105,110,255));
        box(253,19,256,30,RGBA32(61,202,179,255));
        box(251,22,255,24,RGBA32(187,255,217,255));
        if (pickup && feedback.pickup_count>1)
            label(1,262,29,"+%d",feedback.pickup_count);
        else
            label(1,262,29,"%d/%d",a->treasure,a->treasure_total);
    }
}

void hud_draw(const player_t *p, const events_t *e, const actors_t *a,
              const campaign_t *c, const char *room, bool paused, bool live) {
    rdpq_mode_push();
    const color_t dark = RGBA32(35,24,17,255), gold = RGBA32(182,131,49,255);
    if(retail_skin)temple_hud(p,a,e->checkpoint,c->seconds);
    else {
        box(0,0,320,34,dark); box(0,33,320,35,gold);
        box(0,221,320,240,dark); box(0,220,320,222,gold);
        const unsigned seconds = (unsigned)(c->time_limit ? c->remaining : c->seconds);
        label(0,8,12,"SCORE %06d",e->points);
        label(1,136,12,"HATS %d",c->lives);
        label(2,228,12,"TIME %u:%02u",seconds/60,seconds%60);
        label(3,8,27,"HEALTH");
        box(59,18,168,29,RGBA32(108,72,32,255));
        box(61,20,166,27,RGBA32(48,40,30,255));
        const int width = (int)(105 * fminf(1,fmaxf(0,p->health)));
        if (width) box(61,20,61+width,27,p->health>.3f ? RGBA32(129,189,77,255) : RGBA32(218,68,39,255));
        label(4,185,27,"TREASURE %d/%d",a->treasure,a->treasure_total);
        label(5,8,234,"%.8s",room);
        if (e->checkpoint) label(6,90,234,"BOSS CHECKPOINT");
        else if (p->water_mode || p->air<1)
            label(6,90,234,"AIR %d%%",(int)(100*fminf(1,fmaxf(0,p->air))));
        if (live) label(7,235,234,"START: PAUSE");
    }
    if (c->time_limit && c->seconds < 5 && !paused && !e->complete && !campaign_finished(c))
        label(8,70,108,"%s",c->objective[0] && *c->objective[0] ? c->objective[0] : "COLLECT ALL TREASURES");
    if (paused || e->complete || campaign_finished(c)) {
        const int bottom=paused && live ? 204 : 173;
        box(35,65,285,bottom,gold); box(38,68,282,bottom-3,dark);
        const char *title = e->complete ? complete_title : c->bonus_perfect ? "BONUS COMPLETE" : campaign_timed_out(c) ? "TIME UP" : c->game_over ? "NO HATS LEFT" : "PAUSED";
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
    labels_last_use=rspq_syncpoint_new();labels_submitted=true;
}
