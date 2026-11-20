// Align quantized room transforms at the common camera origin.
// Matrices use Tiny3D column-major signed 16.16 words; no SDK dependency.
#pragma once
#include <stdbool.h>
#include <stdint.h>
typedef struct {
    int32_t view[4][4],projection[4][4],scale[3];
    double inverse[3][3],eye[3],correction[3][3];
    bool cached;
} room_anchor_t;
bool room_anchor_begin(room_anchor_t *anchor,const int32_t view[4][4],
                       const int32_t projection[4][4],const double eye[3]);
bool room_anchor_translation(room_anchor_t *anchor,const int32_t scale[3],
                             const int32_t translation[3],int32_t result[3]);
