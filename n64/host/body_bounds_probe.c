// Synthetic conservative bounds versus the original ordered triangle query.
#include "bodies.h"
#include <stdio.h>
#include <string.h>
typedef struct { float n[3],distance,v[3];uint16_t texture; } record_t;
typedef struct { record_t rows[32];int count; } records_t;
static void touch(void *ctx,const float n[3],float d,const float v[3]) {
    records_t *out=ctx;record_t *r=&out->rows[out->count++];
    memcpy(r->n,n,sizeof r->n);memcpy(r->v,v,sizeof r->v);r->distance=d;r->texture=world_contact_texture;
}
static bool compare(bodies_t *b,const float p[3]) {
    records_t original={0},bounded={0};const int room=0;
    float **boxes=b->model_boxes;b->model_boxes=NULL;
    bodies_query(b,&room,1,p,.4f,touch,&original);b->model_boxes=boxes;
    bodies_query(b,&room,1,p,.4f,touch,&bounded);
    return original.count==bounded.count && !memcmp(original.rows,bounded.rows,(size_t)original.count*sizeof(record_t));
}
int main(void) {
    enum { COUNT=32,TRIS=392 };
    _Alignas(8) uint8_t data[TRIS+COUNT*sizeof(level_tri_t)]={0};
    memcpy(data,"MR64OB06",8);data[9]=data[11]=1;
    object_model_t *model=(object_model_t *)(data+16);
    *model=(object_model_t){.node_count=1,.nodes=328,.tris=TRIS,.tri_count=COUNT};
    object_instance_t *instance=(object_instance_t *)(data+40);
    *instance=(object_instance_t){.flags=OBJECT_COLLIDE,.scale={1,1,1},.body_basis={1,0,0,0,1,0,0,0,1}};
    level_tri_t *tris=(level_tri_t *)(data+TRIS);
    for (int t=0;t<COUNT;++t) {
        const bool near=t==1 || t==7 || t==20 || t==30;
        const float x=near ? 0 : 10+(float)(t%4),z=near ? 0 : 10+(float)(t/4);
        tris[t]=(level_tri_t){.v={{x-2,0,z-2},{x+2,0,z-2},{x,0,z+2}},.n={0,1,0},.texture=(uint16_t)t};
    }
    bodies_t b={0};if (!bodies_init(&b,data,sizeof data,1)) return 1;
    const float points[][3]={{0,.2f,0},{10.2f,.2f,10.1f},{1.99f,.39f,1.99f},
                             {0,.401f,0},{2.0001f,0,-2},{2.3999999f,0,-2},{2.400001f,0,-2}};
    bool good=true;
    for (unsigned i=0;i<sizeof points/sizeof *points;++i) good&=compare(&b,points[i]);
    good&=compare(&b,points[0]);
    uint32_t builds=b.list[0].query_rebuilds;
    good&=compare(&b,(float[3]){.1f,.2f,.1f}) && b.list[0].query_rebuilds==builds;
    good&=compare(&b,(float[3]){.4f,.2f,.1f}) && b.list[0].query_rebuilds>builds;
    good&=b.model_boxes[0]!=NULL && b.list[0].query_candidates<b.list[0].query_requests*COUNT;
    bodies_drop_model_boxes(&b,0);good&=!b.model_boxes[0] && !b.list[0].query_indices && !b.list[0].query_list_valid;
    good&=compare(&b,points[0]) && b.model_boxes[0];
    puts(good ? "ok ordered conservative model bounds" : "FAIL ordered model bounds");return good ? 0 : 1;
}
