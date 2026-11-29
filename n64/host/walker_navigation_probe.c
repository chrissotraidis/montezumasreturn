// Synthetic NAV1 load, reset and malformed-payload checks.
#include "actors.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void put16(uint8_t *data, unsigned value) {
    data[0]=(uint8_t)(value>>8);data[1]=(uint8_t)value;
}

static void put_float(uint8_t *data,float value) {
    uint32_t bits;
    memcpy(&bits,&value,4);
    for (int i=0;i<4;++i) data[i]=(uint8_t)(bits>>(24-8*i));
}

int main(void) {
    _Alignas(8) uint8_t data[16+sizeof(actor_def_t)+8+4+36+4]={0};
    memcpy(data,"MR64AC05",8);
    put16(data+8,1);data[14]=1;
    actor_def_t *def=(actor_def_t *)(data+16);
    def->kind=ACTOR_WALKER;def->flags=ACTOR_SCARED|ACTOR_CONTACT_PENALTY;
    uint8_t *extra=data+16+sizeof *def;
    memcpy(extra,"NAV1",4);
    put16(extra+4,1);put16(extra+6,1);put_float(extra+8,.125f);
    uint8_t *record=extra+12;
    put16(record+2,6);put16(record+4,3);put16(record+6,2);
    put_float(record+20,.25f);put_float(record+24,.25f);
    put_float(record+28,9);put_float(record+32,17);
    record[36]=0x67;
    world_t world={.texture_count=1};
    actors_t actors;
    if (!actors_init(&actors,data,sizeof data,&world)) return 1;
    actor_t *walker=&actors.list[0];
    if (!walker->area || walker->area->width!=3 || walker->area->height!=2 ||
        walker->area->plane!=6 || walker->area->cells[0]!=0x67 || !actors.contact_penalties) return 2;
    walker->plan.random=123;walker->plan.valid=true;
    actors_reset(&actors,&world);
    if (!walker->area || walker->plan.valid || walker->plan.random!=1) return 3;
    free(actors.list);free(actors.taken);
    if (actors_init(&actors,data,sizeof data-1,&world)) return 4;
    put16(record,1);
    if (actors_init(&actors,data,sizeof data,&world)) return 5;
    put16(record,0);put_float(record+20,0);
    if (actors_init(&actors,data,sizeof data,&world)) return 6;
    put_float(record+20,.25f);def->kind=ACTOR_FLYER;
    if (actors_init(&actors,data,sizeof data,&world)) return 7;
    puts("walker navigation checks passed");
    return 0;
}
