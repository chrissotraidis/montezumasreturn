// Synthetic model-frame collision reuse and invalidation, no retail geometry.
#include "bodies.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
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
static void driven_pose(void *ctx,int instance,xform_t *pose) {
    (void)instance;pose->t[0]=*(const float *)ctx;
}
static bool settled_frames(void) {
    object_instance_t instance={.room=0,.scale={1,1,1},.path_count=1,
        .path={{.kind=PATH_LINEAR,.flags=PATH_ON,.axis={1,0,0},.velocity=4}}};
    body_t body={.inst=&instance,.path_moving=true,.moving=true,
        .place={{1,0,0,0,1,0,0,0,1},{0,0,0}},.on={true},.dir={1}};
    body.now=body.before=body.place;
    int index=0;const int active=0,inactive=1;
    bodies_t bodies={.list=&body,.count=1,.moving=&index,.moving_count=1};
    bodies_step(&bodies,.25f,&active,1);
    bool good=body.now.t[0]==1 && body.before.t[0]==0;
    bodies_step(&bodies,.25f,&inactive,1);
    good&=body.now.t[0]==1 && body.before.t[0]==1;
    bodies_step(&bodies,.25f,&inactive,1);
    good&=body.now.t[0]==1 && body.before.t[0]==1;
    bodies_step(&bodies,.25f,&active,1);
    good&=body.now.t[0]==2 && body.before.t[0]==1;
    // Animation-only poses change after physics; the following physics tick
    // must consume the completed pose even when path clocks are inactive.
    body.path_moving=false;body.driven=body.pose_active=true;
    bodies_step(&bodies,.25f,&inactive,1);
    float target=4;bodies.root_pose=driven_pose;bodies.pose_ctx=&target;
    bodies_sync(&bodies);
    good&=body.now.t[0]==4 && body.before.t[0]==2;
    bodies_step(&bodies,.25f,&inactive,1);
    good&=body.now.t[0]==4 && body.before.t[0]==4;
    bodies_step(&bodies,.25f,&inactive,1);
    good&=body.now.t[0]==4 && body.before.t[0]==4;
    target=5;bodies_refresh(&bodies);
    good&=body.now.t[0]==5 && body.before.t[0]==5;
    bodies_reset(&bodies);
    good&=body.now.t[0]==5 && body.before.t[0]==5;
    return good;
}
static bool inactive_descendants(void) {
    object_instance_t instances[3]={
        {.room=0,.scale={1,1,1},.path_count=1,.path={{.kind=PATH_LINEAR,.axis={1,0,0},.velocity=4}}},
        {.room=0,.scale={1,1,1},.path_count=1,.path={{.kind=PATH_LINEAR,.axis={0,1,0},.velocity=7}}},
        {.room=0,.position={0,0,3},.scale={1,1,1}}
    };
    body_t bodies[3]={0};int moving[3]={0,1,2};
    bodies_t scene={.list=bodies,.count=3,.moving=moving,.moving_count=3};
    for (int i=0;i<3;++i) {
        instances[i].body_basis[0]=instances[i].body_basis[4]=instances[i].body_basis[8]=1;
        bodies[i].inst=&instances[i];bodies[i].path_moving=true;bodies[i].scale=1;
        bodies[i].place=(xform_t){{1,0,0,0,1,0,0,0,1},{0,0,0}};
        if (i) bodies[i].parent=&bodies[i-1];
    }
    bodies[0].awake=true;bodies[0].on[0]=true;bodies[0].dir[0]=1;
    bodies[1].on[0]=true;bodies[1].dir[0]=1;bodies[2].place.t[2]=3;
    bodies_refresh(&scene);
    const int inactive=1;bodies_step(&scene,.25f,&inactive,1);
    bool good=bodies[0].now.t[0]==1 && bodies[1].now.t[0]==1 && bodies[2].now.t[0]==1 &&
              bodies[2].now.t[2]==3 && bodies[1].linear[0]==0 && bodies[1].before.t[0]==0;
    xform_t saved[3];for (int i=0;i<3;++i) saved[i]=bodies[i].now;
    bodies_refresh(&scene);
    for (int i=0;i<3;++i) good&=!memcmp(&saved[i],&bodies[i].now,sizeof(xform_t));
    return good;
}
static bool wrapping_paths(void) {
    object_instance_t instances[3]={
        {.room=0,.scale={1,1,1},.path_count=1,.path={{.kind=PATH_LINEAR,.flags=PATH_ON,
          .axis={1,0,0},.range_low=-2,.range_high=2,.velocity=4}}},
        {.room=0,.scale={1,1,1},.path_count=1,.path={{.kind=PATH_LINEAR,.flags=PATH_ON,
          .axis={0,1,0},.velocity=2}}},
        {.room=0,.scale={1,1,1},.position={0,0,3}}
    };
    body_t list[3]={0};int moving[3]={0,1,2},room=0;
    bodies_t scene={.list=list,.count=3,.moving=moving,.moving_count=3};
    for (int i=0;i<3;++i) {
        instances[i].body_basis[0]=instances[i].body_basis[4]=instances[i].body_basis[8]=1;
        body_t *b=&list[i];b->inst=&instances[i];b->path_moving=b->moving=true;b->scale=1;
        b->place=(xform_t){{1,0,0,0,1,0,0,0,1},{0,0,0}};
        if (i) b->parent=&list[i-1];
        b->on[0]=true;b->dir[0]=1;
    }
    list[2].place.t[2]=3;
    const float starts[]={1.75f,-1.75f,2,-2,1.75f,-1.75f};
    const float steps[]={.25f,.25f,0,0,3.25f,3.25f};
    const float expected[]={-1.25f,1.25f,2,-2,-1.25f,1.25f};
    bool good=true;
    for (int i=0;i<6;++i) {
        list[0].linear[0]=starts[i];list[0].dir[0]=i%2 ? -1 : 1;
        list[1].linear[0]=0;bodies_refresh(&scene);
        bodies_step(&scene,steps[i],&room,1);
        good&=list[0].linear[0]==expected[i];
        good&=list[0].now.t[0]==expected[i] && list[0].before.t[0]==expected[i];
        // A child keeps its own continuous motion across its parent's reset.
        good&=list[1].before.t[0]==expected[i] && list[1].now.t[0]==expected[i] &&
              list[1].before.t[1]==0 && list[1].now.t[1]==2*steps[i];
        good&=list[2].before.t[0]==expected[i] && list[2].before.t[1]==0 &&
              list[2].now.t[1]==2*steps[i] && list[2].now.t[2]==3;
    }
    instances[0].path[0].flags|=PATH_END_STOP;
    list[0].linear[0]=1.75f;list[0].dir[0]=1;bodies_refresh(&scene);
    bodies_step(&scene,.25f,&room,1);
    good&=list[0].linear[0]==2 && list[0].before.t[0]==1.75f;
    bodies_step(&scene,.25f,&room,1);
    good&=list[0].linear[0]==2 && list[0].before.t[0]==2;
    return good;
}

int main(void) {
    if (!wrapping_paths()) { puts("FAIL wrapping paths");return 1; }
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
    good&=settled_frames() && inactive_descendants();
    puts(good ? "ok collision model frames" : "FAIL collision model frames");return good ? 0 : 1;
}
