// Differential sphere/triangle query checks, including float-boundary cases.
#include "../engine/player.h"
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#ifdef MR64_TRI_QUERY_ROM
#include "../engine/harness.h"
#endif

void world_tri_query_indexed(const level_tri_t *,const uint32_t *,uint32_t,const float *,float,
                             void (*)(void *,const float *,float),void *);

typedef struct { float n[3],distance;uint16_t texture; } hit_t;
typedef struct { hit_t hits[2];int count; } result_t;
static float dot(const float a[3],const float b[3]) {
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
}
static void hit(void *ctx,const float n[3],float d) {
    result_t *r=ctx;
    if (r->count>=2) { r->count=3;return; }
    memcpy(r->hits[r->count].n,n,12);r->hits[r->count].distance=d;
    r->hits[r->count++].texture=world_contact_texture;
}
static void reference(const level_tri_t *tris,const uint32_t *order,const float p[3],float reach,result_t *out) {
    // The pre-optimization query always takes sqrt after finding the closest
    // point. Keep that independent path as the contact-result oracle.
    for (int i=0;i<2;++i) {
        const level_tri_t *t=&tris[order[i]];
        const float plane=dot(t->n,p)-t->d;
        if (plane>reach || plane< -reach) continue;
        float q[3],delta[3],n[3];world_closest_on_tri(p,t->v[0],t->v[1],t->v[2],q);
        for (int k=0;k<3;++k) delta[k]=p[k]-q[k];
        const float distance=sqrtf(dot(delta,delta));
        if (distance>=reach) continue;
        if (distance>1e-6f) for (int k=0;k<3;++k) n[k]=delta[k]/distance;
        else for (int k=0;k<3;++k) n[k]=plane>=0 ? t->n[k] : -t->n[k];
        world_contact_texture=t->texture;hit(out,n,distance);
        world_contact_texture=LEVEL_NO_TEXTURE;
    }
}
// The authored plane sits above the plane through the rounded corners.
// Check face, edge and vertex contacts from both sides of that plane.
static unsigned authored_plane_failures(void) {
    level_tri_t tri={.v={{0,0,0},{4,0,0},{0,0,4}},.n={0,1,0},.d=.25f,
                     .flags=TRI_AUTHORED_PLANE};
    const float centers[][3]={{1,.75f,1},{1,-.25f,1},{-.375f,.75f,1},{-.375f,.75f,0}};
    const float distances[]={.5f,.5f,.625f,.625f};
    const float normals[][3]={{0,1,0},{0,-1,0},{-.6f,.8f,0},{-.6f,.8f,0}};
    unsigned failures=0;
    for (unsigned i=0;i<4;++i) {
        result_t result={0};
        world_tri_query_indexed(&tri,NULL,1,centers[i],1,hit,&result);
        if (result.count!=1 || result.hits[0].distance!=distances[i] ||
            memcmp(result.hits[0].n,normals[i],sizeof normals[i])) ++failures;
    }
    // The stage allocator can reuse the address with a different plane or face.
    result_t shifted={0}, shrunk={0};
    tri.d=.375f;
    world_tri_query_indexed(&tri,NULL,1,centers[0],1,hit,&shifted);
    if (shifted.count!=1 || shifted.hits[0].distance!=.375f) ++failures;
    tri.v[1][0]=.25f;
    tri.v[2][2]=.25f;
    world_tri_query_indexed(&tri,NULL,1,centers[0],1,hit,&shrunk);
    if (shrunk.count) ++failures;
    return failures;
}
static uint32_t random_state=0x64981375;
static float random_unit(void) {
    random_state=random_state*1664525u+1013904223u;
    return (float)(random_state>>8)/16777216.f;
}
int main(void) {
#ifdef MR64_TRI_QUERY_ROM
    harness_init("sphere query differential");
#endif
    unsigned failures=authored_plane_failures(),contacts=0;
    const unsigned cases=262144;
    for (unsigned i=0;i<cases;++i) {
        const unsigned axis=i%3,u=(axis+1)%3,v=(axis+2)%3;
        level_tri_t tri[2]={0};float p[3]={0};
        const float reach=.00001f+random_unit()*16;
        const float width=32+random_unit()*128;
        tri[0].v[1][u]=width;tri[0].v[2][v]=width;tri[0].n[axis]=(i&1) ? 1 : -1;
        tri[0].texture=17;tri[1]=tri[0];tri[1].texture=23;
        if (i%4==0) {
            // Same plane, but outside the triangle: exercise far rejection.
            p[u]=-random_unit()*width;p[v]=random_unit()*width;p[axis]=reach*.2f;
        } else if (i%4==1) {
            p[u]=random_unit()*width*.3f;p[v]=random_unit()*width*.3f;
            p[axis]=(random_unit()*4-2)*reach;
        } else {
            // Probe both sides of sqrt's rounded boundary, including vertices.
            p[u]=i&8 ? width*.25f : 0;p[v]=i&16 ? width*.25f : 0;
            float height=reach;
            for (unsigned k=0;k<(i>>3)%5;++k) height=nextafterf(height,i&4 ? INFINITY : 0);
            p[axis]=i&32 ? -height : height;
        }
        const uint32_t order[2]={i&1,1-(i&1)};
        result_t expected={0},actual={0};
        reference(tri,order,p,reach,&expected);
        world_tri_query_indexed(tri,order,2,p,reach,hit,&actual);
        contacts+=(unsigned)actual.count;
        bool different=expected.count!=actual.count;
        for (int k=0;k<expected.count && k<2;++k)
            different|=memcmp(expected.hits[k].n,actual.hits[k].n,sizeof expected.hits[k].n)!=0 ||
                       memcmp(&expected.hits[k].distance,&actual.hits[k].distance,sizeof(float))!=0 ||
                       expected.hits[k].texture!=actual.hits[k].texture;
        if (different) ++failures;
    }
#ifdef MR64_TRI_QUERY_ROM
    debugf("MR64 triangle-query cases=%u contacts=%u mismatches=%u\n",cases,contacts,failures);
    harness_done(failures ? "fail triangle-query differential" : "ok triangle-query differential");
#else
    printf("{\"passed\":%s,\"cases\":%u,\"contacts\":%u,\"mismatches\":%u}\n",
           failures ? "false" : "true",cases,contacts,failures);
    return failures ? 1 : 0;
#endif
}
