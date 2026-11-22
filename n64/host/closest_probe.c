// Differential against the pre-initializer loop implementation.
#include "../engine/player.h"
#ifdef MR64_CLOSEST_QUERY_ROM
#include "../engine/harness.h"
#endif
#include <math.h>
#include <stdio.h>
#include <string.h>
static float dot3(const float a[3],const float b[3]){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static void reference_closest(const float p[3], const float a[3], const float b[3], const float c[3],
                           float out[3]) {
    float ab[3], ac[3], ap[3], bp[3], cp[3];
    for (int i = 0; i < 3; ++i) ab[i] = b[i] - a[i], ac[i] = c[i] - a[i], ap[i] = p[i] - a[i];
    const float d1 = dot3(ab, ap), d2 = dot3(ac, ap);
    if (d1 <= 0 && d2 <= 0) { memcpy(out, a, 12); return; }
    for (int i = 0; i < 3; ++i) bp[i] = p[i] - b[i];
    const float d3 = dot3(ab, bp), d4 = dot3(ac, bp);
    if (d3 >= 0 && d4 <= d3) { memcpy(out, b, 12); return; }
    const float vc = d1 * d4 - d3 * d2;
    if (vc <= 0 && d1 >= 0 && d3 <= 0) {
        const float t = d1 / (d1 - d3);
        for (int i = 0; i < 3; ++i) out[i] = a[i] + t * ab[i];
        return;
    }
    for (int i = 0; i < 3; ++i) cp[i] = p[i] - c[i];
    const float d5 = dot3(ab, cp), d6 = dot3(ac, cp);
    if (d6 >= 0 && d5 <= d6) { memcpy(out, c, 12); return; }
    const float vb = d5 * d2 - d1 * d6;
    if (vb <= 0 && d2 >= 0 && d6 <= 0) {
        const float t = d2 / (d2 - d6);
        for (int i = 0; i < 3; ++i) out[i] = a[i] + t * ac[i];
        return;
    }
    const float va = d3 * d6 - d5 * d4;
    if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) {
        const float t = (d4 - d3) / ((d4 - d3) + (d5 - d6));
        for (int i = 0; i < 3; ++i) out[i] = b[i] + t * (c[i] - b[i]);
        return;
    }
    const float den = 1.0f / (va + vb + vc), v = vb * den, w = vc * den;
    for (int i = 0; i < 3; ++i) out[i] = a[i] + ab[i] * v + ac[i] * w;
}
static unsigned rng=0x19264937;
static float unit(void){rng=rng*1664525u+1013904223u;return (float)(rng>>8)/16777216.f;}
int main(void){
#ifdef MR64_CLOSEST_QUERY_ROM
    harness_init("closest-point differential");
#endif
    unsigned bad=0;const unsigned cases=524288;
    for(unsigned i=0;i<cases;++i){
        const float scales[]={.00001f,.01f,1.f,100.f,100000.f};
        const float scale=scales[i%5];float a[3],b[3],c[3],p[3],x[3],y[3];
        for(int k=0;k<3;++k){a[k]=(unit()*2-1)*scale;b[k]=(unit()*2-1)*scale;c[k]=(unit()*2-1)*scale;p[k]=(unit()*2-1)*scale;}
        if(i%16==0)memcpy(p,a,sizeof p);
        if(i%16==1)memcpy(p,b,sizeof p);
        if(i%16==2)memcpy(p,c,sizeof p);
        if(i%16==3)for(int k=0;k<3;++k)p[k]=(a[k]+b[k])*.5f;
        if(i%16==4)memcpy(c,b,sizeof c);
        if(i%16==5){memcpy(b,a,sizeof b);memcpy(c,a,sizeof c);}
        reference_closest(p,a,b,c,x);world_closest_on_tri(p,a,b,c,y);
        if(memcmp(x,y,sizeof x))++bad;
    }
#ifdef MR64_CLOSEST_QUERY_ROM
    debugf("MR64 closest-point cases=%u mismatches=%u\n",cases,bad);
    harness_done(bad?"fail closest-point differential":"ok closest-point differential");
#else
    printf("{\"cases\":%u,\"mismatches\":%u}\n",cases,bad);return bad?1:0;
#endif
}
