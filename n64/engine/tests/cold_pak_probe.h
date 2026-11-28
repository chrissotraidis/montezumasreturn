// This counter spans stage teardown, including a failed load's return to Temple.
static unsigned cold_tick;
static bool cold_recovered;

static joypad_inputs_t cold_pad(void) {
    joypad_inputs_t pad={0};
    ++cold_tick;
    if(cold_tick==5) pad.btn.start=1;
    if(cold_tick==10 || cold_tick==20) pad.btn.d_down=1;
    if(cold_tick==15 || cold_tick==25) pad.btn.a=1;
    if(cold_recovered){
        if(cold_tick==32) pad.btn.b=1;
        if(cold_tick==38 || cold_tick==44) pad.btn.a=1;
    } else if(cold_tick==32 || cold_tick==44) pad.btn.start=1;
    return pad;
}

static void cold_require(bool condition,const char *message) {
    if(!condition) harness_done(message);
}

static bool cold_check(const level_t *level,const player_t *player,const campaign_t *campaign) {
    const bool cat=!strcmp(stage_rom_root(),"rom:/rec/");
    const char *room=level->world.rooms[player->room].name;
    const char *label=NULL;
    switch(cold_tick){
    case 22:
        cold_require(frontend.screen==MENU_STAGE_SAVES && frontend.selected==1 &&
                     !frontend.notice,"fail title Cat selection");
        label="selector";break;
    case 26:
        if(cat){
            cold_require(frontend.stage==STAGE_CAT && frontend.screen==MENU_PLAY &&
                         !strncmp(room,"DWAYZ",8),"fail cold Cat room");
            label="cat-play";
        } else {
            cold_require(frontend.stage==STAGE_TEMPLE && frontend.screen==MENU_STAGE_SAVES &&
                         frontend.selected==1 && frontend.notice &&
                         !strcmp(frontend.notice,"Incompatible or damaged save"),
                         "fail cold Cat rollback or notice");
            cold_recovered=true;
            label="damaged";
        }
        break;
    case 34:
        if(cold_recovered){
            cold_require(frontend.screen==MENU_TITLE && frontend.selected==1,"fail Back to Load Game");
            label="back";
        } else {
            cold_require(frontend.screen==MENU_PAUSE && cat,"fail restored Cat pause");
            label="cat-pause";
        }
        break;
    case 40:
        if(cold_recovered){
            cold_require(frontend.screen==MENU_STAGE_SAVES && frontend.selected==0 &&
                         !frontend.notice,"fail return to Temple selection");
            label="temple-select";
        }
        break;
    case 46:
        cold_require(frontend.screen==MENU_PLAY && cat!=cold_recovered,"fail restored stage");
        cold_require(!strncmp(room,cat ? "DWAYZ" : "CANNY",8),"fail restored playable room");
        label=cat ? "cat-resume" : "temple-play";
        break;
    case 50:
        harness_done(cold_recovered ? "ok damaged Cat rollback and Temple title restore" :
                                      "ok cold Cat title restore and resume");
    }
    if(!label)return false;
    debugf("MR64 cold-pak %s frame=%lu room=%.8s seconds=%.6f\n",label,
           (unsigned long)harness_frame_number(),room,campaign->seconds);
    harness_dump_at(harness_frame_number());
    return true;
}
