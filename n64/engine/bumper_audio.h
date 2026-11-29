// Most recent collision origins for one pad, in activation order.
#pragma once
#include "player.h"
#include <stdint.h>
#include <string.h>

typedef struct {
    float positions[PLAYER_SUBSTEPS][3];
    uint32_t newest;
    unsigned char next,count;
} bumper_audio_t;

static inline void bumper_audio_hit(bumper_audio_t *pad,uint32_t serial,const float position[3]) {
    if (serial-pad->newest!=1) pad->count=0;
    memcpy(pad->positions[pad->next],position,sizeof pad->positions[0]);
    pad->next=(pad->next+1)%PLAYER_SUBSTEPS;
    if (pad->count<PLAYER_SUBSTEPS) ++pad->count;
    pad->newest=serial;
}

static inline const float *bumper_audio_origin(const bumper_audio_t *pad,uint32_t serial) {
    const uint32_t age=pad->newest-serial;
    if (age>=pad->count) return NULL;
    return pad->positions[(pad->next+PLAYER_SUBSTEPS-1-age)%PLAYER_SUBSTEPS];
}
