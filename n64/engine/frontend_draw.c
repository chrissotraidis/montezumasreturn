#include "frontend.h"
#include "hud.h"
#include <libdragon.h>

static sprite_t *title_art,*stone;
static void box(int x,int y,int right,int bottom,color_t color) {
    rdpq_set_mode_fill(color);rdpq_fill_rectangle(x,y,right,bottom);
}
static void text(int font,int style,int x,int y,int width,const char *s) {
    rdpq_text_print(&(rdpq_textparms_t){.style_id=style,.width=width,.align=ALIGN_CENTER},font,x,y,s);
}
void frontend_art_init(void) {
    title_art=sprite_load("rom:/menu/title.sprite");stone=sprite_load("rom:/menu/stone.sprite");
    assertf(title_art && stone,"frontend: missing retail artwork");
    const char *paths[]={"rom:/menu/body.font64","rom:/menu/heading.font64","rom:/menu/small.font64"};
    for(int i=0;i<3;++i){
        rdpq_font_t *f=rdpq_font_load(paths[i]);assertf(f,"frontend: missing font");
        rdpq_font_style(f,0,&(rdpq_fontstyle_t){.color=RGBA32(255,237,194,255),.outline_color=RGBA32(20,13,9,255)});
        rdpq_font_style(f,1,&(rdpq_fontstyle_t){.color=RGBA32(207,181,136,255),.outline_color=RGBA32(20,13,9,255)});
        rdpq_font_style(f,2,&(rdpq_fontstyle_t){.color=RGBA32(255,204,92,255),.outline_color=RGBA32(20,13,9,255)});
        rdpq_text_register_font(2+i,f);
    }
    hud_use_retail_skin();
}
static void tiled(int x,int y,int right,int bottom) {
    rdpq_set_scissor(x,y,right,bottom);
    rdpq_set_mode_standard();rdpq_mode_filter(FILTER_BILINEAR);
    // A 64x32 RGBA16 strip fills TMEM. Reuse it across the width of the
    // panel and at each vertical repetition before fetching the next strip.
    const surface_t pixels=sprite_get_pixels(stone);
    const rdpq_texparms_t wrap={.s.repeats=REPEAT_INFINITE};
    for(int row=0;row<pixels.height && y+row<bottom;row+=32){
        const int remaining=bottom-y-row;
        const int height=remaining<32 ? remaining : 32;
        rdpq_tex_upload_sub(TILE0,&pixels,&wrap,0,row,pixels.width,row+height);
        for(int top=y+row;top<bottom;top+=pixels.height)
            rdpq_texture_rectangle(TILE0,x,top,right,top+height,0,row);
    }
    rdpq_set_scissor(0,0,320,240);
}
static void panel(int x,int y,int right,int bottom) {
    box(x+3,y+4,right+3,bottom+4,RGBA32(12,8,6,255));
    box(x,y,right,bottom,RGBA32(151,101,42,255));
    box(x+1,y+1,right-1,bottom-1,RGBA32(235,190,101,255));
    box(x+3,y+3,right-2,bottom-2,RGBA32(53,33,20,255));
    tiled(x+5,y+5,right-5,bottom-5);
    for(int side=0;side<2;++side){
        int px=side ? right-7 : x+3;
        for(int py=y+12;py<bottom-10;py+=18)box(px,py,px+4,py+5,RGBA32(119,78,36,255));
    }
}
void frontend_hud_background(void) {
    tiled(0,0,320,34);tiled(0,221,320,240);
    box(0,33,320,34,RGBA32(200,153,74,255));
    box(0,34,320,35,RGBA32(58,37,22,255));
    box(0,220,320,221,RGBA32(200,153,74,255));
    box(0,221,320,222,RGBA32(58,37,22,255));
}
static void row(const frontend_t *m,unsigned i,int top) {
    const int y=top+(int)i*20;
    if(i==m->selected){
        box(45,y-13,275,y+5,RGBA32(76,47,23,255));
        box(46,y-13,274,y-12,RGBA32(183,132,61,255));
        box(46,y+4,274,y+5,RGBA32(28,19,12,255));
        box(51,y-6,58,y-3,RGBA32(255,201,80,255));
        box(53,y-8,56,y-1,RGBA32(255,201,80,255));
    }
    text(2,i==m->selected ? 0 : 1,60,y,200,frontend_item(m,i));
}
void frontend_draw(const frontend_t *m,int score,int lives,int treasure,int total) {
    rdpq_mode_push();
    if(m->screen==MENU_ATTRACT || m->screen==MENU_TITLE){
        rdpq_set_mode_standard();rdpq_mode_filter(FILTER_BILINEAR);rdpq_sprite_blit(title_art,0,0,NULL);
        if(m->screen==MENU_ATTRACT){
            box(83,212,237,234,RGBA32(40,23,14,255));
            box(83,212,237,213,RGBA32(200,146,63,255));
            text(2,0,83,228,154,"Press Start");
            text(4,0,6,13,112,"TEMPLE DEMO");
        }else{
            panel(29,121,291,230);
            text(4,2,40,139,240,"TEMPLE");
            for(unsigned i=0;i<frontend_count(m);++i)row(m,i,158);
            if(m->notice)text(4,2,36,222,248,m->notice);
            else text(4,1,36,222,248,"A  SELECT     B  BACK");
        }
        rdpq_mode_pop();return;
    }
    tiled(0,0,320,240);panel(22,15,298,224);
    const char *heading="Paused";
    if(m->screen==MENU_CONTROLS)heading="Controls";
    if(m->screen==MENU_RESTART)heading="Restart Temple?";
    if(m->screen==MENU_LEAVE)heading="Return to Title?";
    if(m->screen==MENU_LOAD)heading="Load Game?";
    if(m->screen==MENU_COMPLETE)heading="Temple Complete!";
    if(m->screen==MENU_GAME_OVER)heading="Game Over";
    text(3,2,30,45,260,heading);
    box(48,55,272,56,RGBA32(150,105,46,255));
    if(m->screen==MENU_CONTROLS){
        const char *pad[]={"Stick","A","B / Z","C Left / Right","C Up / Down","Start","L / R in Pause"};
        const char *keys[]={"Arrow keys","Space","X / Z","A / D","W / S","Enter","Q / E in Pause"};
        const char *actions[]={"Move / turn / climb","Jump / let go","Kick / punch","Strafe","Look up / down","Pause / resume","Save / load"};
        text(4,2,35,72,250,m->controls_page ? "DEFAULT KEYBOARD PROFILE" : "NINTENDO 64 CONTROLLER");
        for(unsigned i=0;i<7;++i){
            int y=91+(int)i*15;
            rdpq_text_print(&(rdpq_textparms_t){.style_id=0},4,43,y,m->controls_page ? keys[i] : pad[i]);
            rdpq_text_print(&(rdpq_textparms_t){.style_id=1},4,151,y,actions[i]);
        }
        text(4,1,32,211,256,"L / R  CHANGE PAGE     B  BACK");
    }else if(m->screen==MENU_PAUSE){
        rdpq_text_printf(&(rdpq_textparms_t){.style_id=1,.width=250,.align=ALIGN_CENTER},4,35,71,"TEMPLE     SCORE %06d     HATS %d",score,lives);
        for(unsigned i=0;i<frontend_count(m);++i)row(m,i,94);
        text(4,m->notice ? 2 : 1,32,211,256,m->notice ? m->notice : "A  SELECT     B / START  RESUME");
    }else{
        const bool end=m->screen==MENU_COMPLETE || m->screen==MENU_GAME_OVER;
        if(end){
            rdpq_text_printf(&(rdpq_textparms_t){.width=250,.align=ALIGN_CENTER},2,35,86,"Score  %06d",score);
            rdpq_text_printf(&(rdpq_textparms_t){.style_id=1,.width=250,.align=ALIGN_CENTER},4,35,105,"TREASURE %d / %d     HATS %d",treasure,total,lives);
        }else{
            text(4,1,35,85,250,"Current unsaved progress will be lost.");
            text(4,1,35,102,250,"Choose Go Back to keep playing.");
        }
        for(unsigned i=0;i<frontend_count(m);++i)row(m,i,142);
        text(4,1,32,211,256,end ? "A  SELECT" : "A  SELECT     B  BACK");
    }
    rdpq_mode_pop();
}
