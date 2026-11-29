// Cat's earned map selected UN before this recording opens.
static FILE *lair_recording;
static uint32_t lair_count,lair_used;
static unsigned lair_results_ticks,lair_map_ticks;
static bool lair_cleared;

static joypad_inputs_t full_lair_pad(const frontend_t *m,unsigned tick) {
    joypad_inputs_t pad={0};
    if (m->stage==STAGE_DRAGONFLY) {
        pad.stick_y=tick>=5 && tick<20 ? 60 : 0;
        return pad;
    }
    if (m->screen==MENU_COMPLETE) { pad.btn.a=++lair_results_ticks==6;return pad; }
    if (m->screen==MENU_STAGE_MAP) { pad.btn.start=++lair_map_ticks==8;return pad; }
    if (!lair_recording) {
        uint8_t magic[8];
        lair_recording=fopen(STAGE_ROM("lair.bin"),"rb");
        if (!lair_recording || fread(magic,1,8,lair_recording)!=8 || memcmp(magic,"MR64RP01",8) ||
            fread(&lair_count,4,1,lair_recording)!=1 || !lair_count) harness_done("fail full Lair recording");
    }
    float dt;
    uint16_t keys;
    if (lair_used>=lair_count || fread(&dt,4,1,lair_recording)!=1 || dt!=.016f ||
        fread(&keys,2,1,lair_recording)!=1 || (keys&~0x7ffu)) harness_done("fail full Lair inputs");
    ++lair_used;
    return input_replay_pad(keys);
}

static bool full_lair_check(const frontend_t *m,unsigned tick,const level_t *level,const char *room,const player_t *p,
                            const events_t *e,const actors_t *a,const campaign_t *c) {
    if (m->stage==STAGE_DRAGONFLY) {
        if (!lair_cleared || !lair_map_ticks) harness_done("fail unearned Dragonfly");
        if (!tick) {
            if (strcmp(room,"WENTER") || c->lives!=3 || e->points) harness_done("fail Dragonfly entry");
            return capture("Dragonfly-entry");
        }
        if (tick==30) {
            music_report();effects_report();
            harness_done(m->screen==MENU_PLAY && c->seconds>.45f ?
                         "ok full live Lair and earned Dragonfly" : "fail Dragonfly controls");
        }
        return false;
    }
    if (!entered_map) harness_done("fail unearned Lair");
    if (!lair_cleared) {
        debugf("MR64 live Lair %lu %.8s %.6f %.6f %.6f %.6f %.6f %.4f %d %d %d\n",
               (unsigned long)lair_used,room,p->p[0],p->p[1],p->p[2],p->yaw,c->seconds,p->health,
               e->points,c->lives,a->treasure);
        if (!tick) {
            if (strcmp(room,"ASTARTT") || c->lives!=3 || e->points) harness_done("fail Lair entrance");
            return capture("Lair-entry");
        }
        if (m->screen==MENU_COMPLETE) {
            int expected_points=level->world.landing_impacts ? 21700 : 20700;
            int expected_treasure=level->world.landing_impacts ? 18 : 20;
            if (lair_used!=lair_count || !e->complete || strcmp(room,"UNDONE") || e->points!=expected_points ||
                c->lives!=3 || a->treasure!=expected_treasure) harness_done("fail full Lair outcome");
            fclose(lair_recording);lair_cleared=true;
            return capture("Lair-results");
        }
        if (lair_used==12000 || lair_used==30000 || lair_used==45000) return capture("Lair-gameplay");
    }
    if (m->screen==MENU_STAGE_MAP && !lair_map_ticks) {
        if (m->selected!=STAGE_DRAGONFLY || frontend_count(m)!=4) harness_done("fail Dragonfly unlock");
        return capture("Dragonfly-map");
    }
    return false;
}
