// Synthetic differential coverage of the player's private per-tick room cache.
// Include the implementation to exercise its actual gather/cache boundaries.
#include "../engine/player.c"
#include <stdio.h>

typedef struct { tick_contact_t hits[TICK_TRIS];int count; } results_t;
static void collect(void *ctx,const float n[3],float distance) {
    results_t *out=ctx;
    if (out->count>=TICK_TRIS) abort();
    tick_contact_t *h=&out->hits[out->count++];
    memcpy(h->normal,n,sizeof h->normal);h->distance=distance;
    h->flags=touch_flags;h->texture=world_contact_texture;
}
static bool compare(const float point[3],float reach) {
    results_t expected={0},actual={0};
    world_tri_query(tick_tris,(uint32_t)tick_count,point,reach,collect,&expected);
    tick_tri_query(point,reach,collect,&actual);
    return expected.count==actual.count &&
        !memcmp(expected.hits,actual.hits,(size_t)expected.count*sizeof(tick_contact_t)) &&
        touch_flags==0 && world_contact_texture==LEVEL_NO_TEXTURE;
}
int main(void) {
    const float points[][3]={{0,.3f,0},{0,.31f,0},{1,.3f,0},{-1,.3f,0},
        {0,.3f,1},{0,.3f,-1},{100,.3f,0},{0,1,0}};
    unsigned cases=0;
    for (int size=0;size<4;++size) {
        tick_count=size==0 ? 0 : size==1 ? 2 : size==2 ? 64 : 65;
        for (int i=0;i<tick_count;++i) {
            tick_tris[i]=(level_tri_t){.v={{-10,0,-10},{10,0,-10},{0,0,10}},
                .n={0,1,0},.d=0,.flags=(uint16_t)(i&1),.texture=(uint16_t)i};
        }
        tick_query_clear();
        // Repeated two-point solver pattern, then replacement pressure,
        // changing radii, exact sphere boundaries and empty intersections.
        for (int pass=0;pass<64;++pass) {
            tick_query_clear();
            for (int p=0;p<8;++p) {
                const int point=pass<32 ? p%2 : p;
                const float reach=pass<16 ? .5f : pass<32 ? .6f :
                    pass<48 ? 1.f : nextafterf(1.f,INFINITY);
                if (!compare(points[point],reach)) return 1;
                ++cases;
            }
        }
        // Keep the point fixed across the exact radius boundary, then prime
        // an entry that must become stale at the following gather boundary.
        tick_query_clear();
        if (!compare(points[7],1.f) || !compare(points[7],nextafterf(1.f,INFINITY)) ||
            !compare(points[0],.5f)) return 1;
        cases+=3;
        // The next gather invalidates results before room geometry changes.
        tick_query_clear();
        for (int i=0;i<tick_count;++i) tick_tris[i].texture+=100;
        if (!compare(points[0],.5f)) return 1;
        ++cases;
    }
    printf("ok exact tick room contacts cases=%u overflow=65 capacity=64\n",cases);
    return 0;
}
