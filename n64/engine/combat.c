#include "combat.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

float combat_land_damage(const float direction[3],const float forward[3],
                         const float impulse[3],float side,float back) {
    float dot=0;
    for (int k=0;k<3;++k) dot+=direction[k]*forward[k];
    const float alignment=fminf(1,fabsf(dot));
    float facing=1-side+side*alignment;
    if (dot>=0) facing*=back;
    // Observed angle response uses X/Y, including its world-axis asymmetry.
    // It rises linearly from half strength at ratio 1 to full strength at 4.
    const float vertical=fabsf(impulse[1]);
    const float ratio=vertical>1e-6f ?
        fminf(4,fmaxf(1,sqrtf(impulse[0]*impulse[0]+impulse[1]*impulse[1])/vertical)) : 4;
    return facing*(.5f+(ratio-1)/6);
}

float combat_air_damage(const float direction[3],const float forward[3],const float impulse[3]) {
    // Six independent native eagle hits fit this symmetric facing response.
    return combat_land_damage(direction,forward,impulse,.4f,1);
}

static uint16_t u16(const uint8_t *p) { return (uint16_t)(p[0]<<8 | p[1]); }
static float f32(const uint8_t *p) {
    uint32_t bits=(uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
    float value;memcpy(&value,&bits,4);return value;
}
combat_def_t *combat_load(const uint8_t *data,int size,int actors) {
    if (!data || size<16 || memcmp(data,"MR64CB01",8) || u16(data+8)!=actors ||
        u16(data+10)!=16 || size!=16+16*actors) return NULL;
    combat_def_t *defs=calloc((size_t)(actors ? actors : 1),sizeof *defs);
    if (!defs) return NULL;
    for (int i=0;i<actors;++i) {
        const uint8_t *r=data+16+16*i;combat_def_t *d=&defs[i];
        d->flags=u16(r+2);d->side=f32(r+4);d->back=f32(r+8);d->mode1_frame=f32(r+12);
        if (u16(r)!=i || (d->flags&~31u) || ((d->flags&COMBAT_STUN_WHILE_PUNCHING) && (d->flags&COMBAT_DELAYED)) || !isfinite(d->side) || d->side<0 || d->side>1 ||
            !isfinite(d->back) || d->back<0 || !isfinite(d->mode1_frame) || d->mode1_frame< -1 ||
            ((d->flags&COMBAT_NO_HIT_CUE) && (!(d->flags&COMBAT_DELAYED) || d->mode1_frame!=-1)) ||
            ((d->flags&COMBAT_DELAYED) && !(d->flags&COMBAT_NO_HIT_CUE) && d->mode1_frame<0)) { free(defs);return NULL; }
    }
    return defs;
}
