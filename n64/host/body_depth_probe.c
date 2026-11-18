// Native-observation response fixture: no gameplay state is injected.
#include "poses.h"
#include <stdio.h>
#include <string.h>
int main(int argc,char **argv) {
    if (argc==2 && !strcmp(argv[1],"threshold")) {
        actor_def_t d={0}; actor_t a={.def=&d};
        while (scanf("%f %f %f %f",&d.depth_start,&d.depth_target,&d.depth_period,&a.death_elapsed)==4)
            printf("%.9g\n",poses_depth_value(&a));
        return ferror(stdin) ? 1 : 0;
    }
    float depth,threshold;
    while (scanf("%f %f",&depth,&threshold)==2) printf("%.9g\n",poses_depth_pulse(depth,threshold));
    return ferror(stdin) ? 1 : 0;
}
