// Synthetic provider checks every cached callback field and bounded lifecycle.
#define bodies_query private_fixture_query
#include "../engine/player.c"
#undef bodies_query
#include <stdio.h>
static int fixture_contacts=3,provider_calls;
static float fixture_step=.125f;
void private_fixture_query(const bodies_t *bs,const int *rooms,int room_count,const float p[3],float reach,body_touch_fn touch,void *ctx){
    (void)bs;(void)rooms;(void)room_count;++provider_calls;
    for(int i=0;i<fixture_contacts;++i){
        const float normal[3]={0,1,0},step[3]={fixture_step,(float)i*.01f,-.125f};
        touch_flags=(uint16_t)(i%2);world_contact_texture=(uint16_t)(17+i);world_contact_damage=(float)i*.25f;
        touch(ctx,normal,.1f+p[0]*.001f+reach*.01f,step);
        touch_flags=0;world_contact_texture=LEVEL_NO_TEXTURE;world_contact_damage=0;
    }
}
typedef struct {float n[3],distance,step[3],damage;uint16_t flags,texture;} row_t;
typedef struct {row_t rows[128];int count;} result_t;
static void touch(void *ctx,const float n[3],float distance){
    result_t *out=ctx;row_t *r=&out->rows[out->count++];
    memcpy(r->n,n,sizeof r->n);r->distance=distance;memcpy(r->step,surface_step,sizeof r->step);
    r->damage=world_contact_damage;r->flags=touch_flags;r->texture=world_contact_texture;
}
static bool compare_query(const world_t *world,float x,float reach){
    const float p[3]={x,.2f,.3f};result_t expected={0},actual={0};
    const int before=provider_calls;body_adapter_t adapter={touch,&expected};
    private_fixture_query(NULL,NULL,0,p,reach,body_touch,&adapter);provider_calls=before;
    tick_bodies_query(world,p,reach,touch,&actual);
    const float zero[3]={0};
    return expected.count==actual.count && !memcmp(expected.rows,actual.rows,(size_t)expected.count*sizeof(row_t)) &&
           !memcmp(surface_step,zero,sizeof zero) && !touch_flags && !world_contact_damage && world_contact_texture==LEVEL_NO_TEXTURE;
}
int main(void){
    world_t world={0};bool good=true;tick_room_count=1;tick_rooms[0]=0;
    tick_query_clear();good&=compare_query(&world,0,.4f)&&compare_query(&world,0,.4f)&&provider_calls==1;
    good&=compare_query(&world,0,nextafterf(.4f,INFINITY))&&provider_calls==2;
    tick_query_clear();provider_calls=0;
    for(int i=0;i<8;++i)good&=compare_query(&world,(float)i,.4f);
    good&=provider_calls==8 && compare_query(&world,0,.4f) && provider_calls==8;
    good&=compare_query(&world,8,.4f)&&compare_query(&world,0,.4f)&&provider_calls==10;
    fixture_step=-.5f;tick_query_clear();good&=compare_query(&world,0,.4f)&&provider_calls==11;
    fixture_contacts=64;tick_query_clear();provider_calls=0;
    good&=compare_query(&world,0,.4f)&&compare_query(&world,0,.4f)&&provider_calls==1;
    fixture_contacts=65;tick_query_clear();provider_calls=0;
    good&=compare_query(&world,0,.4f)&&compare_query(&world,0,.4f)&&provider_calls==2;
    fixture_contacts=0;tick_query_clear();provider_calls=0;
    good&=compare_query(&world,0,.4f)&&compare_query(&world,0,.4f)&&provider_calls==1;
    printf("%s ordered body-query cache lifecycle\n",good?"ok":"FAIL");return good?0:1;
}
