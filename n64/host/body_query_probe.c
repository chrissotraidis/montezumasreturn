// Synthetic model-frame collision reuse and invalidation, no retail geometry.
#include "bodies.h"
#include <math.h>
#include <stdio.h>
static int count;static float normal[3],distance,velocity[3];
static void touch(void *ctx,const float n[3],float d,const float v[3]) {
    (void)ctx;++count;distance=d;
    for (int k=0;k<3;++k) { normal[k]=n[k];velocity[k]=v[k]; }
}
static bool query(bodies_t *b,const float p[3],float speed) {
    const int room=0;count=0;bodies_query(b,&room,1,p,.4f,touch,NULL);
    return count==1 && fabsf(distance-.2f)<1e-5f && fabsf(normal[0]+1)<1e-5f &&
           fabsf(normal[1])+fabsf(normal[2])<1e-5f && fabsf(velocity[0]-speed)<1e-5f &&
           fabsf(velocity[1])+fabsf(velocity[2])<1e-5f;
}
int main(void) {
    const object_instance_t instance={.body_basis={0,0,1,0,1,0,-1,0,0},.body_offset={.5f,0,.25f}};
    const level_tri_t triangle={.v={{-2,0,-2},{2,0,-2},{0,0,2}},.n={0,1,0}};
    body_t body={.inst=&instance,.enabled=true,.tris=&triangle,.tri_count=1,.scale=1,.radius=100,
                 .now={{0,-1,0,1,0,0,0,0,1},{10,3,-4}},
                 .before={{0,-1,0,1,0,0,0,0,1},{9,3,-4}}};
    int first[2]={0,1},index=0;
    bodies_t b={.list=&body,.count=1,.room_first=first,.by_room=&index};
    float p[3]={9.8f,3.5f,-3.75f};
    bool good=query(&b,p,1) && query(&b,p,1) && body.query_requests==2 && body.query_builds==1;
    body.before=body.now;body.now.t[0]+=2;p[0]+=2;++b.pose_epoch;
    good&=query(&b,p,2) && query(&b,p,2) && body.query_requests==4 && body.query_builds==2;
    // Checkpoint refresh resets the previous surface frame as well.
    body.before=body.now;++b.pose_epoch;
    good&=query(&b,p,0) && body.query_builds==3;
    body.enabled=false;count=0;const int room=0;bodies_query(&b,&room,1,p,.4f,touch,NULL);good&=!count;
    puts(good ? "ok collision model frames" : "FAIL collision model frames");return good ? 0 : 1;
}
