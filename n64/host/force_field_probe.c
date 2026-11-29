// Synthetic/native-observation adapter for the production force calculation.
#include "force_zone.h"
#include <stdio.h>
#include <string.h>
int main(int argc,char **argv) {
    if (argc>1 && !strcmp(argv[1],"scale")) {
        float r2,magnitude;int falloff;
        while (scanf("%f %f %d",&r2,&magnitude,&falloff)==3)
            printf("%.9g\n",force_radial_scale(r2,magnitude,falloff!=0));
        return ferror(stdin) ? 1 : 0;
    }
    const float limit=argc>1 && !strcmp(argv[1],"bounded") ? 10 : 1000000;
    float mass,p[3],origin[3],magnitude;int falloff;
    while (scanf("%f %f %f %f %f %f %f %f %d",&mass,&p[0],&p[1],&p[2],
                 &origin[0],&origin[1],&origin[2],&magnitude,&falloff)==9) {
        level_zone_t zone={.min={-limit,-limit,-limit},.max={limit,limit,limit},
            .origin={origin[0],origin[1],origin[2]},.drag=magnitude,
            .effect=falloff ? ZONE_AXIS_RADIAL_FALLOFF : ZONE_AXIS_RADIAL_ACCELERATION};
        float force[3];
        force_radial_zone(&zone,p,mass,force);
        printf("%.9g %.9g %.9g\n",force[0],force[1],force[2]);
    }
    return ferror(stdin) ? 1 : 0;
}
