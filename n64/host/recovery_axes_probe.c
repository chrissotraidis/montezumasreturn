// Feed yaw, pitch, recovery time and the native 3x3 view matrix per sample.
#include "math_compat.h"
#include "player.h"
#include "view_axes.h"
#include <stdio.h>

int main(void) {
    player_t player={0};
    float yaw,pitch,native[9],peak=0;
    unsigned rows=0,transition_rows=0;
    float transition_peak=0;
    while (scanf("%f %f %f",&yaw,&pitch,&player.dizzy_elapsed)==3) {
        for (int i=0;i<9;i++)
            if (scanf("%f",&native[i])!=1) return 1;
        const float sy=sinf(yaw),cy=cosf(yaw),sp=sinf(pitch),cp=cosf(pitch);
        float r[3],u[3],f[3]={sy*cp,sp,-cy*cp};
        view_screen_axes(sy,cy,sp,cp,player_view_roll(&player),r,u);
        for (int k=0;k<3;k++) {
            const float axis[3]={r[k],u[k],f[k]};
            for (int j=0;j<3;j++) {
                const float error=fabsf(axis[j]-native[3*k+j]);
                if (!isfinite(error)) return 1;
                if (player.dizzy_elapsed<.27f) {
                    transition_peak=fmaxf(transition_peak,error);
                } else {
                    if (error>=.00004f) return 1;
                    peak=fmaxf(peak,error);
                }
            }
        }
        if (player.dizzy_elapsed<.27f) ++transition_rows;
        ++rows;
    }
    if (!feof(stdin) || rows<=transition_rows || !transition_rows) return 1;
    printf("%u settled matrices, peak error %.8f; %u transition matrices, peak error %.8f\n",
           rows-transition_rows,peak,transition_rows,transition_peak);
    return 0;
}
