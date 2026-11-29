// Convert the private event bundle in place for host component probes.
#pragma once
#include "../engine/events.h"
static void message_swap2(void *p){uint8_t *b=p,t=b[0];b[0]=b[1];b[1]=t;}
static void message_swap4(void *p){uint8_t *b=p,t=b[0];b[0]=b[3];b[3]=t;t=b[1];b[1]=b[2];b[2]=t;}
static void events_host_order(uint8_t *data){
#if __BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__
    unsigned objects=(unsigned)data[8]<<8|data[9],actions=(unsigned)data[10]<<8|data[11],targets=(unsigned)data[12]<<8|data[13];
    event_object_t *o=(event_object_t *)(data+16);
    for(unsigned i=0;i<objects;++i){
        message_swap4(&o[i].id);message_swap2(&o[i].room);message_swap2(&o[i].parent);message_swap2(&o[i].instance);
        for(unsigned k=0;k<3;++k)message_swap4(&o[i].pos[k]);
        for(unsigned k=0;k<6;++k)message_swap4(&o[i].box[k]);
        message_swap4(&o[i].counter);message_swap4(&o[i].damage);
        for(unsigned k=0;k<EV_LISTS;++k){message_swap2(&o[i].lists[k][0]);message_swap2(&o[i].lists[k][1]);}
    }
    event_action_t *a=(event_action_t *)(o+objects);
    for(unsigned i=0;i<actions;++i){
        message_swap4(&a[i].delay);message_swap4(&a[i].condition);message_swap4(&a[i].value);
        message_swap2(&a[i].first_target);message_swap2(&a[i].target_count);
    }
    uint16_t *t=(uint16_t *)(a+actions);for(unsigned i=0;i<targets;++i)message_swap2(&t[i]);
#else
    (void)data;(void)message_swap2;(void)message_swap4;
#endif
}
