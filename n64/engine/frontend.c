#include "frontend.h"
#include <stddef.h>
#include <string.h>

#ifdef MR64_ASSEMBLED
const char *frontend_stage_directory(menu_stage_t stage) {
    static const char *const dirs[STAGE_COUNT]={"t1","rec","un","water","platter","flingy","t2","christ","wood"};
    return dirs[stage];
}
const char *frontend_boss_directory(menu_stage_t stage) {
    static const char *const dirs[STAGE_COUNT]={"t1x","recx","unx","waterx","platterx","flingyx","t2x","christx","woodx"};
    return dirs[stage];
}
static bool has_boss_start(const frontend_t *m,unsigned stage) {
    return m->boss_layouts && stage<STAGE_COUNT && (m->boss[stage].treasure>0 ||
           stage<(unsigned)m->unlocked || (stage==STAGE_HALLS && m->halls_cleared));
}
bool frontend_leave_to_map(const frontend_t *m) {
    return m->in_boss || m->in_bonus || (m->boss_layouts && m->unlocked>STAGE_TEMPLE) || has_boss_start(m,m->stage);
}
bool frontend_boss_available(const frontend_t *m) {
    return m->screen==MENU_STAGE_MAP && has_boss_start(m,m->selected);
}
const char *frontend_stage_name(menu_stage_t stage) {
    static const char *const names[STAGE_COUNT]={"The Temple","Cat Caves","Lair of the Lavalord","Dragonfly Dungeon","Monkey Madness","Aztec Circus","Spikes 'n' Skulls","Rat Race","Halls of Montezuma"};
    return names[stage];
}
static menu_stage_t next_stage(menu_stage_t stage) {
    return stage+1<STAGE_COUNT ? stage+1 : stage;
}
const char *frontend_bonus_directory(menu_stage_t stage) {
    static const char *const bonus[]={"bonus1","bonus2","bonus3","bonus4","bonus5","bonus6","bonus7","bonus9","bonus8"};
    return bonus[stage];
}
bool frontend_bonus_available(const frontend_t *m) {
    return m->screen==MENU_STAGE_MAP && (m->bonus_access & (1u<<m->selected));
}
void frontend_bonus_result(frontend_t *m,int treasure,int total) {
    if (!m->in_bonus || !(m->bonus_access&(1u<<m->stage)) || total<=0 || treasure<0 || treasure>total) return;
    const unsigned percent=(unsigned)((int64_t)treasure*100/total);
    if (m->best_bonus_percent[m->stage]<percent) m->best_bonus_percent[m->stage]=(uint8_t)percent;
    if (treasure==total) m->perfect_bonuses|=(uint16_t)(1u<<m->stage);
}
void frontend_earned_exit(frontend_t *m,int score,int treasure,int total) {
    if (m->stage==STAGE_HALLS) m->halls_cleared=true;
    m->perfect_stage=treasure==total && total>0;
    if (m->perfect_stage) {
        const uint16_t bit=(uint16_t)(1u<<m->stage);
        m->bonus_access|=bit;
        // Perfect regular-stage collection sets the retail access state to 1.
        m->perfect_bonuses&=(uint16_t)~bit;
    }
    m->map_score=score+m->health_points+m->hat_points;
    const menu_stage_t next=next_stage(m->stage);
    if (m->unlocked<next) m->unlocked=next;
    m->earned_map=true;
}
#endif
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
        case MENU_STAGE_MAP:return m->unlocked+1;
        case MENU_STAGE_SAVES:return STAGE_COUNT;
        case MENU_PLAYERS:return m->players.count+1+(m->players.count<PLAYER_NAME_COUNT);
        case MENU_PLAYER_NAME:return 36;
        case MENU_TITLE:return 4;
#else
        case MENU_TITLE:return 3;
#endif
        case MENU_PAUSE:return 6;
        case MENU_RESTART:case MENU_LEAVE:case MENU_LOAD:case MENU_COMPLETE:case MENU_GAME_OVER:return 2;
        default:return 0;
    }
}
const char *frontend_item(const frontend_t *m,unsigned item) {
    static const char *title[]={"Play Temple","Load Game","Controls"};
    static const char *pause[]={"Resume","Save Game","Load Game","Controls","Restart Temple","Title Screen"};
    static const char *finished[]={"Play Again","Title Screen"};
    static const char *restart[]={"Go Back","Restart Temple"};
    static const char *leave[]={"Go Back","Return to Title"};
    static const char *load[]={"Go Back","Load Saved Game"};
    if(item>=frontend_count(m))return "";
#ifdef MR64_ASSEMBLED
    if (m->screen==MENU_STAGE_SAVES) return frontend_stage_name(item);
    if (m->in_boss && ((m->screen==MENU_PAUSE && item==4) || (m->screen==MENU_RESTART && item==1)))
        return "Restart boss";
    if (m->in_boss && m->screen==MENU_GAME_OVER) return item ? "Restart boss" : "Stage Map";
    if (frontend_leave_to_map(m)) {
        if (m->screen==MENU_PAUSE && item==5) return "Stage Map";
        if (m->screen==MENU_LEAVE && item==1) return "Return to map";
    }
    if (m->in_bonus) {
        if (m->screen==MENU_COMPLETE || m->screen==MENU_GAME_OVER)
            return item ? "Yes, restart" : "No, stage map";
        if (m->screen==MENU_PAUSE && item==4) return "Restart bonus round";

        if (m->screen==MENU_RESTART && item==1) return "Restart bonus round";
    }
    if (m->screen==MENU_GAME_OVER && item && has_boss_start(m,m->stage)) return "Stage Map";
    if (m->screen==MENU_COMPLETE && m->earned_map && m->perfect_stage) return item ? "Stage Map" : "Bonus Round";
    if (m->screen==MENU_COMPLETE && m->earned_map && item==0) return "Stage Map";
    if (m->screen==MENU_TITLE && item==3) return "Players";
    if (m->screen==MENU_PLAYERS) {
        if (!item) return "Original saves";
        return item<=m->players.count ? m->players.names[item-1] : "New player";
    }
    static const char *const start[STAGE_COUNT]={
        "Start Campaign","Start Cat Caves","Start Lair","Start Dragonfly","Start Monkey Madness","Start Aztec Circus","Start Spikes","Start Rat Race","Start Halls"
    };
    static const char *const again[STAGE_COUNT]={
        "Restart Temple","Restart Cat Caves","Restart Lair","Restart Dragonfly","Restart Monkey Madness","Restart Aztec Circus","Restart Spikes","Restart Rat Race","Restart Halls"
    };
    if (m->screen==MENU_TITLE && item==0) return start[m->stage];
    if ((m->screen==MENU_PAUSE && item==4) || (m->screen==MENU_RESTART && item==1)) return again[m->stage];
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

#ifdef MR64_ASSEMBLED
const char frontend_letters[]="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
const char *frontend_player_choice(const frontend_t *m) {
    if (m->screen==MENU_PLAYER_NAME) return m->editing_name;
    return m->selected ? m->players.names[m->selected-1] : "";
}
void frontend_player_changed(frontend_t *m) {
    const player_names_t players=m->players;
    const bool boss_layouts=m->boss_layouts;
    frontend_init(m);
    m->players=players;m->boss_layouts=boss_layouts;
    if (players.selected) strcpy(m->active_name,players.names[players.selected-1]);
    enter(m,MENU_TITLE);
}
#endif
menu_action_t frontend_step(frontend_t *m,unsigned pressed,int vertical) {
    if(m->screen==MENU_PLAY){if(pressed&MENU_START)enter(m,MENU_PAUSE);return MENU_NONE;}
    if(m->screen==MENU_ATTRACT){if(pressed&(MENU_A|MENU_START))enter(m,MENU_TITLE);return MENU_NONE;}
#ifdef MR64_ASSEMBLED
    if (m->screen==MENU_PLAYER_NAME) {
        if (pressed&MENU_B) {enter(m,MENU_PLAYERS);m->selected=m->players.count+1;return MENU_NONE;}
        size_t length=strlen(m->editing_name);
        if (pressed&MENU_L) {if (length) m->editing_name[length-1]=0;return MENU_NONE;}
        if (pressed&MENU_START) {
            if (length) return MENU_SWITCH_PLAYER;
            m->notice="Enter a name first";return MENU_NONE;
        }
        if (pressed&MENU_A) {
            if (length<PLAYER_NAME_LENGTH) {
                m->editing_name[length]=frontend_letters[m->selected];m->editing_name[length+1]=0;m->notice=NULL;
            } else m->notice="Eight characters maximum";
            return MENU_NONE;
        }
        const unsigned col=m->selected%6;
        if (pressed&MENU_LEFT) m->selected=m->selected-col+(col+5)%6;
        if (pressed&MENU_RIGHT) m->selected=m->selected-col+(col+1)%6;
    }
#endif
    if(m->screen==MENU_CONTROLS){
        if(pressed&(MENU_L|MENU_R))m->controls_page^=1;
        if(pressed&(MENU_B|MENU_START))back_to_parent(m);
        return MENU_NONE;
    }
    if(pressed&MENU_B){
        if(m->screen==MENU_PAUSE)enter(m,MENU_PLAY);
        else if(m->screen==MENU_TITLE)enter(m,MENU_ATTRACT);
#ifdef MR64_ASSEMBLED
        else if(m->screen==MENU_STAGE_SAVES || m->screen==MENU_PLAYERS)back_to_parent(m);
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
            unsigned stride=1;
#ifdef MR64_ASSEMBLED
            if (m->screen==MENU_PLAYER_NAME) stride=6;
#endif
            if(count)m->selected=(m->selected+count+(vertical>0 ? stride : count-stride))%count;
            m->notice=NULL;
        }
    }
#ifdef MR64_ASSEMBLED
    if (m->screen==MENU_STAGE_SAVES && m->boss_layouts && (pressed&MENU_L)) return MENU_LOAD_BOSS;
    if ((pressed&MENU_L) && frontend_boss_available(m)) return MENU_ENTER_BOSS;
    if ((pressed&MENU_R) && frontend_bonus_available(m)) return MENU_ENTER_BONUS;
#endif
    if(!(pressed&(MENU_A|MENU_START)))return MENU_NONE;
    switch(m->screen){
#ifdef MR64_ASSEMBLED
        case MENU_PLAYERS:
            if (m->selected<=m->players.count) return MENU_SWITCH_PLAYER;
            memset(m->editing_name,0,sizeof m->editing_name);
            enter(m,MENU_PLAYER_NAME);return MENU_NONE;
#endif
        case MENU_TITLE:
#ifdef MR64_ASSEMBLED
            if (m->selected==3) {open_submenu(m,MENU_PLAYERS);return MENU_READ_PLAYERS;}
#endif
            if(m->selected==0){enter(m,MENU_PLAY);return MENU_NEW_GAME;}
            if(m->selected==1){
#ifdef MR64_ASSEMBLED
                open_submenu(m,MENU_STAGE_SAVES);m->selected=m->stage;return MENU_NONE;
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
#ifdef MR64_ASSEMBLED
            if(frontend_leave_to_map(m) && m->selected)return MENU_RETURN_MAP;
#endif
            if(m->selected)enter(m,MENU_ATTRACT);else back_to_parent(m);break;
        case MENU_LOAD:
            if(m->selected){m->notice=NULL;return MENU_LOAD_GAME;}
            back_to_parent(m);break;
#ifdef MR64_ASSEMBLED
        case MENU_STAGE_SAVES:
            m->notice=NULL;
            return m->selected==(unsigned)m->stage && !m->in_boss ? MENU_LOAD_GAME : MENU_LOAD_OTHER_STAGE;
        case MENU_STAGE_MAP:
            if (m->selected!=m->stage || m->in_boss) return MENU_ENTER_STAGE;
            enter(m,MENU_PLAY);return MENU_NEW_GAME;
#endif
        case MENU_COMPLETE:case MENU_GAME_OVER:
#ifdef MR64_ASSEMBLED
            if (m->in_bonus || (m->in_boss && m->screen==MENU_GAME_OVER)) {
                if (!m->selected) return MENU_RETURN_MAP;
                enter(m,MENU_PLAY);return MENU_NEW_GAME;
            }
            if (m->screen==MENU_GAME_OVER && m->selected && has_boss_start(m,m->stage)) return MENU_RETURN_MAP;
            if (m->screen==MENU_COMPLETE && m->earned_map && m->perfect_stage && !m->selected) {
                m->selected=m->stage;
                return MENU_ENTER_BONUS;
            }
            if (m->screen==MENU_COMPLETE && m->earned_map && (!m->selected || m->perfect_stage)) {
                enter(m,MENU_STAGE_MAP);m->selected=next_stage(m->stage);return MENU_NONE;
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
        m->stage=(menu_stage_t)m->selected;
        if (m->stage>m->unlocked) m->unlocked=m->stage;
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
