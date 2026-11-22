// Synthetic full-grid identity and ordered-candidate differential.
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#ifdef MR64_GRID_BOUNDS_ROM
#include "../engine/harness.h"
#endif
#include "../engine/world.c"
static void reference_cells(const world_grid_t *g, const level_tri_t *t, int *ix0, int *ix1, int *iz0, int *iz1) {
    float lx = t->v[0][0], hx = lx, lz = t->v[0][2], hz = lz;
    for (int v = 1; v < 3; ++v) {
        lx = fminf(lx, t->v[v][0]), hx = fmaxf(hx, t->v[v][0]);
        lz = fminf(lz, t->v[v][2]), hz = fmaxf(hz, t->v[v][2]);
    }
    *ix0 = (int)floorf((lx - g->x0) / GRID_CELL), *ix1 = (int)floorf((hx - g->x0) / GRID_CELL);
    *iz0 = (int)floorf((lz - g->z0) / GRID_CELL), *iz1 = (int)floorf((hz - g->z0) / GRID_CELL);
    if (*ix0 < 0) *ix0 = 0;
    if (*iz0 < 0) *iz0 = 0;
    if (*ix1 >= g->nx) *ix1 = g->nx - 1;
    if (*iz1 >= g->nz) *iz1 = g->nz - 1;
}
void reference_build(world_t *w,int r) {
    grid_indices(w);
    const level_room_t *room=&w->rooms[r];world_grid_t *g=&w->grids[r];
    if (g->first) return;
    g->x0 = room->min[0] - GRID_CELL, g->z0 = room->min[2] - GRID_CELL;
    g->nx = (int)((room->max[0] - room->min[0]) / GRID_CELL) + 3;
    g->nz = (int)((room->max[2] - room->min[2]) / GRID_CELL) + 3;
    if (g->nx * g->nz > 4096 || room->collision_count > 65535) {   // sky boxes: one cell
        g->x0 = -1e9f, g->z0 = -1e9f, g->nx = g->nz = 1;
    }
    const size_t cells = (size_t)g->nx * (size_t)g->nz;
    g->first = calloc(cells + 1, sizeof(uint32_t));
    const level_tri_t *tris = world_tris(w, r);
    g->box = calloc((size_t)(room->collision_count ? room->collision_count : 1) * 6, sizeof(float));
    for (uint32_t t = 0; t < room->collision_count; ++t)
        for (int k = 0; k < 3; ++k) {
            g->box[6 * t + k] = fminf(tris[t].v[0][k], fminf(tris[t].v[1][k], tris[t].v[2][k]));
            g->box[6 * t + 3 + k] = fmaxf(tris[t].v[0][k], fmaxf(tris[t].v[1][k], tris[t].v[2][k]));
        }
    int x0, x1, z0, z1;
    for (uint32_t t = 0; t < room->collision_count; ++t) {
        if (g->nx == 1) { ++g->first[1]; continue; }
        reference_cells(g, &tris[t], &x0, &x1, &z0, &z1);
        for (int z = z0; z <= z1; ++z)
            for (int x = x0; x <= x1; ++x) ++g->first[z * g->nx + x + 1];
    }
    for (size_t c = 0; c < cells; ++c) g->first[c + 1] += g->first[c];
    g->index = calloc(g->first[cells] ? g->first[cells] : 1, sizeof(uint16_t));
    uint32_t *fill = calloc(cells, sizeof(uint32_t));
    for (uint32_t t = 0; t < room->collision_count; ++t) {
        if (g->nx == 1) { g->index[fill[0]++] = (uint16_t)t; continue; }
        reference_cells(g, &tris[t], &x0, &x1, &z0, &z1);
        for (int z = z0; z <= z1; ++z)
            for (int x = x0; x <= x1; ++x) {
                const int c = z * g->nx + x;
                g->index[g->first[c] + fill[c]++] = (uint16_t)t;
            }
    }
    free(fill);
}
enum { TRI_CAP=64, CASES=512 };
static level_tri_t tris[TRI_CAP];
static uint32_t seed=0x79385da1u;
static unsigned cases,queries,nonempty,failures;
static uint64_t original_us,optimized_us;
static uint32_t next(void){seed=seed*1664525u+1013904223u;return seed;}
static float unit(void){return (next()>>8)*(1.f/16777216.f);}
static const uint8_t *payload(void *ctx,int room){(void)ctx;(void)room;return (const uint8_t *)tris;}
typedef struct {uint16_t order[TRI_CAP];unsigned count;} hits_t;
static void collect(void *ctx,const level_tri_t *tri){hits_t *h=ctx;if(h->count<TRI_CAP)h->order[h->count++]=(uint16_t)(tri-tris);else ++failures;}
static uint32_t now(void){
#ifdef MR64_GRID_BOUNDS_ROM
 return (uint32_t)get_ticks_us();
#else
 return 0;
#endif
}
// VR4300 cannot execute subnormal operands. Keep exact +/-zero cases and use
// nearby normal values around zero; other boundaries use true adjacent floats.
static float supported_neighbor(float value,float toward){return value==0 ? (toward>0 ? 0x1p-20f : -0x1p-20f) : nextafterf(value,toward);}
static int run(void){
 for(unsigned sample=0;sample<CASES;++sample){
  level_room_t room={0};for(int l=0;l<6;++l)room.links[l]=-1;
  float shift=sample%5==0 ? 1048576.f : sample%7==0 ? -1048576.f : (float)((int)(sample%19)-9);
  for(int k=0;k<3;++k){room.min[k]=shift-8.f;room.max[k]=shift+8.f;}
  if(sample%23==0){room.min[0]=-10000;room.max[0]=10000;room.min[2]=-10000;room.max[2]=10000;}
  room.collision_count=sample%17==0 ? 0 : sample%13==0 ? 1 : TRI_CAP;
  for(unsigned t=0;t<room.collision_count;++t){
   tris[t]=(level_tri_t){.texture=(uint16_t)t,.flags=(uint16_t)(t&1)};
   for(int v=0;v<3;++v)for(int k=0;k<3;++k){
    float value=shift+(unit()*24.f-12.f);
    if(t%5==0){value=shift-10.f+2.f*(float)(next()%11u);if(v==1)value=supported_neighbor(value,INFINITY);if(v==2)value=supported_neighbor(value,-INFINITY);}
    if(sample%11==0 && t<3)value=(t&1)?-0.f:0.f;
    tris[t].v[v][k]=value;
   }
  }
  world_t a={.rooms=&room,.room_count=1,.room_payload=payload},b=a;
  uint32_t start=now();reference_build(&a,0);original_us+=(uint32_t)(now()-start);
  start=now();world_build_room_grid(&b,0);optimized_us+=(uint32_t)(now()-start);
  world_grid_t *x=&a.grids[0],*y=&b.grids[0];size_t cells=(size_t)x->nx*x->nz;
  int bad=x->nx!=y->nx || x->nz!=y->nz || memcmp(&x->x0,&y->x0,2*sizeof(float)) || x->stamp_base!=y->stamp_base;
  bad|=memcmp(x->first,y->first,(cells+1)*sizeof(uint32_t))!=0;
  if(!bad)bad|=memcmp(x->index,y->index,(size_t)x->first[cells]*sizeof(uint16_t))!=0;
  bad|=memcmp(x->box,y->box,(size_t)room.collision_count*6*sizeof(float))!=0;
  if(bad){++failures;printf("grid mismatch case=%u\n",sample);return 1;}
  for(int q=0;q<32;++q){
   float p[3];for(int k=0;k<3;++k)p[k]=shift+(unit()*24.f-12.f);
   if(q<8)for(int k=0;k<3;++k)p[k]=(q&(1<<k))?room.max[k]:room.min[k];
   float reach=q%7==0?0.f:unit()*3.f;
   hits_t ah={0},bh={0};world_room_tris_near(&a,0,p,reach,collect,&ah);world_room_tris_near(&b,0,p,reach,collect,&bh);
   if(ah.count!=bh.count || memcmp(ah.order,bh.order,ah.count*sizeof(uint16_t))){++failures;printf("query mismatch case=%u query=%d\n",sample,q);return 1;}
   ++queries;nonempty+=ah.count>0;
  }
  ++cases;world_drop_room_grid(&a,0);world_drop_room_grid(&b,0);free(a.grids);free(b.grids);free(a.stamps);free(b.stamps);
 }
 if(cases!=CASES || queries!=CASES*32 || nonempty<1000)++failures;
#ifdef MR64_GRID_BOUNDS_ROM
 debugf("MR64 GRID cases=%u queries=%u nonempty=%u failures=%u original_us=%llu optimized_us=%llu\n",cases,queries,nonempty,failures,(unsigned long long)original_us,(unsigned long long)optimized_us);
#else
 printf("cases=%u queries=%u nonempty=%u failures=%u\n",cases,queries,nonempty,failures);
#endif
 return failures?1:0;
}
int main(void){
#ifdef MR64_GRID_BOUNDS_ROM
 harness_init("grid bounds differential");int result=run();harness_done(result?"fail grid bounds differential":"ok grid bounds differential");
#else
 return run();
#endif
}
