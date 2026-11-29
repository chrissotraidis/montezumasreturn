#include "stage_paths.h"
#include "frontend.h"
#include "hud.h"
#include <libdragon.h>
#include <stdio.h>

static sprite_t *title_art,*stone,*temple,*hat;
static void box(int x,int y,int right,int bottom,color_t color) {
    rdpq_set_mode_fill(color);rdpq_fill_rectangle(x,y,right,bottom);
}
static void text(int font,int style,int x,int y,int width,const char *s) {
    rdpq_text_print(&(rdpq_textparms_t){.style_id=style,.width=width,.align=ALIGN_CENTER},font,x,y,s);
}
void frontend_art_init(void) {
    title_art=sprite_load(MENU_ROM("title.sprite"));stone=sprite_load(MENU_ROM("stone.sprite"));
    temple=sprite_load(MENU_ROM("temple.sprite"));
    hat=sprite_load(MENU_ROM("hat.sprite"));
    assertf(title_art && stone && temple && hat,"frontend: missing retail artwork");
    frontend_hud_art_init();
}
void frontend_hud_art_init(void) {
    const char *paths[]={MENU_ROM("body.font64"),MENU_ROM("heading.font64"),MENU_ROM("small.font64")};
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
// The level portrait includes the retail 80x80 carved frame. Keep its corners
// at their authored pixel size and stretch only the straight rails.
static void temple_tablet(int x,int y,int width,int height) {
    const int edge=6;
    const int src[]={0,edge,80-edge,80};
    const int dx[]={0,edge,width-edge,width},dy[]={0,edge,height-edge,height};
    tiled(x+edge,y+edge,x+width-edge,y+height-edge);
    rdpq_set_mode_standard();
    for(int row=0;row<3;++row){
        for(int col=0;col<3;++col){
            if(row==1 && col==1)continue;
            int w=src[col+1]-src[col],h=src[row+1]-src[row];
            rdpq_sprite_blit(temple,x+dx[col],y+dy[row],&(rdpq_blitparms_t){
                .s0=src[col],.t0=src[row],.width=w,.height=h,
                .scale_x=(float)(dx[col+1]-dx[col])/w,.scale_y=(float)(dy[row+1]-dy[row])/h});
        }
    }
}

static void cover(void) {
    rdpq_set_mode_standard();
    rdpq_mode_filter(FILTER_BILINEAR);
    rdpq_sprite_blit(title_art,0,0,NULL);
}

static void left(int font,int style,int x,int y,const char *s) {
    rdpq_text_print(&(rdpq_textparms_t){.style_id=style},font,x,y,s);
}

static void cursor(int x,int y) {
    for(int i=0;i<5;++i)
        box(x+i*2,y-5+i,x+i*2+2,y+6-i,RGBA32(255,202,89,255));
}

static void row(const frontend_t *m,unsigned i,int x,int y,int right) {
    bool selected=i==m->selected;
    if(selected){
        box(x-4,y-14,right,y+4,RGBA32(86,60,29,255));
        cursor(x,y-5);
    }
    left(2,selected ? 2 : 0,x+16,y,frontend_item(m,i));
}

static void button(int x,int y,char key,const char *action) {
    color_t face=key=='A' ? RGBA32(44,85,174,255) : RGBA32(31,111,70,255);
    box(x+2,y-10,x+13,y+3,face);
    box(x,y-8,x+15,y+1,face);
    char letter[]={key,0};
    text(4,0,x,y,15,letter);
    left(4,0,x+18,y,action);
}

// Wide caps keep the original controller labels readable at 320x240.
static void keycap(int x,int y,int width,const char *label,color_t face) {
    box(x+2,y-11,x+width-2,y+3,face);
    box(x,y-9,x+width,y+1,face);
    text(4,0,x,y,width,label);
}

static void c_buttons(int x,int y,bool vertical) {
    const color_t face=RGBA32(155,102,17,255), arrow=RGBA32(255,229,155,255);
    for(int second=0;second<2;++second){
        int cx=x+8+19*second, cy=y-4;
        box(cx-6,cy-7,cx+7,cy+7,face);box(cx-8,cy-5,cx+9,cy+5,face);
        for(int i=0;i<4;++i){
            int offset=second ? 3-i : i-3;
            if(vertical)box(cx-i,cy+offset,cx+i+1,cy+offset+1,arrow);
            else box(cx+offset,cy-i,cx+offset+1,cy+i+1,arrow);
        }
    }
}

static void controls_page(bool keyboard) {
    const color_t shoulder=RGBA32(81,78,83,255);
    const int left_x=32, right_x=174;
    left(4,2,left_x,73,keyboard ? "ARES KEYBOARD PRESET" : "NINTENDO 64 CONTROLLER");
    if(keyboard){
        const char *keys[]={"Arrow keys","Space","X / Z","A / D","W / S","Enter","Q / E in Pause"};
        const char *actions[]={"Move / turn / climb","Jump / let go","Kick / punch","Strafe","Look up / down","Pause / resume","Save / load"};
        for(unsigned i=0;i<7;++i){
            left(2,0,left_x,92+16*i,keys[i]);
            left(2,0,145,92+16*i,actions[i]);
        }
        left(4,1,left_x,211,"Q / E   Controller");
        keycap(226,211,18,"X",shoulder);left(4,0,248,211,"Back");
        return;
    }
    keycap(left_x,94,39,"STICK",shoulder);left(2,0,80,94,"Move / turn / climb");
    keycap(left_x,115,17,"A",RGBA32(44,85,174,255));left(2,0,54,115,"Jump / let go");
    keycap(right_x,115,39,"START",RGBA32(147,49,46,255));left(2,0,218,115,"Pause");
    keycap(left_x,135,17,"B",RGBA32(31,111,70,255));left(2,0,54,135,"Kick");
    keycap(right_x,135,17,"Z",shoulder);left(2,0,196,135,"Punch");
    c_buttons(left_x,155,false);left(2,0,75,155,"Strafe");
    c_buttons(right_x,155,true);left(2,0,217,155,"Look");
    left(4,2,left_x,176,"WHILE PAUSED");
    keycap(left_x,192,17,"L",shoulder);left(2,0,54,192,"Save game");
    keycap(right_x,192,17,"R",shoulder);left(2,0,196,192,"Load game");
    left(4,1,left_x,211,"L / R   Ares keys");button(226,211,'B',"Back");
}

void frontend_draw_expansion_pak(void) {
    rdpq_mode_push();
    cover();
    temple_tablet(21,81,278,130);
    box(30,91,290,201,RGBA32(25,22,22,255));
    text(3,2,30,119,260,"Expansion Pak required");
    text(2,0,30,142,260,"Power off and install the Expansion Pak.");
    text(2,0,30,170,260,"Using an emulator? Select 8 MiB RAM");
    text(2,0,30,188,260,"and restart the game.");
    rdpq_mode_pop();
}

#ifdef MR64_ASSEMBLED
static sprite_t *map,*stage_portrait;
static menu_stage_t portrait_stage;
void frontend_close_map(void) {
    if (map) {rspq_wait();sprite_free(map);map=NULL;}
}
static void stage_map(const frontend_t *m) {
    static const char *const maps[STAGE_COUNT]={
        MENU_ROM("campaign-map.sprite"), MENU_ROM("campaign-map.sprite"),
        MENU_ROM("campaign-map-lair.sprite"), MENU_ROM("campaign-map-dragonfly.sprite"),
        MENU_ROM("campaign-map-monkey.sprite"), MENU_ROM("campaign-map-circus.sprite"),
        MENU_ROM("campaign-map-spikes.sprite"), MENU_ROM("campaign-map-rat.sprite"), MENU_ROM("campaign-map-halls.sprite")
    };
    if (!map) map=sprite_load(maps[m->unlocked]);
    assertf(map,"Missing campaign map");
    rdpq_set_mode_standard();
    rdpq_sprite_blit(map,0,0,NULL);
    static const int emblem_x[STAGE_COUNT]={160,120,160,200,98,139,180,221,160};
    static const int emblem_y[STAGE_COUNT]={68,114,114,114,162,162,162,162,207};
    const int x=emblem_x[m->selected], y=emblem_y[m->selected];
    const color_t gold=RGBA32(255,209,83,255);
    for (int side=-1;side<=1;side+=2) {
        int left=x+side*22;
        box(left,y-11,left+2,y+11,gold);
        box(left-(side>0 ? 5 : 0),y-12,left+(side<0 ? 7 : 2),y-10,gold);
        box(left-(side>0 ? 5 : 0),y+10,left+(side<0 ? 7 : 2),y+12,gold);
    }
    box(49,16,271,40,RGBA32(38,24,14,255));
    text(3,2,49,34,222,frontend_stage_name(m->selected));
    if (frontend_boss_available(m)) {
        box(192,43,306,61,RGBA32(38,24,14,255));
        button(199,57,'L',"Boss start");
    }
    char percent_label[16];
    const char *bonus_caption="Bonus round";
    if (m->perfect_bonuses&(1u<<m->selected)) bonus_caption="Bonus cleared";
    else if (m->best_bonus_percent[m->selected]) {
        snprintf(percent_label,sizeof percent_label,"Bonus %u%%",(unsigned)m->best_bonus_percent[m->selected]);
        bonus_caption=percent_label;
    }
    if (m->unlocked==STAGE_HALLS) {
        box(4,187,134,225,RGBA32(38,24,14,255));
        box(186,187,316,225,RGBA32(38,24,14,255));
        rdpq_text_printf(NULL,4,10,201,"Score  %d",m->map_score);
        if (frontend_bonus_available(m)) button(194,201,'R',bonus_caption);
        else left(4,1,191,201,"Bonus restricted");
        left(4,0,10,219,"Up / Down   Choose");
        button(213,219,'A',"Enter");
        return;
    }
    box(34,187,286,225,RGBA32(38,24,14,255));
    rdpq_text_printf(NULL,4,45,201,"Score  %d",m->map_score);
    if (frontend_bonus_available(m)) button(164,201,'R',bonus_caption);
    else left(4,1,153,201,"Bonus round restricted");
    left(4,0,45,219,"Up / Down   Choose stage");
    button(211,219,'A',"Enter");
}
#endif

void frontend_draw(const frontend_t *m,int score,int lives,int treasure,int total, unsigned seconds, bool checkpoint) {
    const color_t ink=RGBA32(25,22,22,255), brass=RGBA32(179,131,68,255);
    rdpq_mode_push();
    sprite_t *portrait=temple;
    const char *stage_name="TEMPLE";
#ifdef MR64_ASSEMBLED
    if (stage_portrait && portrait_stage!=m->stage) {
        rspq_wait();sprite_free(stage_portrait);stage_portrait=NULL;
    }
    if (m->stage!=STAGE_TEMPLE) {
        if (!stage_portrait) {
            static const char *const portraits[STAGE_COUNT]={
                NULL, MENU_ROM("cat.sprite"), MENU_ROM("lair.sprite"), MENU_ROM("dragonfly.sprite"), MENU_ROM("monkey.sprite"), MENU_ROM("circus.sprite"), MENU_ROM("spikes.sprite"), MENU_ROM("rat.sprite"), MENU_ROM("halls.sprite")
            };
            stage_portrait=sprite_load(portraits[m->stage]);
            assertf(stage_portrait,"Missing stage portrait");
            portrait_stage=m->stage;
        }
        static const char *const captions[STAGE_COUNT]={"TEMPLE","CAT CAVES","LAVALORD","DRAGONFLY","MONKEY","CIRCUS","SPIKES","RAT RACE","HALLS"};
        stage_name=captions[m->stage];
        portrait=stage_portrait;
    }
    if (m->in_bonus) stage_name="BONUS ROUND";
    if (m->screen==MENU_STAGE_MAP) { stage_map(m);rdpq_mode_pop();return; }
#endif
    if(!frontend_over_scene(m->screen))cover();
    if(m->screen==MENU_ATTRACT){
        box(105,201,215,223,ink);
        text(2,2,105,217,110,"PRESS START");
    }else if(m->screen==MENU_TITLE){
        // The Pak result gets its own line. Keep the choice and both button
        // prompts visible so an unsuccessful load has an obvious way out.
        int x=m->notice ? 96 : 149, y=m->notice ? 86 : 108;
#ifdef MR64_ASSEMBLED
        y-=20;
#endif
        temple_tablet(x,y,306-x,228-y);
#ifdef MR64_ASSEMBLED
        text(3,2,x+6,y+26,294-x,m->active_name[0] ? m->active_name : "Adventure");
#else
        text(3,2,x+6,y+26,294-x,"Temple Demo");
#endif
        box(x+9,y+32,297,y+33+20*frontend_count(m),ink);
        for(unsigned i=0;i<frontend_count(m);++i)row(m,i,x+15,y+47+20*i,294);
        if(m->notice){
            box(x+9,182,297,201,ink);
            text(4,2,x+11,195,284-x,m->notice);
        }
        button(165,216,'A',"Select");button(239,216,'B',"Back");
#ifdef MR64_ASSEMBLED
    }else if(m->screen==MENU_PLAYERS){
        temple_tablet(43,18,234,205);
        text(3,2,52,43,216,"Players");
        box(54,50,266,153,ink);
        const unsigned first=m->selected>4 ? m->selected-4 : 0;
        for (unsigned i=first;i<frontend_count(m) && i<first+5;++i)
            row(m,i,62,66+19*(i-first),258);
        if (m->notice) text(4,2,49,175,222,m->notice);
        button(78,202,'A',"Select");button(177,202,'B',"Back");
    }else if(m->screen==MENU_PLAYER_NAME){
        temple_tablet(34,12,252,216);
        text(3,2,42,35,236,"New player");
        box(54,41,266,60,ink);
        text(4,2,58,55,204,m->editing_name[0] ? m->editing_name : "Enter a name");
        for (unsigned i=0;i<36;++i) {
            const int x=65+32*(i%6),y=76+15*(i/6);
            if (i==m->selected) box(x-3,y-12,x+20,y+2,RGBA32(89,59,32,255));
            const char letter[]={frontend_letters[i],0};text(4,i==m->selected ? 2 : 0,x,y,17,letter);
        }
        if (m->notice) text(4,2,43,167,234,m->notice);
        button(56,188,'A',"Add");button(129,188,'L',"Delete");button(215,188,'B',"Back");
        text(4,2,45,209,230,"D-pad to choose   Start to save");
    }else if(m->screen==MENU_STAGE_SAVES){
        temple_tablet(41,23,238,195);
        text(3,2,51,48,218,"Load Game");
        box(52,52,268,156,ink);
        const unsigned first=m->selected>4 ? m->selected-4 : 0;
        for (unsigned i=first;i<frontend_count(m) && i<first+5;++i)
            row(m,i,63,70+20*(i-first),260);
        if (m->notice) {
            box(48,159,272,183,ink);
            text(4,2,49,175,222,m->notice);
        }
        if (m->boss_layouts) {
            button(53,201,'A',"Stage");button(122,201,'L',"Boss save");button(213,201,'B',"Back");
        } else {button(89,201,'A',"Load");button(184,201,'B',"Back");}
#endif
    }else if(m->screen==MENU_PAUSE){
        temple_tablet(18,18,284,204);
        // Recess the choices into the tablet so the stone grain stays outside
        // the letters. The left column is the current expedition's inventory.
        box(136,48,289,180,ink);
        left(3,2,146,43,"Paused");
        text(4,2,27,42,100,stage_name);
        rdpq_set_mode_standard();
        rdpq_sprite_blit(portrait,37,49,NULL);
        for(unsigned i=0;i<frontend_count(m);++i)row(m,i,144,67+21*i,285);
        box(29,132,126,205,ink);
        left(4,1,34,146,"SCORE");
        rdpq_text_printf(NULL,2,34,160,"%06d",score);
        rdpq_text_printf(NULL,4,34,176,"Treasure  %d/%d",treasure,total);
        rdpq_set_mode_standard();
        rdpq_mode_alphacompare(1);
        rdpq_sprite_blit(hat,32,177,NULL);
        rdpq_text_printf(NULL,2,57,195,"x %d",lives);
        if(m->notice){
            box(136,181,290,198,ink);
            text(4,2,138,194,150,m->notice);
        }else{
            rdpq_text_printf(NULL,4,143,195,"Time  %u:%02u",seconds/60,seconds%60);
            if(checkpoint)left(4,2,211,195,"Checkpoint");
        }
        button(145,211,'A',"Select");button(217,211,'B',"Resume");
    }else if(m->screen==MENU_COMPLETE || m->screen==MENU_GAME_OVER){
        temple_tablet(22,22,276,196);
        int result_font=3;
        const char *complete="Temple Complete!";
#ifdef MR64_ASSEMBLED
        if (m->stage==STAGE_SPIKES) { complete="Spikes 'n' Skulls Complete!";result_font=2; }
        if (m->stage==STAGE_HALLS) {complete="Halls of Montezuma Complete!"; result_font=2;}
        if (m->stage==STAGE_RAT) complete="Rat Race Complete!";
        if (m->stage==STAGE_CIRCUS) { complete="Aztec Circus Complete!";result_font=2; }
        if (m->stage==STAGE_MONKEY) { complete="Monkey Madness Complete!";result_font=2; }
        if (m->stage==STAGE_DRAGONFLY) { complete="Dragonfly Dungeon Complete!";result_font=2; }
        if (m->stage==STAGE_CAT) complete="Cat Caves Complete!";
        if (m->stage==STAGE_LAIR && m->screen==MENU_COMPLETE) {
            complete="Lair of the Lavalord Complete!";
            result_font=2;
        }
#endif
        const char *heading=m->screen==MENU_COMPLETE ? complete : "Game Over";
#ifdef MR64_ASSEMBLED
        if (m->in_bonus) heading=m->screen==MENU_COMPLETE ? "Perfect! Restart?" : "Restart bonus round?";
#endif
        text(result_font,2,30,50,260,heading);
        if(m->stage_bonus){
            rdpq_set_mode_standard();
            rdpq_sprite_blit(portrait,39,57,&(rdpq_blitparms_t){.scale_x=.8f,.scale_y=.8f});
            box(112,57,282,148,ink);
            left(4,2,121,72,"FINAL SCORE");
            rdpq_text_printf(NULL,3,121,94,"%06d",score+m->health_points+m->hat_points);
            left(4,1,121,109,"Stage score");rdpq_text_printf(NULL,4,221,109,"%d",score);
            left(4,1,121,125,"Health bonus");rdpq_text_printf(NULL,4,221,125,"+%d",m->health_points);
            left(4,1,121,141,"Spare hats");rdpq_text_printf(NULL,4,221,141,"+%d",m->hat_points);
            rdpq_text_printf(NULL,4,36,135,"Treasure  %d/%d",treasure,total);
            rdpq_text_printf(NULL,4,36,148,"Time  %u:%02u",seconds/60,seconds%60);
        }else{
            rdpq_set_mode_standard();
            rdpq_sprite_blit(portrait,40,61,NULL);
            box(130,61,280,141,ink);
            left(4,1,138,76,"SCORE");
            rdpq_text_printf(NULL,3,137,99,"%06d",score);
            rdpq_text_printf(NULL,2,138,118,"Treasure  %d / %d",treasure,total);
            rdpq_text_printf(NULL,4,138,135,"Hats  %d      Time  %u:%02u",lives,seconds/60,seconds%60);
        }
        for(unsigned i=0;i<frontend_count(m);++i)row(m,i,92,163+21*i,234);
        button(130,205,'A',"Select");
    }else if(frontend_over_scene(m->screen)){
        const char *heading="Load Game?";
        const char *detail="Return to your last Pak save.";
        if(m->screen==MENU_RESTART){
            heading="Restart Temple?";
            detail="Start at the Temple entrance.";
#ifdef MR64_ASSEMBLED
            if (m->stage==STAGE_SPIKES) {heading="Restart Spikes 'n' Skulls?";detail="Start at the stage entrance.";}
            if (m->stage==STAGE_HALLS) {heading="Restart Halls?";detail="Start at the stage entrance.";}
            if (m->stage==STAGE_RAT) {heading="Restart Rat Race?";detail="Start at the stage entrance.";}
            if (m->stage==STAGE_CIRCUS) {heading="Restart Aztec Circus?";detail="Start at the stage entrance.";}
            if (m->stage==STAGE_MONKEY) {heading="Restart Monkey Madness?";detail="Start at the stage entrance.";}
            if (m->stage==STAGE_LAIR) {heading="Restart Lair?";detail="Start at the Lair entrance.";}
            if (m->stage==STAGE_DRAGONFLY) {heading="Restart Dragonfly?";detail="Start at the dungeon entrance.";}
            if (m->stage==STAGE_CAT) {heading="Restart Cat Caves?";detail="Start at the cave entrance.";}
#endif
        }else if(m->screen==MENU_LEAVE){
            heading="Return to Title?";
            detail="Leave this Temple run.";
#ifdef MR64_ASSEMBLED
            if (m->stage==STAGE_SPIKES) detail="Leave this Spikes 'n' Skulls run.";
            if (m->stage==STAGE_HALLS) detail="Leave this Halls run.";
            if (m->stage==STAGE_RAT) detail="Leave this Rat Race run.";
            if (m->stage==STAGE_CIRCUS) detail="Leave this Aztec Circus run.";
            if (m->stage==STAGE_MONKEY) detail="Leave this Monkey Madness run.";
            if (m->stage==STAGE_LAIR) detail="Leave this Lair run.";
            if (m->stage==STAGE_DRAGONFLY) detail="Leave this Dragonfly run.";
            if (m->stage==STAGE_CAT) detail="Leave this Cat Caves run.";
#endif
        }
#ifdef MR64_ASSEMBLED
        if (m->in_bonus && m->screen==MENU_RESTART) {heading="Restart bonus round?";detail="Reset the bonus timer.";}
        if (m->in_boss && m->screen==MENU_RESTART) {heading="Restart boss?";detail="Use your earned checkpoint.";}
        if (frontend_leave_to_map(m) && m->screen==MENU_LEAVE) {
            heading="Return to stage map?";
            detail=m->in_bonus ? "Leave this bonus round." : "Leave this stage.";
        }
#endif
        temple_tablet(41,42,238,156);
        text(3,2,49,71,222,heading);
        box(51,78,269,169,ink);
        text(2,0,53,95,214,detail);
        text(4,1,53,111,214,"Unsaved progress will be lost.");
        for(unsigned i=0;i<frontend_count(m);++i)row(m,i,67,136+22*i,253);
        button(91,185,'A',"Select");button(176,185,'B',"Back");
    }else{
        box(16,16,304,224,ink);
        tiled(16,16,304,55);
        box(16,54,304,56,brass);
        left(3,2,32,43,"Controls");
        controls_page(m->controls_page);
    }
    rdpq_mode_pop();
}
