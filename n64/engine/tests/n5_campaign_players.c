// Run first on an empty disposable Pak, then cold-boot with a copy of it.
#include <libdragon.h>
#include <string.h>
#include "../frontend.h"
#include "../actors.h"
#include "../harness.h"

enum { UP=1, DOWN, LEFT, RIGHT, A, B, L, START, CHECK_MAX, CHECK_B, CHECK_EMPTY, CHECK_SAVE,
       CHECK_NEW, CHECK_COLD, MOVE, FINISHED, CHECK_GUEST };
static const unsigned create_names[]={
    START,UP,A,DOWN,A,                       // Players, New player
    DOWN,DOWN,A,UP,UP,A,DOWN,DOWN,DOWN,LEFT,A,L,A,START,CHECK_MAX,
    A,MOVE,MOVE,MOVE,START,L,CHECK_SAVE,     // MAX's first note
    UP,A,DOWN,A,START,UP,A,DOWN,A,           // leave, Players, New player
    RIGHT,A,START,CHECK_B,
    DOWN,A,A,CHECK_EMPTY,B,UP,A,             // B has no Temple save
    START,L,CHECK_SAVE,UP,A,DOWN,A,          // B's own new note, leave
    START,UP,A,UP,A,CHECK_MAX,               // switch back to MAX
    DOWN,A,A,CHECK_NEW,FINISHED
};
static const unsigned cold_names[]={
    START,CHECK_MAX,DOWN,A,A,CHECK_COLD,START,UP,A,DOWN,A,
    START,UP,A,UP,A,CHECK_GUEST,DOWN,A,A,CHECK_EMPTY,FINISHED
};
static bool cold;
static unsigned ticks,command_index;
static float max_seconds;

static joypad_inputs_t players_pad(const frontend_t *m,const campaign_t *c) {
    joypad_inputs_t pad={0};
    if (++ticks%6) return pad;
    if (command_index==1) cold=m->active_name[0]!=0;
    const unsigned command=cold ? cold_names[command_index++] : create_names[command_index++];
    switch (command) {
    case UP:pad.btn.d_up=1;break;
    case DOWN:pad.btn.d_down=1;break;
    case LEFT:pad.btn.d_left=1;break;
    case RIGHT:pad.btn.d_right=1;break;
    case MOVE:pad.stick_y=75;break;
    case A:pad.btn.a=1;break;
    case B:pad.btn.b=1;break;
    case L:pad.btn.l=1;break;
    case START:pad.btn.start=1;break;
    case CHECK_MAX:case CHECK_B:case CHECK_GUEST:{
        const char *expected=command==CHECK_MAX ? "MAX" : command==CHECK_B ? "B" : "";
        if (m->screen!=MENU_TITLE || strcmp(m->active_name,expected) || m->stage || m->unlocked)
            harness_done("fail selected campaign identity");
        debugf("MR64 selected player %s profiles=%u\n",m->active_name,m->players.count);
        break;
    }
    case CHECK_EMPTY:
        if (m->screen!=MENU_STAGE_SAVES || !m->notice || strcmp(m->notice,"No Temple save on this Pak"))
            harness_done("fail other player shared the Temple note");
        break;
    case CHECK_SAVE:
        if (m->screen!=MENU_PAUSE || !m->notice || strcmp(m->notice,"Saved to Controller Pak"))
            harness_done("fail named campaign save");
        if (!strcmp(m->active_name,"MAX")) {
            max_seconds=c->seconds;
        } else if (c->seconds==max_seconds) harness_done("fail distinct named snapshots");
        debugf("MR64 player %s saved at %.6f\n",m->active_name,c->seconds);
        break;
    case CHECK_COLD:case CHECK_NEW:
        if (m->screen!=MENU_PLAY || strcmp(m->active_name,"MAX") || m->players.count!=2 ||
            c->seconds<.35f || (command==CHECK_NEW && c->seconds<=max_seconds))
            harness_done("fail restored named snapshot");
        debugf("MR64 player MAX restored at %.6f previous=%.6f\n",c->seconds,max_seconds);
        break;
    case FINISHED:
        harness_done(cold ? "ok cold player selection and original save isolation" :
                            "ok named campaign creation two saves and selection");
        break;
    }
    return pad;
}
#define MR64_PLAYERS_PROBE 1
#define MR64_LIVE 1
#define MR64_FRONTEND 1
#include "n4_temple.c"
