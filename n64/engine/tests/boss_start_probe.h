// Controller input and assertions shared by the earned and cold Boss Start cartridges.
static bool boss_probe_pad(const frontend_t *m,unsigned tick,joypad_inputs_t *pad) {
    (void)tick;
#ifdef MR64_COLD_BOSS_START
    if (!m->in_boss) {
        pad->btn.start=tick==8;
        pad->btn.d_down=tick==16;
        pad->btn.a=tick==24;
        pad->btn.l=tick==32;
        if (tick>40) harness_done("fail cold Boss Start selector");
        return true;
    }
#endif
#ifdef MR64_BOSS_PAUSE_EXIT
    static unsigned recovery;
    if (!m->in_boss && m->screen!=MENU_STAGE_MAP && m->boss[STAGE_TEMPLE].treasure) {
        ++recovery;
        if (recovery==1) {
            if (used!=24452 || !recording) harness_done("fail unearned pause checkpoint");
            fclose(recording);recording=NULL;
            pad->btn.start=1;
        }
        pad->btn.l=recovery==4;
        if (recovery==7 && (!m->notice || strcmp(m->notice,"Saved to Controller Pak")))
            harness_done("fail normal checkpoint Pak save");
        pad->btn.d_up=recovery==8;
        pad->btn.a=recovery==11 || recovery==17;
        pad->btn.d_down=recovery==14;
        if (recovery>20) harness_done("fail checkpoint pause map");
        return true;
    }
#endif
    if (m->screen==MENU_STAGE_MAP) {
        ++map_ticks;
#ifdef MR64_BOSS_PAUSE_EXIT
        if (m->unlocked!=STAGE_TEMPLE || m->selected!=STAGE_TEMPLE)
            harness_done("fail pause map granted a stage clear");
#else
        if (map_ticks==2 && (m->selected!=STAGE_CAT || frontend_boss_available(m)))
            harness_done("fail wrong unlocked Boss Start");
        pad->btn.d_up=map_ticks==4;
#endif
        if (map_ticks==7 && !frontend_boss_available(m)) harness_done("fail missing earned Temple Boss Start");
        pad->btn.l=map_ticks==8;
        if (map_ticks>15) harness_done("fail Boss Start map selection");
        return true;
    }
    if (m->in_boss) {
        ++entry_ticks;
#ifdef MR64_COLD_BOSS_START
        if (entry_ticks>2) pad->stick_y=60;
#else
        pad->stick_y=entry_ticks>2 && entry_ticks<=24 ? 60 : 0;
        pad->btn.start=entry_ticks==25;
        pad->btn.l=entry_ticks==28;
        if (entry_ticks==32) {
            if (m->screen!=MENU_PAUSE || !m->notice || strcmp(m->notice,"Saved to Controller Pak"))
                harness_done("fail earned Boss Start pause save");
            harness_done("ok earned Temple map Boss Start and saved alternate");
        }
#endif
        return true;
    }
    return false;
}

static bool boss_probe_check(const frontend_t *m,const char *room,const player_t *p,const events_t *e,
                             const actors_t *a,const campaign_t *c) {
    (void)p;
#ifdef MR64_COLD_BOSS_START
    if (entry_ticks==1) {
        debugf("MR64 boss enemies known=%u killed=%lu total=%lu\n",a->enemies.known,(unsigned long)a->enemies.killed,(unsigned long)a->enemies.total);
        debugf("MR64 cold Boss Start room=%.8s score=%d treasure=%d/%d hats=%d stage=%.6f pos=%.6f,%.6f,%.6f\n",
               room,e->points,a->treasure,a->treasure_total,c->lives,c->seconds,p->p[0],p->p[1],p->p[2]);
        if (m->stage!=STAGE_TEMPLE || strncmp(room,"PLACEX",8) || e->points!=6700 || a->treasure!=7 ||
            a->treasure_total!=84 || c->lives!=1 || c->seconds<391.35f || c->seconds>391.45f)
            harness_done("fail cold Boss Start restore");
    }
    if (entry_ticks==24) harness_done("ok cold Temple Boss Start and ordinary controls");
#else
    if (entry_ticks==24) {
        const boss_checkpoint_t saved=m->boss[STAGE_TEMPLE];
        debugf("MR64 boss enemies known=%u killed=%lu total=%lu\n",a->enemies.known,(unsigned long)a->enemies.killed,(unsigned long)a->enemies.total);
        debugf("MR64 earned Boss Start room=%.8s score=%d treasure=%d/%d hats=%d checkpoint=%lu stage=%.6f\n",
               room,e->points,a->treasure,a->treasure_total,c->lives,(unsigned long)saved.seconds,c->seconds);
        if (strcmp(stage_rom_root(),"rom:/t1x/") || strncmp(room,"PLACEX",8) || e->points!=6700 ||
            a->treasure!=7 || a->treasure_total!=84 || c->lives!=1 || saved.seconds!=391 ||
            c->seconds<=391.3f || c->seconds>=391.5f) harness_done("fail earned Temple Boss Start restoration");
        return true;
    }
#endif
    return false;
}
