#include "frontend.h"
#include <stddef.h>

static void enter(frontend_t *m, menu_screen_t screen) {
    m->screen=screen;m->selected=0;m->repeat=0;m->wait_neutral=true;m->notice=NULL;
}
static void open_submenu(frontend_t *m,menu_screen_t screen) {
    m->parent=m->screen;
    m->parent_selection=m->selected;
    enter(m,screen);
}
static void back_to_parent(frontend_t *m) {
    enter(m,m->parent);
    m->selected=m->parent_selection;
}
void frontend_init(frontend_t *m) { *m=(frontend_t){.screen=MENU_ATTRACT,.wait_neutral=true}; }
bool frontend_blocked(const frontend_t *m) { return m->screen!=MENU_PLAY; }
bool frontend_over_scene(menu_screen_t screen) {
    return screen==MENU_PAUSE || screen==MENU_RESTART || screen==MENU_LEAVE || screen==MENU_LOAD ||
           screen==MENU_COMPLETE || screen==MENU_GAME_OVER;
}
unsigned frontend_count(const frontend_t *m) {
    switch(m->screen){
#ifdef MR64_ASSEMBLED
        case MENU_STAGE_MAP:case MENU_STAGE_SAVES:return 2;
#endif
        case MENU_TITLE:return 3;
        case MENU_PAUSE:return 6;
        case MENU_RESTART:case MENU_LEAVE:case MENU_LOAD:case MENU_COMPLETE:case MENU_GAME_OVER:return 2;
        default:return 0;
    }
}
const char *frontend_item(const frontend_t *m,unsigned item) {
    static const char *title[]={"Start Temple","Load Game","Controls"};
    static const char *pause[]={"Resume","Save Game","Load Game","Controls","Restart Temple","Title Screen"};
    static const char *finished[]={"Play Again","Title Screen"};
    static const char *restart[]={"Go Back","Restart Temple"};
    static const char *leave[]={"Go Back","Return to Title"};
    static const char *load[]={"Go Back","Load Saved Game"};
    if(item>=frontend_count(m))return "";
#ifdef MR64_ASSEMBLED
    if (m->screen==MENU_STAGE_SAVES) return item ? "Cat Caves" : "The Temple";
    if (m->screen==MENU_COMPLETE && m->earned_map && item==0) return "Stage Map";
    if (m->cat_stage) {
        if (m->screen==MENU_TITLE && item==0) return "Start Cat Caves";
        if ((m->screen==MENU_PAUSE && item==4) || (m->screen==MENU_RESTART && item==1)) return "Restart Cat Caves";
    }
#endif
    switch(m->screen){
        case MENU_TITLE:return title[item];case MENU_PAUSE:return pause[item];
        case MENU_RESTART:return restart[item];case MENU_LEAVE:return leave[item];
        case MENU_LOAD:return load[item];default:return finished[item];
    }
}
// Keep a held stick engaged through small variations around the threshold.
int frontend_vertical(frontend_t *m, int stick_y, bool up, bool down) {
    enum { engage=36, release=24 };
    if (stick_y>=engage) m->stick_direction=-1;
    else if (stick_y<=-engage) m->stick_direction=1;
    else if (stick_y*m->stick_direction>=-release) m->stick_direction=0;
    if (up || down) return (int)down-(int)up;
    return m->stick_direction;
}

menu_action_t frontend_step(frontend_t *m,unsigned pressed,int vertical) {
    if(m->screen==MENU_PLAY){if(pressed&MENU_START)enter(m,MENU_PAUSE);return MENU_NONE;}
    if(m->screen==MENU_ATTRACT){if(pressed&(MENU_A|MENU_START))enter(m,MENU_TITLE);return MENU_NONE;}
    if(m->screen==MENU_CONTROLS){
        if(pressed&(MENU_L|MENU_R))m->controls_page^=1;
        if(pressed&(MENU_B|MENU_START))back_to_parent(m);
        return MENU_NONE;
    }
    if(pressed&MENU_B){
        if(m->screen==MENU_PAUSE)enter(m,MENU_PLAY);
        else if(m->screen==MENU_TITLE)enter(m,MENU_ATTRACT);
#ifdef MR64_ASSEMBLED
        else if(m->screen==MENU_STAGE_SAVES)back_to_parent(m);
#endif
        else if(m->screen==MENU_RESTART || m->screen==MENU_LEAVE || m->screen==MENU_LOAD)back_to_parent(m);
        return MENU_NONE;
    }
    if(m->screen==MENU_PAUSE && (pressed&MENU_START)){enter(m,MENU_PLAY);return MENU_NONE;}
    if(m->screen==MENU_PAUSE && (pressed&MENU_L)){m->notice=NULL;return MENU_SAVE_GAME;}
    if(m->screen==MENU_PAUSE && (pressed&MENU_R)){open_submenu(m,MENU_LOAD);return MENU_NONE;}
    if(!vertical){m->wait_neutral=false;m->direction=0;m->repeat=0;}
    else if(!m->wait_neutral){
        bool move=vertical!=m->direction;
        if(move){m->direction=vertical;m->repeat=0;}
        else if(++m->repeat>=18){move=true;m->repeat=12;}
        if(move){
            const unsigned count=frontend_count(m);
            if(count)m->selected=(m->selected+count+(vertical>0 ? 1 : -1))%count;
            m->notice=NULL;
        }
    }
    if(!(pressed&(MENU_A|MENU_START)))return MENU_NONE;
    switch(m->screen){
        case MENU_TITLE:
            if(m->selected==0){enter(m,MENU_PLAY);return MENU_NEW_GAME;}
            if(m->selected==1){
#ifdef MR64_ASSEMBLED
                open_submenu(m,MENU_STAGE_SAVES);m->selected=m->cat_stage;return MENU_NONE;
#else
                m->notice=NULL;return MENU_LOAD_GAME;
#endif
            }
            m->controls_page=0;open_submenu(m,MENU_CONTROLS);break;
        case MENU_PAUSE:
            switch(m->selected){
                case 0:enter(m,MENU_PLAY);break;
                case 1:m->notice=NULL;return MENU_SAVE_GAME;
                case 2:open_submenu(m,MENU_LOAD);break;
                case 3:m->controls_page=0;open_submenu(m,MENU_CONTROLS);break;
                case 4:open_submenu(m,MENU_RESTART);break;
                case 5:open_submenu(m,MENU_LEAVE);break;
            }break;
        case MENU_RESTART:
            if(m->selected){enter(m,MENU_PLAY);return MENU_NEW_GAME;}
            back_to_parent(m);break;
        case MENU_LEAVE:
            if(m->selected)enter(m,MENU_ATTRACT);else back_to_parent(m);break;
        case MENU_LOAD:
            if(m->selected){m->notice=NULL;return MENU_LOAD_GAME;}
            back_to_parent(m);break;
#ifdef MR64_ASSEMBLED
        case MENU_STAGE_SAVES:
            m->notice=NULL;
            return m->selected==(unsigned)m->cat_stage ? MENU_LOAD_GAME : MENU_LOAD_OTHER_STAGE;
        case MENU_STAGE_MAP:
            if (m->selected==1) return MENU_ENTER_CAT;
            enter(m,MENU_PLAY);return MENU_NEW_GAME;
#endif
        case MENU_COMPLETE:case MENU_GAME_OVER:
#ifdef MR64_ASSEMBLED
            if (m->screen==MENU_COMPLETE && m->earned_map && !m->selected) {
                enter(m,MENU_STAGE_MAP);m->selected=1;return MENU_NONE;
            }
#endif
            if(!m->selected){enter(m,MENU_PLAY);return MENU_NEW_GAME;}
            enter(m,MENU_ATTRACT);break;
        default:break;
    }
    return MENU_NONE;
}
void frontend_result(frontend_t *m,bool loading,bool success,const char *message) {
    if(loading && success)enter(m,MENU_PLAY);
    else {if(m->screen==MENU_LOAD)back_to_parent(m);m->notice=message;}
}
#ifdef MR64_ASSEMBLED
void frontend_stage_load_result(frontend_t *m,bool success,const char *message) {
    if (success) {
        m->cat_stage=m->selected==1;
        m->earned_map=false;
    }
    frontend_result(m,true,success,message);
}
#endif
void frontend_finish(frontend_t *m,bool complete,bool timed,float health,int hats) {
    if(m->screen!=MENU_PLAY)return;
    enter(m,complete ? MENU_COMPLETE : MENU_GAME_OVER);
    m->stage_bonus=complete && !timed;
    m->health_points=0;
    m->hat_points=0;
    if(!m->stage_bonus)return;
    // Retail awards the first health step immediately, then tests a descending
    // threshold. The last 16 ms step may carry the meter across a threshold.
    float remaining=health>1.0f ? 1.0f : health;
    float threshold=remaining;
    while(remaining>0){
        remaining-=.016f;
        if(remaining<threshold){
            m->health_points+=500;
            threshold-=.1f;
        }
    }
    if(hats>1)m->hat_points=(hats-1)*5000;
}
