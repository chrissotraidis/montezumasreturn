// Synthetic ordered-contact and conservative-empty-region regression.
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
#include "../engine/world.c"
enum { ROOMS=2, TRIS=96 };
typedef struct { level_tri_t triangles[ROOMS][TRIS]; } payload_t;
static const uint8_t *payload(void *ctx,int room) {
    return (const uint8_t *)((payload_t *)ctx)->triangles[room];
}
static uint32_t rng=0x91da72ac;
static float unit(void) { rng=rng*1664525u+1013904223u;return (rng>>8)*(1.f/16777216.f); }
static unsigned checks,clear_regions,contacts;
// Independent exhaustive triangle bounds; no grid, stamps or candidate cache.
static int candidates(const payload_t *data,const level_room_t *rooms,int room,const float p[3],float radius) {
    int near[7]={room},count=1,result=0;
    for(int l=0;l<6;++l)if(rooms[room].links[l]>=0)near[count++]=rooms[room].links[l];
    for(int r=0;r<count;++r) {
        int id=near[r];int outside=0;
        for(int k=0;k<3;++k)outside|=p[k]<rooms[id].min[k]-radius || p[k]>rooms[id].max[k]+radius;
        if(outside)continue;
        for(int t=0;t<TRIS;++t) {
            const level_tri_t *tri=&data->triangles[id][t];int possible=1;
            for(int k=0;k<3;++k) {
                float low=fminf(tri->v[0][k],fminf(tri->v[1][k],tri->v[2][k]));
                float high=fmaxf(tri->v[0][k],fmaxf(tri->v[1][k],tri->v[2][k]));
                possible &= p[k]>=low-radius && p[k]<=high+radius;
            }
            result+=possible;
        }
    }
    return result;
}
static int conservative_main(void) {
    payload_t data={0};level_room_t rooms[ROOMS]={0};
    for(int r=0;r<ROOMS;++r) {
        for(int l=0;l<6;++l)rooms[r].links[l]=-1;
        rooms[r].links[0]=1-r;rooms[r].collision_count=TRIS;
        for(int k=0;k<3;++k){rooms[r].min[k]=-4;rooms[r].max[k]=8;}
        for(int t=0;t<TRIS;++t) {
            level_tri_t *tri=&data.triangles[r][t];float p[3];
            for(int k=0;k<3;++k)p[k]=unit()*8-3;
            for(int v=0;v<3;++v)for(int k=0;k<3;++k)tri->v[v][k]=p[k]+unit()*.5f;
        }
    }
    world_t w={.rooms=rooms,.room_count=ROOMS,.room_payload=payload,.room_ctx=&data};
    for(int i=0;i<30000;++i) {
        float lo[3],hi[3],radius=unit()*1.5f;
        for(int k=0;k<3;++k){float center=unit()*24-12;lo[k]=center-.125f;hi[k]=center+.125f;}
        if(i%4==0) {
            float edge=(i%13)-6;
            lo[0]=nextafterf(edge,(i&1)?INFINITY:-INFINITY);hi[0]=lo[0]+.25f;
        }
        int room=i&1;
        if(i%127==0){world_drop_room_grid(&w,0);world_drop_room_grid(&w,1);}
        bool empty=world_region_empty(&w,room,lo,hi,radius);clear_regions+=empty;
        for(int sample=0;sample<20;++sample) {
            float p[3];
            for(int k=0;k<3;++k)p[k]=sample<8 ? ((sample&(1<<k))?hi[k]:lo[k]) : lo[k]+unit()*(hi[k]-lo[k]);
            float reach=sample<8?radius:unit()*radius;
            int hits=candidates(&data,rooms,room,p,reach);contacts+=hits>0;++checks;
            if(empty && hits){fprintf(stderr,"miss region=%d sample=%d room=%d radius=%g\n",i,sample,room,(double)reach);return 1;}
        }
    }
    // Exercise the single-cell fallback used by exceptionally large rooms.
    for(int r=0;r<ROOMS;++r){world_drop_room_grid(&w,r);rooms[r].min[0]=-10000;rooms[r].max[0]=10000;}
    float lo[3]={-1,-1,-1},hi[3]={1,1,1};
    assert(!world_region_empty(&w,0,lo,hi,4));
    for(int r=0;r<ROOMS;++r){world_drop_room_grid(&w,r);free(w.grids[r].first);}
    free(w.grids);free(w.stamps);
    assert(clear_regions>1000 && contacts>1000);
    printf("ok conservative regions=30000 clear=%u subqueries=%u contacts=%u single_cell=pass\n",clear_regions,checks,contacts);
    return 0;
}

#include "../engine/player.c"
typedef struct {float n[3],distance,damage,step[3];uint16_t flags,texture;} hit_t;
typedef struct {hit_t hits[512];int count;} hits_t;
static void collect_hit(void *ctx,const float n[3],float distance) {
    hits_t *h=ctx;assert(h->count<512);hit_t *hit=&h->hits[h->count++];
    memcpy(hit->n,n,sizeof hit->n);hit->distance=distance;hit->damage=world_contact_damage;
    memcpy(hit->step,surface_step,sizeof hit->step);hit->flags=touch_flags;hit->texture=world_contact_texture;
}
static unsigned comparisons,body_hits,static_hits;
static scene_empty_region_t caches[32];
static int query_slot;
static void compare(world_t *w,int room,float p[3],float reach,bool environment,bool objects) {
    hits_t old={0},cached={0};
    scene_query_parts(w,room,p,reach,environment,objects,collect_hit,&old);
    scene_query_parts_cached(w,room,p,reach,environment,objects,collect_hit,&cached,
                             query_slot<32 ? &caches[query_slot] : NULL);
    assert(old.count==cached.count && !memcmp(old.hits,cached.hits,(size_t)old.count*sizeof(hit_t)));
    for(int i=0;i<old.count;++i) {body_hits+=old.hits[i].damage==7;static_hits+=old.hits[i].texture!=LEVEL_NO_TEXTURE;}
    ++comparisons;
}
int main(void) {
    assert(conservative_main()==0);
    payload_t data={0};level_room_t rooms[ROOMS]={0};
    for(int r=0;r<ROOMS;++r) {
        for(int l=0;l<6;++l)rooms[r].links[l]=-1;
        rooms[r].links[0]=1-r;rooms[r].collision_count=TRIS;
        for(int k=0;k<3;++k){rooms[r].min[k]=-4;rooms[r].max[k]=8;}
        for(int t=0;t<TRIS;++t) {
            level_tri_t *tri=&data.triangles[r][t];tri->texture=t+r*TRIS;tri->flags=t&3;
            float x=unit()*8-3,z=unit()*8-3,y=unit()*4-2;
            tri->v[0][0]=x;tri->v[0][1]=y;tri->v[0][2]=z;
            tri->v[1][0]=x+1;tri->v[1][1]=y;tri->v[1][2]=z;
            tri->n[1]=1;tri->d=y;
            tri->v[2][0]=x;tri->v[2][1]=y;tri->v[2][2]=z+1;
        }
    }
    body_t body={.radius=.5f,.sphere=.5f,.damage=7,.enabled=true};
    int by_room[1]={0},room_first[3]={0,1,1};
    bodies_t bodies={.list=&body,.count=1,.by_room=by_room,.room_first=room_first,.room_count=2};
    world_t w={.rooms=rooms,.room_count=ROOMS,.room_payload=payload,.room_ctx=&data,.bodies=&bodies};
    world_build_grids(&w);
    for(int i=0;i<30000;++i) {
        query_slot=i%64;float p[3],reach=.01f+unit();
        for(int k=0;k<3;++k)p[k]=unit()*18-8;
        for(int k=0;k<3;++k){body.now.t[k]=p[k];body.before.t[k]=p[k]-.05f;}
        body.now.t[0]+=.1f;
        compare(&w,i&1,p,reach,true,true);
        // The static-empty proof must never cache a moving body's absence.
        for(int k=0;k<3;++k)body.now.t[k]+=10;
        compare(&w,i&1,p,reach,true,true);
        for(int k=0;k<3;++k){body.now.t[k]=p[k];body.before.t[k]=p[k]-.02f;}
        body.now.t[0]+=.2f;
        compare(&w,i&1,p,reach,true,true);
        compare(&w,i&1,p,reach,false,true);
        compare(&w,i&1,p,reach,true,false);
        if(i%127==0){world_drop_room_grid(&w,0);world_drop_room_grid(&w,1);}
    }
    assert(body_hits>20000 && static_hits>100);
    // A new payload in the same world/address invalidates an old empty proof.
    query_slot=0;float high[3]={0,6,0};compare(&w,0,high,.1f,true,false);
    assert(caches[0].valid && caches[0].empty);
    const uint64_t epoch=caches[0].epoch;
    world_drop_room_grid(&w,0);assert(w.collision_epoch!=epoch);
    for(int t=0;t<TRIS;++t) {
        level_tri_t *tri=&data.triangles[0][t];
        tri->v[0][0]=-1;tri->v[0][1]=6;tri->v[0][2]=-1;
        tri->v[1][0]=-1;tri->v[1][1]=6;tri->v[1][2]=1;
        tri->v[2][0]=1;tri->v[2][1]=6;tri->v[2][2]=-1;
        tri->n[1]=1;tri->d=6;
    }
    compare(&w,0,high,.1f,true,false);assert(!caches[0].empty);
    // Enlarging the radius must discard an empty proof, even at the same point.
    float above[3]={0,7,0};compare(&w,0,above,.1f,true,false);assert(caches[0].empty);
    compare(&w,0,above,2,true,false);assert(!caches[0].empty);
    printf("ok scene comparisons=%u body_hits=%u static_hits=%u fallback_slots=32 invalidation=pass radius=pass\n",comparisons,body_hits,static_hits);
    for(int r=0;r<ROOMS;++r)world_drop_room_grid(&w,r);
    free(w.grids);free(w.stamps);
    return 0;
}
