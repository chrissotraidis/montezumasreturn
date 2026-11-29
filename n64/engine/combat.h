// Strike response fitted to read-only native message/health observations.
#pragma once
#include <stdint.h>

// Inputs are normalized hit direction and target forward vector. Side/back
// coefficients come from the target's authored controller, not engine tables.
float combat_land_damage(const float direction[3],const float forward[3],
                         const float impulse[3],float side,float back);

float combat_air_damage(const float direction[3],const float forward[3],const float impulse[3]);

enum { COMBAT_HURT_BY_MONTE=1, COMBAT_DELAYED=2, COMBAT_RECOVERY=4, COMBAT_STUN_WHILE_PUNCHING=8, COMBAT_NO_HIT_CUE=16 };
typedef struct { uint16_t flags; float side,back,mode1_frame; } combat_def_t;
// Allocates validated immutable recipes; the encoded input may then be freed.
combat_def_t *combat_load(const uint8_t *data,int size,int actors);
