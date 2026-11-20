#include "room_anchor.h"
#include <limits.h>
#include <math.h>
#include <string.h>

// Match the RSP's arithmetic shift, including negative products.
static int64_t floor16(int64_t value) {
    int64_t q=value/65536;
    return q-(value<0 && value%65536!=0);
}
static bool fixed(int64_t value,int32_t *out) {
    value=floor16(value);
    if (value<INT32_MIN || value>INT32_MAX) return false;
    *out=(int32_t)value;return true;
}
bool room_anchor_begin(room_anchor_t *a,const int32_t view[4][4],
                       const int32_t projection[4][4],const double eye[3]) {
    memset(a,0,sizeof *a);
    for (int k=0;k<3;++k) if (!isfinite(eye[k])) return false;
    memcpy(a->view,view,sizeof a->view);memcpy(a->projection,projection,sizeof a->projection);
    memcpy(a->eye,eye,sizeof a->eye);
    const int rows[3]={0,1,3};double basis[3][3],cross[3][3];
    for (int r=0;r<3;++r) for (int c=0;c<3;++c) {
        basis[r][c]=0;
        for (int k=0;k<4;++k) basis[r][c]+=(double)projection[k][rows[r]]*view[c][k]/4294967296.0;
    }
    for (int k=0;k<3;++k) {
        const int x=(k+1)%3,y=(k+2)%3;
        for (int j=0;j<3;++j) cross[k][j]=basis[x][(j+1)%3]*basis[y][(j+2)%3]-basis[x][(j+2)%3]*basis[y][(j+1)%3];
    }
    const double det=basis[0][0]*cross[0][0]+basis[0][1]*cross[0][1]+basis[0][2]*cross[0][2];
    if (!isfinite(det) || det==0) return false;
    for (int r=0;r<3;++r) for (int c=0;c<3;++c) {
        a->inverse[r][c]=cross[c][r]/det;
        if (!isfinite(a->inverse[r][c])) return false;
    }
    return true;
}
bool room_anchor_translation(room_anchor_t *a,const int32_t scale[3],
                             const int32_t translation[3],int32_t result[3]) {
    if (!a->cached || memcmp(a->scale,scale,sizeof a->scale)) {
        a->cached=false;
        const int rows[3]={0,1,3};
        for (int c=0;c<3;++c) {
            if (!scale[c]) return false;
            int32_t mv[4];
            for (int k=0;k<4;++k)
                if (!fixed((int64_t)a->view[c][k]*scale[c],&mv[k])) return false;
            double clip[3];
            for (int r=0;r<3;++r) {
                int64_t sum=0;
                for (int k=0;k<4;++k) {
                    const int64_t term=(int64_t)a->projection[k][rows[r]]*mv[k];
                    if ((term>0 && sum>INT64_MAX-term) || (term<0 && sum<INT64_MIN-term)) return false;
                    sum+=term;
                }
                int32_t word;if (!fixed(sum,&word)) return false;
                clip[r]=(double)word/scale[c];
            }
            for (int r=0;r<3;++r) {
                double value=0;for (int k=0;k<3;++k) value+=a->inverse[r][k]*clip[k];
                a->correction[r][c]=(r==c ? 1.0 : 0.0)-value;
            }
        }
        memcpy(a->scale,scale,sizeof a->scale);a->cached=true;
    }
    int32_t corrected[3];
    for (int r=0;r<3;++r) {
        double position=translation[r]/65536.0;
        for (int c=0;c<3;++c)
            position+=a->correction[r][c]*(a->eye[c]-translation[c]/65536.0);
        const double rounded=round(position*65536.0);
        if (!isfinite(rounded) || rounded<INT32_MIN || rounded>INT32_MAX) return false;
        corrected[r]=(int32_t)rounded;
    }
    memcpy(result,corrected,sizeof corrected);return true;
}
