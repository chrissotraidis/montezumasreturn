// Response probe for the same portable controller timeline as the ROM.
#include "animation.h"
#include <stdio.h>
#include <stdlib.h>

static uint8_t *read_file(const char *path, int *size) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    fseek(f, 0, SEEK_END); long n = ftell(f); rewind(f);
    if (n < 0 || n > 1024 * 1024) { fclose(f); return NULL; }
    uint8_t *data = malloc((size_t)n);
    if (!data || fread(data, 1, (size_t)n, f) != (size_t)n) { fclose(f); return NULL; }
    fclose(f); *size = (int)n; return data;
}

int main(int argc, char **argv) {
    if (argc != 3 && argc != 4) return 2;
    int size; uint8_t *data = read_file(argv[1], &size);
    animations_t a;
    if (!animations_init(&a, data, size, 4096)) return 2;
    const char *requested=getenv("MR64_ANIM_INSTANCE");
    const int instance=requested ? atoi(requested) : 0;
    data = read_file(argv[2], &size);
    if (!animations_program(&a, data, size)) return 2;
    if (!animations_bound(&a,instance)) return 2;
    int role; float dt, speed; unsigned pulse;
    animation_cursor_t previous = {};
    while (scanf("%d %f %f %u", &role, &dt, &speed, &pulse) == 4) {
        if (role < 0) animations_reset(&a);
        else animations_control(&a, instance, role, dt, speed, pulse);
        const animation_state_t *s = &a.states[a.binding_of[instance]];
        printf("%u %u %.9g %.9g %u %u %u %u", s->clip, s->definition,
               s->frame, s->fps, s->revision, s->loops, s->finished, animations_visible(&a, 0));
        if (argc == 4) printf(" %u", animations_crossed(s,&previous,strtof(argv[3],NULL)));
        putchar('\n');
        previous=(animation_cursor_t){s->revision,s->loops,s->frame};
    }
    return 0;
}
