#include "lights.h"
#include <math.h>
#include <float.h>
#include <string.h>
#include <stdint.h>

bool lights_keys_decode(const uint8_t record[104],light_keys_t *keys) {
    if (!record || !keys) return false;
    const unsigned count=(unsigned)record[0]<<24|(unsigned)record[1]<<16|record[2]<<8|record[3];
    if (!count || count>LIGHT_MAX_KEYS) return false;
    light_keys_t result={.count=count};
    for (int i=0;i<25;++i) {
        const uint8_t *p=record+4+4*i;
        const uint32_t bits=(uint32_t)p[0]<<24|(uint32_t)p[1]<<16|p[2]<<8|p[3];
        if ((bits&0x7f800000u)==0x7f800000u) return false;
        float value;memcpy(&value,&bits,4);
        if (i==0) { if (value<=0) return false;result.period=value; }
        else {
            if (value<0 || (i>3*(int)count && bits)) return false;
            result.colors[(i-1)/3][(i-1)%3]=value;
        }
    }
    *keys=result;return true;
}

static bool key_intervals_step(const light_keys_t *keys,unsigned intervals,float *clock,float dt,float color[3]) {
    if (!keys || !clock || !color || !keys->count || keys->count>LIGHT_MAX_KEYS || intervals<keys->count ||
        !isfinite(keys->period) || keys->period<=0 || !isfinite(*clock) || *clock<0 || *clock>=keys->period ||
        !isfinite(dt) || dt<0 || !isfinite(*clock+dt)) return false;
    for (unsigned i=0;i<keys->count;++i) for (int k=0;k<3;++k)
        if (!isfinite(keys->colors[i][k]) || keys->colors[i][k]<0) return false;
    const float next=fmodf(*clock+dt,keys->period);
    const float phase=(float)intervals*(next/keys->period);
    const unsigned first=(unsigned)floorf(phase);
    if (first>=intervals) return false;
    const unsigned second=(first+1)%intervals;
    const unsigned from=first<keys->count ? first : keys->count-1;
    const unsigned to=second<keys->count ? second : keys->count-1;
    const float fraction=phase-(float)first;
    float result[3];
    for (int k=0;k<3;++k) {
        const float a=keys->colors[from][k],b=keys->colors[to][k];
        result[k]=a+(b-a)*fraction;
        if (!isfinite(result[k])) return false;
    }
    *clock=next;memcpy(color,result,sizeof result);return true;
}

bool lights_key_step(const light_keys_t *keys,float *clock,float dt,float color[3]) {
    return keys && key_intervals_step(keys,keys->count,clock,dt,color);
}

// Both entry points share the exact rounded arithmetic and derived checks.
static inline bool point_strength_delta(float intensity,float material_response,const float delta[3],
                                       const float normal[3],float *strength,float *squared_distance,float *inverse_distance) {
    const float facing=normal[2]*delta[2]+normal[0]*delta[0]+normal[1]*delta[1];
    if (!isfinite(facing)) return false;
    if (facing<=0 || intensity==0 || material_response==0) { *strength=0;return true; }
    const float squared=delta[2]*delta[2]+delta[0]*delta[0]+delta[1]*delta[1];
    if (!isfinite(squared)) return false;
    uint32_t bits;memcpy(&bits,&squared,4);bits&=0xfffff800u;
    float quantized;memcpy(&quantized,&bits,4);
    if (quantized<=0) return false;
    const float inverse=1.0f/quantized;
    const float value=material_response*intensity*facing*inverse;
    if (inverse_distance) *inverse_distance=inverse;
    if (!isfinite(value)) return false;
    if (squared_distance) *squared_distance=quantized;
    *strength=value;return true;
}

#ifdef N64
__attribute__((aligned(4096))) // Avoid the measured slow room-loop code layout.
#endif
bool lights_point_strength(float intensity,float material_response,const float light[3],
                           const float position[3],const float normal[3],float *strength) {
    if (!light || !position || !normal || !strength || !isfinite(intensity) || intensity<0 ||
        !isfinite(material_response)) return false;
    float delta[3];
    for (int k=0;k<3;++k) {
        if (!isfinite(light[k]) || !isfinite(position[k]) || !isfinite(normal[k])) return false;
        delta[k]=light[k]-position[k];if (!isfinite(delta[k])) return false;
    }
    return point_strength_delta(intensity,material_response,delta,normal,strength,NULL,NULL);
}

// Source fields come from a checked immutable batch. The shader separately
// validates this vertex, normal and material response before reaching here.
static inline bool point_strength_prepared(float intensity,float response,const float light[3],
                                          const float position[3],const float normal[3],float *strength) {
    float delta[3];
    for(int k=0;k<3;++k){delta[k]=light[k]-position[k];if(!isfinite(delta[k]))return false;}
    return point_strength_delta(intensity,response,delta,normal,strength,NULL,NULL);
}

bool lights_flicker_decode(const uint8_t record[24],light_flicker_def_t *definition) {
    if (!record || !definition) return false;
    float fields[6];
    for (int i=0;i<6;++i) {
        const uint8_t *p=record+4*i;
        const uint32_t bits=(uint32_t)p[0]<<24|(uint32_t)p[1]<<16|p[2]<<8|p[3];
        if ((bits&0x7f800000u)==0x7f800000u) return false;
        memcpy(&fields[i],&bits,4);
    }
    if (fields[0]>fields[1] || fields[2]>fields[3] || fields[4]>fields[5]) return false;
    *definition=(light_flicker_def_t){fields[0],fields[1],fields[2],fields[3],fields[4],fields[5]};return true;
}

bool lights_flicker_step(const light_flicker_def_t *definition,light_flicker_t *state,
                         uint32_t *random,float dt,float *value) {
    if (!definition || !state || !random || !value || !isfinite(dt) || dt<0 ||
        !isfinite(state->value) || !isfinite(state->speed)) return false;
    const float fields[]={definition->low,definition->high,definition->speed_low,definition->speed_high,
                          definition->minor_low,definition->minor_high};
    for (unsigned i=0;i<6;++i) if (!isfinite(fields[i])) return false;
    if (definition->low>definition->high || definition->speed_low>definition->speed_high || definition->minor_low>definition->minor_high) return false;
    uint32_t seed=*random;seed=seed*1103515245u+12345u;const unsigned acceleration=seed>>16&32767u;
    const float unit=1.0f/32767.0f;
    light_flicker_t next=*state;
    next.speed+=(acceleration*6.0f*unit-3)*dt;
    if (!isfinite(next.speed)) return false;
    next.speed=fmaxf(definition->speed_low,fminf(definition->speed_high,next.speed));
    next.value+=next.speed*dt;
    if (!isfinite(next.value)) return false;
    if (next.value<definition->low) { next.value=definition->low;next.speed=fabsf(next.speed); }
    else if (next.value>definition->high) { next.value=definition->high;next.speed=-fabsf(next.speed); }
    seed=seed*1103515245u+12345u;const unsigned minor=seed>>16&32767u;
    const float result=minor*(definition->minor_high-definition->minor_low)*unit+definition->minor_low+next.value;
    if (!isfinite(result)) return false;
    *state=next;*random=seed;*value=result;return true;
}

static bool directional_strength_prepared(const light_point_t *light,float response,
                                          const float position[3],const float normal[3],float *strength,light_beam_t *cached_beam) {
    const float delta[3]={light->position[0]-position[0],light->position[1]-position[1],light->position[2]-position[2]};
    float base;
    double beam;
    if (cached_beam && cached_beam->beam!=0) {
        const float facing=normal[2]*delta[2]+normal[0]*delta[0]+normal[1]*delta[1];
        if (!isfinite(facing)) return false;
        if (facing<=0 || light->intensity==0 || response==0) { *strength=0;return true; }
        base=response*light->intensity*facing*cached_beam->inverse;
        if (!isfinite(base)) return false;
        beam=cached_beam->beam;
    } else {
        float quantized,inverse;
        if (!point_strength_delta(light->intensity,response,delta,normal,&base,&quantized,&inverse)) return false;
        if (base==0) { *strength=0;return true; }
        beam=-((double)delta[2]*light->direction[2]+(double)delta[0]*light->direction[0]+
               (double)delta[1]*light->direction[1])/sqrt((double)quantized);
        if (!isfinite(beam)) return false;
        if (cached_beam) *cached_beam=(light_beam_t){beam>0 ? beam : -1,inverse};
    }
    if(beam<=0){*strength=0;return true;}
    double value=base;for(unsigned i=0;i<12;++i)value*=beam;
    if(!isfinite(value) || fabs(value)>FLT_MAX)return false;
    *strength=(float)value;return true;
}

bool lights_source_strength(const light_point_t *light,float response,const float position[3],const float normal[3],float *strength) {
    if (!light || !strength) return false;
    if (light->kind==LIGHT_POINT)
        return lights_point_strength(light->intensity,response,light->position,position,normal,strength);
    if(light->kind==LIGHT_DIRECTIONAL){
        if (!position || !normal || !isfinite(response) || !isfinite(light->intensity) || light->intensity<0) return false;
        for(unsigned k=0;k<3;++k)
            if(!isfinite(light->direction[k]) || !isfinite(light->position[k]) ||
               !isfinite(position[k]) || !isfinite(normal[k])) return false;
        return directional_strength_prepared(light,response,position,normal,strength,NULL);
    }
    if ((light->kind!=LIGHT_PLANAR && light->kind!=LIGHT_PLANAR_FILL && light->kind!=LIGHT_INFINITE_DIRECTIONAL) ||
        !position || !normal || !isfinite(response) || !isfinite(light->intensity) || light->intensity<0) return false;
    for (int k=0;k<3;++k) if (!isfinite(light->position[k]) || !isfinite(light->direction[k]) ||
        !isfinite(position[k]) || !isfinite(normal[k])) return false;
    const float facing=-(normal[2]*light->direction[2]+normal[0]*light->direction[0]+normal[1]*light->direction[1]);
    if (!isfinite(facing)) return false;
    if (response==0 || light->intensity==0 || (light->kind!=LIGHT_PLANAR_FILL && facing<=0)) { *strength=0;return true; }
    float value;
    if (light->kind==LIGHT_INFINITE_DIRECTIONAL) value=response*light->intensity*facing;
    else {
        const float delta[3]={light->position[0]-position[0],light->position[1]-position[1],light->position[2]-position[2]};
        const float distance=fabsf(delta[2]*light->direction[2]+delta[0]*light->direction[0]+delta[1]*light->direction[1]);
        if (!isfinite(distance)) return false;
        uint32_t bits;memcpy(&bits,&distance,4);bits&=0xfffff800u;
        float quantized;memcpy(&quantized,&bits,4);if (quantized<=0) return false;
        value=light->kind==LIGHT_PLANAR ? facing*response*light->intensity*(1/quantized) : response*light->intensity*(1/quantized);
    }
    if (!isfinite(value)) return false;
    *strength=value;return true;
}

bool lights_order_init(light_order_t *order,uint16_t *storage,unsigned capacity) {
    if (!order || !storage || !capacity || capacity>LIGHT_MAX_ORDER) return false;
    *order=(light_order_t){storage,capacity,0};return true;
}
bool lights_order_valid(const light_order_t *order) {
    if (!order || !order->ids || !order->capacity || order->capacity>LIGHT_MAX_ORDER || order->count>order->capacity) return false;
    uint32_t seen[LIGHT_MAX_ORDER/32]={0};
    for (unsigned i=0;i<order->count;++i) {
        const unsigned id=order->ids[i];
        if (id>=order->capacity || (seen[id/32]>>(id%32)&1)) return false;
        seen[id/32]|=1u<<(id%32);
    }
    return true;
}
bool lights_order_set(light_order_t *order,unsigned id,bool active) {
    if (!lights_order_valid(order) || id>=order->capacity) return false;
    unsigned index=0;while (index<order->count && order->ids[index]!=id) ++index;
    if (active) {
        if (index<order->count) return true;
        if (order->count==order->capacity) return false;
        order->ids[order->count++]=(uint16_t)id;
    } else if (index<order->count) {
        memmove(order->ids+index,order->ids+index+1,(order->count-index-1)*sizeof *order->ids);--order->count;
    }
    return true;
}

static bool valid_source(const light_point_t *light) {
    if (!light || light->kind>4 || !isfinite(light->intensity)) return false;
    for (int k=0;k<3;++k) if (!isfinite(light->position[k]) || !isfinite(light->direction[k])) return false;
    return true;
}
bool lights_select(const light_point_t *default_light,const light_candidate_t *candidates,unsigned count,
                   int room,light_point_t output[LIGHT_MAX_RENDER],unsigned *selected) {
    if (!output || !selected || room < -1 || room>=64 || (count && !candidates) || !valid_source(default_light)) return false;
    for (unsigned i=0;i<count;++i)
        if (!valid_source(&candidates[i].light) || candidates[i].home<0 || candidates[i].home>=64) return false;
    light_point_t result[LIGHT_MAX_RENDER];unsigned used=0;
    if (default_light->intensity>.0001f) result[used++]=*default_light;
    for (unsigned i=0;i<count && used<LIGHT_MAX_RENDER;++i) {
        const light_candidate_t *candidate=&candidates[i];
        if (!candidate->active || candidate->light.intensity<=.0001f) continue;
        const bool affects=room<0 || (candidate->override_rooms ? (candidate->affected>>room&1)!=0 : candidate->home==room);
        if (affects) result[used++]=candidate->light;
    }
    memcpy(output,result,used*sizeof *output);*selected=used;return true;
}

bool lights_batch_prepare(light_batch_t *batch,const light_point_t *points,unsigned count) {
    if(!batch || count>LIGHT_MAX_RENDER || (count && !points))return false;
    for(unsigned i=0;i<count;++i)
        if(!valid_source(points+i) || points[i].intensity<0)return false;
    *batch=(light_batch_t){.points=points,.count=count};return true;
}

bool lights_material_decode(const uint8_t record[32],light_material_t *material) {
    if (!record || !material) return false;
    float fields[8];
    for (int i=0;i<8;++i) {
        const uint8_t *p=record+4*i;
        const uint32_t bits=(uint32_t)p[0]<<24|(uint32_t)p[1]<<16|(uint32_t)p[2]<<8|p[3];
        if ((bits&0x7f800000u)==0x7f800000u) return false;
        memcpy(&fields[i],&bits,4);
    }
    const float length=fields[0]*fields[0]+fields[1]*fields[1]+fields[2]*fields[2];
    if (!isfinite(length) || fabsf(length-1)>0.001f) return false;
    for (int i=3;i<6;++i) if (fields[i]<0) return false;
    light_material_t result;
    memcpy(result.normal,fields,12);memcpy(result.albedo,fields+3,12);
    result.ambient=fields[6];result.response=fields[7];*material=result;return true;
}
static inline bool shade_channel(float value,uint32_t *channel){
    if(!isfinite(value))return false;
    if(value<0)value=0;else if(value>1)value=1;
    // The product is rounded to f32 first, as in the previous lroundf call.
    // Adding the half in double avoids rounding a value just below a tie up.
    *channel=(uint32_t)((double)(value*255.0f)+.5);
    return true;
}
static bool shade_rgb(const float albedo[3],float brightness,uint32_t *rgb) {
    if (!isfinite(brightness)) return false;
    uint32_t first;
    if(!shade_channel(albedo[0]*brightness,&first))return false;
    uint32_t result=first;
    for(int k=1;k<3;++k){
        uint32_t channel=first;
        if(albedo[k]!=albedo[0] && !shade_channel(albedo[k]*brightness,&channel))return false;
        result=result<<8|channel;
    }
    *rgb=result;
    return true;
}
static bool shade_rgba(const light_material_t *material,const float position[3],const float normal[3],
                       const light_point_t *points,unsigned count,uint8_t alpha,uint32_t *rgba,bool palette,
                       float *cached,unsigned cache_slots,unsigned changed,bool source_prepared,bool vertex_prepared,const light_batch_t *batch) {
    if (!vertex_prepared) {
        if (!material || !position || !normal || !rgba || count>LIGHT_MAX_RENDER || (count && !points) ||
            !isfinite(material->ambient) || !isfinite(material->response)) return false;
        for (int k=0;k<3;++k) if (!isfinite(position[k]) || !isfinite(normal[k]) ||
            !isfinite(material->albedo[k]) || material->albedo[k]<0) return false;
    }
    float brightness=0,prepared[LIGHT_MAX_RENDER];
    for (unsigned i=0;i<count;++i) {
        float contribution;
        if (i>=cache_slots || (changed&(1u<<i))) {
            const bool good=source_prepared && points[i].kind==LIGHT_POINT ?
                point_strength_prepared(points[i].intensity,material->response,points[i].position,position,normal,&contribution) :
                source_prepared && points[i].kind==LIGHT_DIRECTIONAL ?
                directional_strength_prepared(&points[i],material->response,position,normal,&contribution,
                                              batch && batch->beam_slot==i ? batch->beam : NULL) :
                lights_source_strength(&points[i],material->response,position,normal,&contribution);
            if(!good)return false;
        } else {
            contribution=cached[i];
            if (!vertex_prepared && !isfinite(contribution)) return false;
        }
        if(i<cache_slots) {
            if(vertex_prepared) cached[i]=contribution;
            else prepared[i]=contribution;
        }
        // Keep the original order and f32 additions, including signed responses.
        brightness+=contribution;
    }
    uint32_t result;
    if(palette){
        // The native light grid stores the rounded coordinate in a u16. Keep
        // its wrap for signed authored responses before selecting a palette row.
        double encoded=((double)brightness+material->ambient)*-65024.0+65280.0;
        if(!isfinite(encoded))return false;
        if(encoded<256)encoded=256;
        if(encoded>(double)INT32_MAX+1)return false;
        // Only the high byte is observed. Half-up and nearest-even can differ
        // by one at a tie, but every high-byte boundary is an even integer.
        const uint32_t rounded=(uint32_t)(encoded+.5);
        if(rounded>INT32_MAX)return false;
        const unsigned level=255-((rounded&65535u)>>8);
        // Round 256 * (0.17 + 0.83 * level / 255) to the nearest integer.
        // All 256 rows give the same scale as the original f32 darkest floor.
        const unsigned scale=(17u*256*255 + 83u*256*level + 100u*255/2)/(100u*255);
        if(material->albedo[0]==1 && material->albedo[1]==1 && material->albedo[2]==1){
            // Nearest integer to scale * 255 / 256, with the half rounded up.
            const unsigned channel=scale-(scale>128);
            result=channel*0x010101u;
        }else if(!shade_rgb(material->albedo,(float)scale/256,&result))return false;
    }else if(!shade_rgb(material->albedo,brightness+material->ambient,&result))return false;
    if(cached && !vertex_prepared)memcpy(cached,prepared,(count<cache_slots ? count : cache_slots)*sizeof *cached);
    *rgba=result<<8|alpha;return true;
}
bool lights_shade_rgba(const light_material_t *material,const float position[3],const float normal[3],
                       const light_point_t *points,unsigned count,uint8_t alpha,uint32_t *rgba) {
    return shade_rgba(material,position,normal,points,count,alpha,rgba,false,NULL,0,0,false,false,NULL);
}
bool lights_shade_palette_rgba(const light_material_t *material,const float position[3],const float normal[3],
                               const light_point_t *points,unsigned count,uint8_t alpha,uint32_t *rgba) {
    return shade_rgba(material,position,normal,points,count,alpha,rgba,true,NULL,0,0,false,false,NULL);
}

bool lights_shade_palette_cached_rgba(const light_material_t *material,const float position[3],const float normal[3],
                                      const light_point_t *points,unsigned count,uint8_t alpha,
                                      float cached[LIGHT_MAX_RENDER],unsigned changed,uint32_t *rgba) {
    if(!cached)return false;
    return shade_rgba(material,position,normal,points,count,alpha,rgba,true,cached,LIGHT_MAX_RENDER,changed,false,false,NULL);
}

bool lights_shade_palette_batch_cached_rgba(const light_material_t *material,const float position[3],const float normal[3],
                                            const light_batch_t *batch,uint8_t alpha,
                                            float cached[LIGHT_MAX_RENDER],unsigned changed,uint32_t *rgba) {
    return lights_shade_palette_batch_slots(material,position,normal,batch,alpha,cached,LIGHT_MAX_RENDER,changed,rgba);
}

bool lights_shade_palette_batch_slots(const light_material_t *material,const float position[3],const float normal[3],
                                     const light_batch_t *batch,uint8_t alpha,float *cached,unsigned slots,
                                     unsigned changed,uint32_t *rgba) {
    if (!batch || !cached || slots>LIGHT_MAX_RENDER) return false;
    return shade_rgba(material,position,normal,batch->points,batch->count,alpha,rgba,true,cached,slots,changed,true,false,NULL);
}

// The level prewarm validated this immutable vertex and material with the
// checked shader. The draw owner discards the room on any evaluation failure.
bool lights_shade_prewarmed_vertex(const light_material_t *material,const float position[3],const float normal[3],
                                   const light_batch_t *batch,uint8_t alpha,float *cached,unsigned slots,
                                   unsigned changed,uint32_t *rgba) {
    return shade_rgba(material,position,normal,batch->points,batch->count,alpha,rgba,true,cached,slots,changed,true,true,batch);
}

static unsigned color_half(const uint8_t *p){return (unsigned)p[0]<<8|p[1];}
static bool color_shape_valid(const light_color_program_t *program){
    if(!program || !program->count || program->count>LIGHT_MAX_COLOR_NODES || program->root!=program->count-1)return false;
    unsigned parents[LIGHT_MAX_COLOR_NODES]={0};
    for(unsigned i=0;i<program->count;++i){
        const light_color_node_t *node=&program->nodes[i];
        if(node->kind==LIGHT_COLOR_KEY){if(node->a!=0xffff || node->b!=0xffff || node->c!=0xffff)return false;}
        else if(node->kind==LIGHT_COLOR_HELD_KEY){
            if(node->a<=8 || node->a==0xffff || node->b!=0xffff || node->c!=0xffff)return false;
        }
        else if(node->kind==LIGHT_COLOR_CHANNEL){if(node->a>7 || node->b!=0xffff || node->c!=0xffff)return false;}
        else if(node->kind==LIGHT_COLOR_MULTIPLY){
            if(node->a>=i || node->b>=i || node->a==node->b || node->c!=0xffff)return false;
            ++parents[node->a];++parents[node->b];
        } else return false;
    }
    for(unsigned i=0;i<program->count;++i)if(parents[i]!=(i==program->root ? 0u:1u))return false;
    return true;
}
bool lights_color_decode(const uint8_t *data,unsigned size,light_color_program_t *program){
    if(!data || !program || size<16)return false;
    const bool positioned=!memcmp(data,"MR64CP02",8);
    if(!positioned && memcmp(data,"MR64CP01",8))return false;
    light_color_program_t result={.count=color_half(data+8),.root=color_half(data+10)};
    if(!result.count || result.count>LIGHT_MAX_COLOR_NODES || size!=16+(positioned ? 116 : 112)*result.count)return false;
    for(unsigned i=12;i<16;++i)if(data[i])return false;
    for(unsigned i=0;i<result.count;++i){
        const uint8_t *record=data+16+112*i;light_color_node_t *node=&result.nodes[i];
        node->kind=(uint16_t)color_half(record);node->a=(uint16_t)color_half(record+2);
        node->b=(uint16_t)color_half(record+4);node->c=(uint16_t)color_half(record+6);
        if(node->kind==LIGHT_COLOR_KEY || node->kind==LIGHT_COLOR_HELD_KEY){if(!lights_keys_decode(record+8,&node->data.keys))return false;}
        else if(node->kind==LIGHT_COLOR_CHANNEL){
            if(node->a>7)return false;
            for(unsigned k=0;k<3;++k){
                if(node->a>>k&1){if(!lights_flicker_decode(record+8+24*k,&node->data.channels[k]))return false;}
                else for(unsigned j=0;j<24;++j)if(record[8+24*k+j])return false;
            }
            for(unsigned j=80;j<112;++j)if(record[j])return false;
        } else if(node->kind==LIGHT_COLOR_MULTIPLY){for(unsigned j=8;j<112;++j)if(record[j])return false;}
        else return false;
        if(positioned) {
            const uint8_t *clock=data+16+112*result.count+4*i;
            const uint32_t bits=(uint32_t)color_half(clock)<<16 | color_half(clock+2);
            memcpy(&node->initial_clock,&bits,sizeof bits);
            if(!isfinite(node->initial_clock) || node->initial_clock<0)return false;
            if(node->initial_clock!=0 && ((node->kind!=LIGHT_COLOR_KEY && node->kind!=LIGHT_COLOR_HELD_KEY) ||
                                         node->initial_clock>=node->data.keys.period))return false;
        }
    }
    if(!color_shape_valid(&result))return false;
    *program=result;return true;
}
void lights_color_reset(light_color_state_t *state){
    if(!state)return;
    memset(state,0,sizeof *state);
    for(unsigned i=0;i<LIGHT_MAX_COLOR_NODES;++i)for(unsigned k=0;k<3;++k){state->nodes[i].color[k]=1;state->nodes[i].channels[k].value=1;}
}
bool lights_color_step(const light_color_program_t *program,light_color_state_t *state,uint32_t *random,float dt,float color[3]){
    if(!state || !random || !color || !isfinite(dt) || dt<0 || !color_shape_valid(program))return false;
    light_color_state_t next=*state;uint32_t seed=*random;
    for(unsigned i=0;i<program->count;++i){
        const light_color_node_t *node=&program->nodes[i];light_color_state_node_t *value=&next.nodes[i];
        if(node->kind==LIGHT_COLOR_KEY || node->kind==LIGHT_COLOR_HELD_KEY){
            unsigned intervals=node->kind==LIGHT_COLOR_KEY ? node->data.keys.count : node->a;
            if(!key_intervals_step(&node->data.keys,intervals,&value->clock,dt,value->color))return false;
        }
        else if(node->kind==LIGHT_COLOR_CHANNEL){
            for(unsigned k=0;k<3;++k){
                if(node->a>>k&1){if(!lights_flicker_step(&node->data.channels[k],&value->channels[k],&seed,dt,&value->color[k]))return false;}
                else value->color[k]=1;
            }
        } else {
            for(unsigned k=0;k<3;++k){
                value->color[k]=next.nodes[node->a].color[k]*next.nodes[node->b].color[k];
                if(!isfinite(value->color[k]))return false;
            }
        }
    }
    *state=next;*random=seed;memcpy(color,next.nodes[program->root].color,3*sizeof(float));return true;
}
