// Screen axes used by the camera and the render portal windows.
#pragma once
#include <math.h>

static inline void view_screen_axes(float sy,float cy,float sp,float cp,float roll,
                                    float right[3],float up[3]) {
    right[0]=cy; right[1]=0; right[2]=sy;
    up[0]=-sy*sp; up[1]=cp; up[2]=cy*sp;
    if (roll!=0) {
        const float s=sinf(roll), c=cosf(roll);
        for (int k=0;k<3;++k) {
            const float r=right[k], u=up[k];
            right[k]=c*r+s*u;
            up[k]=c*u-s*r;
        }
    }
}
