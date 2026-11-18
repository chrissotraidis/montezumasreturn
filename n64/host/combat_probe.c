// Response fixture only: reads observed/synthetic vectors, never game state.
#include "combat.h"
#include <stdio.h>
#include <string.h>
int main(int argc,char **argv) {
    const int air=argc==2 && !strcmp(argv[1],"air");
    float direction[3],forward[3],impulse[3],side,back;
    while (scanf("%f %f %f %f %f %f %f %f %f %f %f",
                 &direction[0],&direction[1],&direction[2],&forward[0],&forward[1],&forward[2],
                 &impulse[0],&impulse[1],&impulse[2],&side,&back)==11)
        printf("%.9g\n",air ? combat_air_damage(direction,forward,impulse) : combat_land_damage(direction,forward,impulse,side,back));
    return 0;
}
