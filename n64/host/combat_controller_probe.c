// Synthetic phase protocol. These positions are fixtures, not native gameplay.
#include "actors.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
static int failures;
#define CHECK(x) do { if (!(x)) { fprintf(stderr,"FAIL %d: %s\n",__LINE__,#x);++failures; } } while (0)
static bool complete(void *ctx,int actor,float dt) { (void)actor;(void)dt;return *(bool *)ctx; }
static void contact(actor_t *a) { a->p[0]=0;a->p[1]=0;a->p[2]=-1;memset(a->v,0,sizeof a->v); }
int main(void) {
    level_room_t room={0};for (int k=0;k<3;++k) { room.min[k]=-100;room.max[k]=100; }
    world_t world={.rooms=&room,.room_count=1};
    actor_def_t def={.kind=ACTOR_WALKER,.health=10,.mass=100,.radius=.5f,.pos={0,0,-1},.attack_dist=20};
    actor_t actor={.def=&def};combat_def_t recipe={.flags=COMBAT_HURT_BY_MONTE|COMBAT_RECOVERY,.side=.25f,.back=.8f,.mode1_frame=-1};
    bool ready=false;actors_t actors={.list=&actor,.count=1,.combat=&recipe,.hit_ctx=&ready,.hit_complete=complete};
    actors_reset(&actors,&world);
    player_t player={.health=1,.seen={0},.seen_count=1,.attack_phase=1,.attack_serial=1};
    actors_tick(&actors,&world,&player,NULL,.016f);
    const float first=actor.health;CHECK(first<10 && actor.hit_active && actor.hit_pulse==1);
    contact(&actor);player.attack_serial=2;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.health==first && actor.hit_active && actor.hit_pulse==1);
    ready=true;player.attack_phase=0;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.health==first && !actor.hit_active);
    ready=false;contact(&actor);player.attack_phase=1;player.attack_serial=3;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.health<first && actor.hit_pulse==2);
    recipe.flags=0;actors_reset(&actors,&world);contact(&actor);player.attack_serial=4;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.health==10 && !actor.hit_active && actor.v[2]<0);
    // A nearby punching walker can lose health without entering HIT. The
    // authored override requests recovery instead; lurk is not a punch.
    recipe.flags=COMBAT_HURT_BY_MONTE|COMBAT_RECOVERY;def.reach=1.5f;
    actors_reset(&actors,&world);contact(&actor);actor.cooldown=.4f;player.attack_serial=5;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.health<10 && !actor.hit_active && actor.hit_pulse==1);
    recipe.flags|=COMBAT_STUN_WHILE_PUNCHING;
    actors_reset(&actors,&world);contact(&actor);actor.cooldown=.9f;player.attack_serial=6;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.health<10 && actor.hit_active);
    recipe.flags&=~COMBAT_STUN_WHILE_PUNCHING;
    actors_reset(&actors,&world);contact(&actor);actor.cooldown=2;actor.stun=2;player.attack_serial=7;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.health<10 && actor.hit_active);
    def.reach=0;recipe.flags=COMBAT_HURT_BY_MONTE|COMBAT_DELAYED;recipe.mode1_frame=10;def.kind=ACTOR_FLYER;
    actors_reset(&actors,&world);contact(&actor);player.attack_serial=5;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.health==10 && actor.hit_active && actor.pending_damage>0);
    const float pending=actor.pending_damage;
    player.attack_phase=0;actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(actor.health==10 && actor.pending_damage==pending);
    contact(&actor);actor.p[0]=.4f;player.attack_phase=1;player.attack_serial=6;
    actors_tick(&actors,&world,&player,NULL,.016f);
    const float latest=actor.pending_damage;
    CHECK(actor.health==10 && actor.hit_pulse==2 && fabsf(latest-pending)>.0001f);
    ready=true;player.attack_phase=0;
    actors_tick(&actors,&world,&player,NULL,.016f);
    CHECK(fabsf(actor.health-(10-latest))<.00001f && !actor.hit_active && actor.pending_damage==0);
    puts(failures ? "FAIL synthetic combat phases" : "ok synthetic combat phases");
    return failures ? 1 : 0;
}
