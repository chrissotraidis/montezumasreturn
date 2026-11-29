// After one uninterrupted New Game and the ending, open each checkpoint on the
// earned map. The host checker independently verifies its score, time and count.
static bool tour_started;
static int tour_stage=STAGE_HALLS;
static unsigned tour_play_ticks,tour_menu_ticks,tour_opened;

static joypad_inputs_t tour_pad(const frontend_t *m) {
    joypad_inputs_t pad={0};
    if (m->in_boss) {
        ++tour_play_ticks;
        pad.stick_y=tour_play_ticks>=3 && tour_play_ticks<12 ? 50 : 0;
        pad.btn.start=tour_play_ticks==14;
        pad.btn.d_up=tour_play_ticks==17;
        pad.btn.a=tour_play_ticks==20 || tour_play_ticks==26;
        pad.btn.d_down=tour_play_ticks==23;
        if (tour_play_ticks>32) harness_done("fail Boss Start return to earned map");
        return pad;
    }
    if (m->screen!=MENU_STAGE_MAP || m->unlocked!=STAGE_HALLS) harness_done("fail Boss Start tour map");
    if (!tour_started) {
        if (m->selected!=STAGE_HALLS) harness_done("fail Halls ending map focus");
        tour_started=true;music_report();effects_report();
    }
    if (tour_play_ticks) {--tour_stage;tour_menu_ticks=0;tour_play_ticks=0;}
    if (tour_stage<0) {
        if (tour_opened!=(1u<<STAGE_COUNT)-1) harness_done("fail missing earned campaign checkpoints");
        harness_done("ok live full campaign ending chain and nine earned Boss Starts");
    }
    ++tour_menu_ticks;
    if (tour_menu_ticks==3 && m->selected!=(unsigned)tour_stage) pad.btn.d_up=1;
    if (tour_menu_ticks==7) {
        if (m->selected!=(unsigned)tour_stage || !frontend_boss_available(m)) harness_done("fail unavailable earned checkpoint");
        pad.btn.l=1;
    }
    if (tour_menu_ticks>12) harness_done("fail earned map did not enter alternate");
    return pad;
}

static bool tour_check(const frontend_t *m,const char *room,const events_t *e,const actors_t *a,const campaign_t *c) {
    if (tour_play_ticks!=1) return false;
    const boss_checkpoint_t *saved=&m->boss[m->stage];
    if ((int)m->stage!=tour_stage || (tour_opened&(1u<<m->stage)) || e->points!=saved->score ||
        a->treasure!=saved->treasure || a->treasure_total!=saved->total || c->lives!=1 ||
        c->seconds<(float)saved->seconds || c->seconds>(float)saved->seconds+.05f) harness_done("fail earned checkpoint entry");
    tour_opened|=1u<<m->stage;
    debugf("MR64 tour stage=%d root=%s room=%.8s score=%d treasure=%d/%d seconds=%lu hats=%d frame=%u\n",
           m->stage,stage_rom_root(),room,e->points,a->treasure,a->treasure_total,(unsigned long)saved->seconds,
           c->lives,(unsigned)harness_frame_number());
    harness_dump_at(harness_frame_number());
    return true;
}
