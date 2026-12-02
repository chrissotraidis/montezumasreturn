#include "world.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    level_room_t rooms[3]={0};
    for (int i=0;i<3;++i) {
        for (int k=0;k<6;++k) rooms[i].links[k]=-1;
        rooms[i].min[0]=rooms[i].min[1]=-2;
        rooms[i].max[0]=rooms[i].max[1]=2;
        rooms[i].min[2]=-4*i;rooms[i].max[2]=4-4*i;
        if (i) rooms[i].links[1]=i-1;
        if (i<2) rooms[i].links[0]=i+1;
    }
    world_t w={.rooms=rooms,.room_count=3};int logical[3],render[3];
    world_vis_depth=1;world_vis_near=.05f;
    const float close_eye[3]={0,0,.025f};
    assert(world_visible_rooms(&w,0,close_eye,0,0,logical,3)==1);
    assert(world_render_rooms(&w,0,close_eye,0,0,0,render,3)==3);
    assert(render[0]==0 && render[1]==1 && render[2]==2);
    assert(world_vis_depth==1 && world_vis_near==.05f);
    assert(world_visible_rooms(&w,0,close_eye,0,0,logical,3)==1);
    const float distant_eye[3]={0,0,1};
    assert(world_visible_rooms(&w,0,distant_eye,0,0,logical,3)==2);
    assert(world_render_rooms(&w,0,distant_eye,0,0,0,render,3)==3);
    const float original_far = world_vis_far;
    world_vis_far = 0.5f;
    assert(world_render_rooms(&w,0,distant_eye,0,0,0,render,3)==1);
    world_vis_far = 2;
    assert(world_render_rooms(&w,0,distant_eye,0,0,0,render,3)==2);
    world_vis_far = original_far;
    assert(world_render_rooms(&w,0,distant_eye,3.1415927f,0,0,render,3)==1);
    assert(world_render_rooms(&w,0,distant_eye,0,0,0,render,2)==2);
    assert(world_render_rooms(&w,-1,distant_eye,0,0,0,render,3)==0);
    assert(world_render_rooms(&w,3,distant_eye,0,0,0,render,3)==0);
    // A backdrop can be linked without either a POR quad or shared bounds.
    // That supplied no-window link is visible for drawing, not activation.
    uint32_t portals[(12+3*6*52)/4]={0};
    uint8_t *data=(uint8_t *)portals;
    memcpy(data,"MR64PO01",8);data[9]=3;
    rooms[0].links[2]=2;
    assert(world_set_portals(&w,data,sizeof portals) && w.unwindowed_rooms==1);
    assert(world_render_rooms(&w,0,distant_eye,3.1415927f,0,0,render,3)==2);
    assert(render[0]==0 && render[1]==2);
    assert(world_visible_rooms(&w,0,distant_eye,3.1415927f,0,logical,3)==1);
    rooms[2].links[2]=0;   // An unwindowed cycle must terminate and deduplicate.
    assert(world_set_portals(&w,data,sizeof portals) && w.unwindowed_rooms==5);
    assert(world_render_rooms(&w,0,distant_eye,3.1415927f,0,0,render,3)==2);
    assert(world_render_rooms(&w,0,distant_eye,3.1415927f,0,0,render,1)==1);
    assert(render[0]==0);
    rooms[0].links[2]=rooms[2].links[2]=-1;
    assert(world_set_portals(&w,data,sizeof portals) && !w.unwindowed_rooms);
    assert(world_render_rooms(&w,0,distant_eye,3.1415927f,0,0,render,3)==1);
    // This portal lies just above the top-right edge of the level horizon.
    // Rolling towards it brings the opening into the rectangular viewport.
    w.room_count=2; data[9]=2;
    rooms[0].links[2]=-1; rooms[1].links[0]=-1;
    portals[3]=1;
    const float corners[4][3]={{.55f,.79f,0},{.60f,.79f,0},{.60f,.80f,0},{.55f,.80f,0}};
    memcpy(portals+4,corners,sizeof corners);
    assert(world_set_portals(&w,data,sizeof portals));
    assert(world_render_rooms(&w,0,distant_eye,0,0,0,render,3)==1);
    assert(world_render_rooms(&w,0,distant_eye,0,0,.18f,render,3)==2);
    assert(world_render_rooms(&w,0,distant_eye,0,0,-.18f,render,3)==1);
    assert(world_visible_rooms(&w,0,distant_eye,0,0,logical,3)==1);
    w.room_count=WORLD_MAX_RENDER_ROOMS+1;
    assert(world_render_rooms(&w,0,distant_eye,0,0,0,render,3)==-1);
    puts("ok render portals near-eye two-hop activation-preserved capacity");
    return 0;
}
