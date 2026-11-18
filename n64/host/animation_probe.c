// Host probe for the same animation sampler used in the ROM.
#include "animation.h"
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc != 2 && argc != 3) return 2;
    FILE *file = fopen(argv[1], "rb");
    if (!file) return 2;
    fseek(file, 0, SEEK_END);
    const long size = ftell(file);
    rewind(file);
    if (size < 0 || size > 64 * 1024 * 1024) return 2;
    uint8_t *data = malloc((size_t)size);
    if (!data || fread(data, 1, (size_t)size, file) != (size_t)size) return 2;
    fclose(file);
    animations_t animations;
    if (!animations_init(&animations, data, (int)size, 4096)) return 2;
    int clip, node;
    float frame;
    int previous; float old_frame,elapsed;
    while (argc==3 ? scanf("%d %f %d %f %f %d",&previous,&old_frame,&clip,&frame,&elapsed,&node)==6 :
                     scanf("%d %d %f", &clip, &node, &frame)==3) {
        float rotation[9], translation[3];
        if (argc==3) {
            if (!animations_sample_blended(&animations,previous,old_frame,clip,frame,elapsed,node,rotation,translation)) return 1;
        } else if (!animations_sample(&animations, clip, node, frame, rotation, translation)) return 1;
        for (int k = 0; k < 9; ++k) printf("%.9g ", rotation[k]);
        printf("%.9g %.9g %.9g\n", translation[0], translation[1], translation[2]);
    }
    return 0;
}
