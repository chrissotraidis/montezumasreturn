#include "room_anchor.h"
#include <assert.h>
#include <limits.h>
#include <math.h>
#include <stdio.h>
#include <string.h>
static int32_t fp(double x) {return (int32_t)(x*65536);}
static int64_t shift(int64_t x) {return x/65536-(x<0 && x%65536!=0);}
int main(void) {
    unsigned cases=0;
    for (int n=0;n<1000;++n) {
        const double angle=n*.0137,c=cos(angle),s=sin(angle);
        int32_t v[4][4]={{fp(c),0,fp(s),0},{0,65536,0,0},{fp(-s),0,fp(c),0},{0,0,0,65536}};
        int32_t p[4][4]={{fp(1.8),0,0,0},{0,fp(2.4),0,0},{0,0,fp(-1.0002),-65536},{0,0,fp(-3.2),0}};
        const double eye[3]={n*.121-60,48.3,225.4};
        room_anchor_t a;assert(room_anchor_begin(&a,v,p,eye));
        for (int m=0;m<2;++m) {
            const int32_t d[3]={m ? -2048 : 2048,2048,2048};
            const int32_t t[3]={fp(-16.123),fp(n%2 ? 40 : -40),fp(222.25)};
            int32_t out[3],again[3];assert(room_anchor_translation(&a,d,t,out));
            assert(room_anchor_translation(&a,d,t,again));assert(!memcmp(out,again,sizeof out));
            const int rows[3]={0,1,3};
            for (int r=0;r<3;++r) {
                double error=0,bound=0;
                for (int j=0;j<3;++j) {
                    double b=0;int64_t sum=0;
                    for (int k=0;k<4;++k) {
                        b+=(double)p[k][rows[r]]*v[j][k]/4294967296.0;
                        sum+=(int64_t)p[k][rows[r]]*shift((int64_t)v[j][k]*d[j]);
                    }
                    const double linear=(double)shift(sum)/d[j];
                    error+=b*(out[j]/65536.0-eye[j])+linear*(eye[j]-t[j]/65536.0);
                    bound+=fabs(b)*.50001/65536;
                }
                assert(fabs(error)<=bound+1e-10);
            }
            ++cases;
        }
        const int32_t zero[3]={0,2048,2048},t[3]={0},good[3]={2048,2048,2048};
        int32_t out[3]={12,34,56};assert(!room_anchor_translation(&a,zero,t,out));
        assert(out[0]==12 && out[1]==34 && out[2]==56);
        assert(room_anchor_translation(&a,good,t,out));
    }
    room_anchor_t a;int32_t zero[4][4]={{0}};double eye[3]={0};
    assert(!room_anchor_begin(&a,zero,zero,eye));
    eye[0]=NAN;assert(!room_anchor_begin(&a,zero,zero,eye));
    // Exact transforms preserve signed fixed-point endpoints; products that
    // cannot fit the RSP matrix words fail without modifying the destination.
    int32_t identity[4][4]={{65536,0,0,0},{0,65536,0,0},{0,0,65536,0},{0,0,0,65536}};
    int32_t projection[4][4]={{65536,0,0,0},{0,65536,0,0},{0,0,0,65536},{0,0,65536,0}};
    eye[0]=0;
    assert(room_anchor_begin(&a,identity,projection,eye));
    const int32_t scale[3]={2048,2048,2048},endpoints[3]={INT32_MIN,INT32_MAX,0};
    int32_t output[3];assert(room_anchor_translation(&a,scale,endpoints,output));
    assert(!memcmp(output,endpoints,sizeof output));
    identity[0][0]=INT32_MAX;
    assert(room_anchor_begin(&a,identity,projection,eye));
    const int32_t overflow_scale[3]={INT32_MAX,2048,2048};
    output[0]=12;output[1]=34;output[2]=56;
    assert(!room_anchor_translation(&a,overflow_scale,endpoints,output));
    assert(output[0]==12 && output[1]==34 && output[2]==56);
    puts("{\"passed\":true,\"anchor_cases\":2000}");
    return cases!=2000;
}
