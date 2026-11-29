#include "../engine/frontend.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static menu_action_t key(frontend_t *m,unsigned button){return frontend_step(m,button,0);}
static void down(frontend_t *m){frontend_step(m,0,0);frontend_step(m,0,1);}
#ifdef MR64_ASSEMBLED
static void player_editor(void) {
    frontend_t m;frontend_init(&m);
    key(&m,MENU_START);for (int i=0;i<3;++i) down(&m);
    assert(!strcmp(frontend_item(&m,3),"Players") && key(&m,MENU_A)==MENU_READ_PLAYERS);
    down(&m);key(&m,MENU_A);
    assert(m.screen==MENU_PLAYER_NAME && key(&m,MENU_START)==MENU_NONE);
    down(&m);down(&m);key(&m,MENU_A);
    frontend_step(&m,0,-1);key(&m,0);frontend_step(&m,0,-1);key(&m,MENU_A);
    down(&m);down(&m);down(&m);key(&m,MENU_LEFT);key(&m,MENU_A);
    assert(!strcmp(frontend_player_choice(&m),"MAX"));
    key(&m,MENU_L);key(&m,MENU_A);
    assert(key(&m,MENU_START)==MENU_SWITCH_PLAYER && !strcmp(frontend_player_choice(&m),"MAX"));
    for (int i=0;i<10;++i) key(&m,MENU_A);
    assert(strlen(m.editing_name)==8);
    key(&m,MENU_B);assert(m.screen==MENU_PLAYERS && m.selected==1 && !m.players.count);
    key(&m,MENU_B);assert(m.screen==MENU_TITLE && m.selected==3);
    m.players=(player_names_t){.count=1,.selected=1,.names={"MAX"}};
    m.unlocked=STAGE_HALLS;m.boss_layouts=true;
    frontend_player_changed(&m);
    assert(m.screen==MENU_TITLE && m.stage==STAGE_TEMPLE && m.boss_layouts && !m.unlocked);
    assert(!strcmp(m.active_name,"MAX"));
}
#endif
int main(void){
#ifdef MR64_ASSEMBLED
    player_editor();
#endif
    frontend_t m;frontend_init(&m);
    assert(frontend_blocked(&m));
    assert(key(&m,MENU_START)==MENU_NONE && m.screen==MENU_TITLE);
    assert(key(&m,MENU_A)==MENU_NEW_GAME && !frontend_blocked(&m));
    key(&m,MENU_START);assert(m.screen==MENU_PAUSE);
    // Returning from a screen while the stick is held must not select a
    // destructive option. Each confirmation starts on Go Back.
    frontend_step(&m,0,1);assert(m.selected==0);
    for(int i=0;i<4;++i)down(&m);
    assert(!strcmp(frontend_item(&m,m.selected),"Restart Temple"));
    assert(key(&m,MENU_A)==MENU_NONE && m.screen==MENU_RESTART && m.selected==0);
    assert(key(&m,MENU_A)==MENU_NONE && m.screen==MENU_PAUSE && m.selected==4);
    key(&m,MENU_A);down(&m);
    assert(key(&m,MENU_A)==MENU_NEW_GAME && m.screen==MENU_PLAY);
    key(&m,MENU_START);down(&m);
    assert(key(&m,MENU_A)==MENU_SAVE_GAME && m.screen==MENU_PAUSE);
    frontend_result(&m,false,true,"Game saved");assert(m.notice);
    down(&m);key(&m,MENU_A);assert(m.screen==MENU_LOAD);
    down(&m);assert(key(&m,MENU_A)==MENU_LOAD_GAME);
    frontend_result(&m,true,false,"No saved game");assert(m.screen==MENU_PAUSE && m.selected==2 && m.notice);
    key(&m,MENU_R);down(&m);assert(key(&m,MENU_A)==MENU_LOAD_GAME);
    frontend_result(&m,true,true,"Loaded");assert(m.screen==MENU_PLAY);
    key(&m,MENU_START);for(int i=0;i<3;++i)down(&m);key(&m,MENU_A);
    assert(m.screen==MENU_CONTROLS);key(&m,MENU_R);assert(m.controls_page==1);
    key(&m,MENU_B);assert(m.screen==MENU_PAUSE && m.selected==3);
    down(&m);down(&m);key(&m,MENU_A);assert(m.screen==MENU_LEAVE);
    key(&m,MENU_B);assert(m.screen==MENU_PAUSE && m.selected==5);
    key(&m,MENU_A);down(&m);key(&m,MENU_A);
    assert(m.screen==MENU_ATTRACT);key(&m,MENU_START);down(&m);
#ifdef MR64_ASSEMBLED
    assert(key(&m,MENU_A)==MENU_NONE && m.screen==MENU_STAGE_SAVES);
    assert(key(&m,MENU_A)==MENU_LOAD_GAME);
    frontend_result(&m,true,false,"No Temple save");assert(m.screen==MENU_STAGE_SAVES && m.notice);
    down(&m);assert(key(&m,MENU_A)==MENU_LOAD_OTHER_STAGE);
    frontend_stage_load_result(&m,false,"No Cat Caves save");
    assert(!m.stage && m.screen==MENU_STAGE_SAVES && m.selected==1 && m.notice);
    key(&m,MENU_B);assert(m.screen==MENU_TITLE && m.selected==1);
    key(&m,MENU_A);down(&m);assert(key(&m,MENU_START)==MENU_LOAD_OTHER_STAGE);
    frontend_stage_load_result(&m,true,"Loaded");
    assert(m.stage && !m.earned_map && m.screen==MENU_PLAY);
    key(&m,MENU_START);for(int i=0;i<5;++i)down(&m);key(&m,MENU_A);
    down(&m);key(&m,MENU_A);assert(m.screen==MENU_ATTRACT);
    key(&m,MENU_START);down(&m);key(&m,MENU_A);
    assert(m.screen==MENU_STAGE_SAVES && m.selected==1);
    frontend_step(&m,0,0);frontend_step(&m,0,-1);
    assert(key(&m,MENU_A)==MENU_LOAD_OTHER_STAGE);
    frontend_stage_load_result(&m,true,"Loaded");
    assert(!m.stage && m.screen==MENU_PLAY);
#else
    assert(key(&m,MENU_A)==MENU_LOAD_GAME);
    frontend_result(&m,true,false,"No Pak");assert(m.screen==MENU_TITLE && m.notice);
#endif
    frontend_result(&m,true,true,"Loaded");assert(m.screen==MENU_PLAY);
    frontend_finish(&m,true,false,.499999911f,2);assert(m.screen==MENU_COMPLETE);
    assert(m.stage_bonus && m.health_points==3000 && m.hat_points==5000);
    // The native Temple exit and saved result are 12,700 and 20,700.
    assert(12700+m.health_points+m.hat_points==20700);
    frontend_finish(&m,true,false,1,3);assert(m.health_points==3000 && m.hat_points==5000);
    assert(key(&m,MENU_A)==MENU_NEW_GAME);
    frontend_finish(&m,true,false,.3999999f,2);
    assert(m.health_points==2500 && m.hat_points==5000);
    assert(key(&m,MENU_A)==MENU_NEW_GAME);
    frontend_finish(&m,true,false,0,1);assert(!m.health_points && !m.hat_points);
    assert(key(&m,MENU_A)==MENU_NEW_GAME);
    frontend_finish(&m,true,false,1,3);assert(m.health_points==5500 && m.hat_points==10000);
    assert(key(&m,MENU_A)==MENU_NEW_GAME);
    frontend_finish(&m,true,true,1,3);assert(!m.stage_bonus && !m.health_points && !m.hat_points);
    assert(key(&m,MENU_A)==MENU_NEW_GAME);
    frontend_finish(&m,false,false,.9f,3);assert(m.screen==MENU_GAME_OVER && !m.stage_bonus);
    down(&m);key(&m,MENU_A);assert(m.screen==MENU_ATTRACT);
    // Both directions have distinct engage and release thresholds.
    for(int sign=-1;sign<=1;sign+=2){
        assert(frontend_vertical(&m,35*sign,false,false)==0);
        assert(frontend_vertical(&m,36*sign,false,false)==-sign);
        assert(frontend_vertical(&m,25*sign,false,false)==-sign);
        assert(frontend_vertical(&m,24*sign,false,false)==0);
    }
    assert(frontend_vertical(&m,60,false,true)==1);
    assert(frontend_vertical(&m,60,true,true)==0);
    key(&m,MENU_START);down(&m);down(&m);key(&m,MENU_A);
    assert(m.screen==MENU_CONTROLS);
    key(&m,MENU_B);assert(m.screen==MENU_TITLE && m.selected==2);
    key(&m,MENU_B);
    // Navigation repeats after a delay and always stays in range.
    key(&m,MENU_START);frontend_step(&m,0,0);
    for(int i=0;i<1000;++i){frontend_step(&m,0,1);assert(m.selected<frontend_count(&m));}
#ifdef MR64_ASSEMBLED
    frontend_init(&m);key(&m,MENU_START);key(&m,MENU_A);
    frontend_finish(&m,true,false,.4f,2);frontend_earned_exit(&m,12700,8,84);
    assert(!strcmp(frontend_item(&m,0),"Stage Map"));
    assert(key(&m,MENU_A)==MENU_NONE && m.screen==MENU_STAGE_MAP && m.selected==1);
    assert(key(&m,MENU_START)==MENU_ENTER_STAGE);
    down(&m);assert(m.selected==0);
    assert(key(&m,MENU_A)==MENU_NEW_GAME && m.screen==MENU_PLAY);
    m.stage=STAGE_CAT;key(&m,MENU_START);
    assert(!strcmp(frontend_item(&m,4),"Restart Cat Caves"));
    key(&m,MENU_START);frontend_finish(&m,true,false,.8f,3);
    frontend_earned_exit(&m,12700,8,84);
    key(&m,MENU_A);
    assert(frontend_count(&m)==3 && m.selected==STAGE_LAIR);
    assert(!strcmp(frontend_stage_name(m.selected),"Lair of the Lavalord"));
    assert(!strcmp(frontend_stage_directory(m.selected),"un"));
    assert(key(&m,MENU_A)==MENU_ENTER_STAGE);
    down(&m);assert(m.selected==STAGE_TEMPLE && key(&m,MENU_START)==MENU_ENTER_STAGE);
    down(&m);assert(m.selected==STAGE_CAT && key(&m,MENU_A)==MENU_NEW_GAME);
    m.stage=STAGE_LAIR;key(&m,MENU_START);
    assert(!strcmp(frontend_item(&m,4),"Restart Lair"));
    key(&m,MENU_START);frontend_finish(&m,true,false,.8f,3);frontend_earned_exit(&m,12700,8,84);
    key(&m,MENU_A);
    assert(frontend_count(&m)==4 && m.selected==STAGE_DRAGONFLY);
    assert(!strcmp(frontend_stage_directory(m.selected),"water"));
    assert(key(&m,MENU_START)==MENU_ENTER_STAGE);
    down(&m);assert(m.selected==STAGE_TEMPLE);
    m.stage=STAGE_DRAGONFLY;m.screen=MENU_PLAY;
    frontend_finish(&m,true,false,.6f,1);frontend_earned_exit(&m,12700,8,84);key(&m,MENU_A);
    assert(frontend_count(&m)==5 && m.selected==STAGE_MONKEY);
    assert(!strcmp(frontend_stage_name(m.selected),"Monkey Madness"));
    assert(!strcmp(frontend_stage_directory(m.selected),"platter"));
    assert(key(&m,MENU_A)==MENU_ENTER_STAGE);
    m.stage=STAGE_MONKEY;m.screen=MENU_PLAY;
    frontend_finish(&m,true,false,.4f,1);frontend_earned_exit(&m,18600,19,113);key(&m,MENU_A);
    assert(frontend_count(&m)==6 && m.selected==STAGE_CIRCUS);
    assert(!strcmp(frontend_stage_name(m.selected),"Aztec Circus"));
    assert(!strcmp(frontend_stage_directory(m.selected),"flingy"));
    assert(key(&m,MENU_START)==MENU_ENTER_STAGE);
    frontend_init(&m);m.stage=STAGE_TEMPLE;m.screen=MENU_PLAY;
    frontend_finish(&m,true,false,1,3);
    frontend_earned_exit(&m,1000,0,0);key(&m,MENU_A);
    assert(!frontend_bonus_available(&m) && key(&m,MENU_R)==MENU_NONE);
    m.selected=STAGE_TEMPLE;frontend_earned_exit(&m,1000,83,84);
    assert(!frontend_bonus_available(&m));
    frontend_earned_exit(&m,1000,84,84);
    assert(frontend_bonus_available(&m) && key(&m,MENU_R)==MENU_ENTER_BONUS);
    m.selected=STAGE_CAT;
    assert(!frontend_bonus_available(&m) && !strcmp(frontend_bonus_directory(m.selected),"bonus2"));
    m.in_bonus=true;m.screen=MENU_PLAY;
    frontend_finish(&m,false,true,1,1);
    frontend_bonus_result(&m,11,58);
    assert(!m.perfect_bonuses && m.best_bonus_percent[0]==18);
    assert(key(&m,MENU_A)==MENU_RETURN_MAP);
    down(&m);assert(key(&m,MENU_A)==MENU_NEW_GAME);
    frontend_finish(&m,true,true,1,1);
    frontend_bonus_result(&m,58,58);
    frontend_bonus_result(&m,11,58);
    assert(m.best_bonus_percent[0]==100 && m.perfect_bonuses==1 && key(&m,MENU_A)==MENU_RETURN_MAP);
    frontend_earned_exit(&m,1500,83,84);
    assert(m.perfect_bonuses==1);
    frontend_earned_exit(&m,1500,84,84);
    assert(!m.perfect_bonuses && (m.bonus_access&1) && m.best_bonus_percent[0]==100);
    frontend_init(&m);m.stage=STAGE_CAT;m.screen=MENU_PLAY;
    frontend_finish(&m,true,false,1,2);frontend_earned_exit(&m,1000,10,10);
    assert(!strcmp(frontend_item(&m,0),"Bonus Round"));
    assert(key(&m,MENU_A)==MENU_ENTER_BONUS && m.selected==STAGE_CAT);
    frontend_init(&m);
    m.screen=MENU_STAGE_MAP;m.boss[0]=(boss_checkpoint_t){6700,391,7,84,{0}};
    assert(key(&m,MENU_L)==MENU_NONE);
    m.boss_layouts=true;
    assert(key(&m,MENU_L)==MENU_ENTER_BOSS && !strcmp(frontend_boss_directory(m.stage),"t1x"));
    m.selected=STAGE_CAT;
    assert(key(&m,MENU_L)==MENU_NONE);
    m.screen=MENU_GAME_OVER;m.selected=1;
    assert(!strcmp(frontend_item(&m,1),"Stage Map") && key(&m,MENU_A)==MENU_RETURN_MAP);
    m.screen=MENU_PAUSE;m.selected=5;
    assert(!strcmp(frontend_item(&m,5),"Stage Map") && key(&m,MENU_A)==MENU_NONE && m.screen==MENU_LEAVE);
    down(&m);assert(key(&m,MENU_A)==MENU_RETURN_MAP);
    m.screen=MENU_STAGE_MAP;m.unlocked=STAGE_LAIR;m.selected=STAGE_CAT;
    assert(frontend_boss_available(&m) && key(&m,MENU_L)==MENU_ENTER_BOSS);
    m.selected=STAGE_LAIR;assert(!frontend_boss_available(&m));
    m.selected=STAGE_HALLS;m.unlocked=STAGE_HALLS;assert(!frontend_boss_available(&m));
    m.stage=STAGE_HALLS;frontend_earned_exit(&m,32000,18,69);
    assert(frontend_boss_available(&m));
    m.screen=MENU_STAGE_SAVES;m.selected=STAGE_TEMPLE;
    assert(key(&m,MENU_L)==MENU_LOAD_BOSS);
#endif
    puts("ok frontend title, safe confirmations, controls, repeat and Pak results");
}
