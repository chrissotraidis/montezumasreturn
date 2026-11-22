// Synthetic controller invariants, independent of native/retail evidence.
#include "../engine/lights.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
static int failures;
#define CHECK(x) do { if (!(x)) { ++failures;printf("FAIL light keys line=%d\n",__LINE__); } } while(0)
static void real(uint8_t *p,float value) {
    uint32_t bits;memcpy(&bits,&value,4);for(int i=0;i<4;++i)p[i]=(uint8_t)(bits>>(24-8*i));
}
int main(void) {
    light_keys_t keys={.period=2,.count=4,.colors={{1,0,0},{0,1,0},{0,0,1},{1,1,1}}};
    float clock=0,color[3]={0};
    CHECK(lights_key_step(&keys,&clock,.25f,color));
    CHECK(clock==.25f && color[0]==.5f && color[1]==.5f && color[2]==0);
    clock=1.75f;CHECK(lights_key_step(&keys,&clock,0,color));
    CHECK(color[0]==1 && color[1]==.5f && color[2]==.5f); // last-to-first
    CHECK(lights_key_step(&keys,&clock,4.5f,color) && clock==.25f);
    CHECK(color[0]==.5f && color[1]==.5f && color[2]==0);
    const float saved_clock=clock;float saved_color[3];memcpy(saved_color,color,sizeof color);
    for(int failure=0;failure<5;++failure) {
        light_keys_t bad=keys;float dt=.016f;
        if(failure==0)bad.period=0;
        if(failure==1)bad.count=LIGHT_MAX_KEYS+1;
        if(failure==2)bad.colors[2][1]=NAN;
        if(failure==3)bad.colors[2][1]=-1;
        if(failure==4)dt=-1;
        CHECK(!lights_key_step(&bad,&clock,dt,color));
        CHECK(clock==saved_clock && !memcmp(color,saved_color,sizeof color));
    }
    keys.count=1;keys.period=.01f;clock=0;
    CHECK(lights_key_step(&keys,&clock,.1f,color));
    CHECK(color[0]==1 && color[1]==0 && color[2]==0);
    const float position[3]={0,0,0},normal[3]={0,0,1};float light[3]={0,0,10},strength=-1;
    CHECK(lights_point_strength(100,.05f,light,position,normal,&strength) && fabsf(strength-.5f)<.000001f);
    light[2]=20;CHECK(lights_point_strength(100,.05f,light,position,normal,&strength) && fabsf(strength-.25f)<.000001f);
    light[2]=-20;CHECK(lights_point_strength(100,.05f,light,position,normal,&strength) && strength==0);
    light[2]=0;CHECK(lights_point_strength(100,.05f,light,position,normal,&strength) && strength==0);
    light[2]=NAN;strength=17;CHECK(!lights_point_strength(100,.05f,light,position,normal,&strength) && strength==17);
    uint8_t record[32]={0};real(record+8,1);real(record+12,1);real(record+16,.5f);real(record+20,.25f);
    real(record+24,.1f);real(record+28,.05f);light_material_t material;
    CHECK(lights_material_decode(record,&material));
    light_point_t point={.position={0,0,10},.intensity=100};uint32_t rgba=0;
    CHECK(lights_shade_rgba(&material,position,normal,&point,1,0xab,&rgba) && rgba==0x994d26ab);
    CHECK(lights_shade_rgba(&material,position,normal,NULL,0,0xab,&rgba) && rgba==0x1a0d06ab);
    light_material_t palette_material=material;palette_material.ambient=0;
    CHECK(lights_shade_palette_rgba(&palette_material,position,normal,NULL,0,0xab,&rgba) && rgba==0x2c160bab);
    palette_material.ambient=1;
    CHECK(lights_shade_palette_rgba(&palette_material,position,normal,NULL,0,0xab,&rgba) && rgba==0xfe7f40ab);
    palette_material.ambient=-1;
    CHECK(lights_shade_palette_rgba(&palette_material,position,normal,NULL,0,0xab,&rgba) && rgba==0x2d160bab);
    palette_material.ambient=-.5f;
    CHECK(lights_shade_palette_rgba(&palette_material,position,normal,NULL,0,0xab,&rgba) && rgba==0x964b26ab);
    palette_material.ambient=-1e30f;rgba=17;
    CHECK(!lights_shade_palette_rgba(&palette_material,position,normal,NULL,0,0xab,&rgba) && rgba==17);
    light_material_t gray=material;gray.ambient=1;
    for(unsigned k=0;k<3;++k)gray.albedo[k]=.5f;
    CHECK(lights_shade_rgba(&gray,position,normal,NULL,0,0xab,&rgba) && rgba==0x808080ab);
    for(unsigned k=0;k<3;++k)gray.albedo[k]=nextafterf(.5f/255,0);
    CHECK(lights_shade_rgba(&gray,position,normal,NULL,0,0xab,&rgba) && rgba==0x000000ab);
    for(unsigned k=0;k<3;++k)gray.albedo[k]=2;
    CHECK(lights_shade_rgba(&gray,position,normal,NULL,0,0xab,&rgba) && rgba==0xffffffab);
    palette_material.ambient=NAN;rgba=17;
    CHECK(!lights_shade_palette_rgba(&palette_material,position,normal,NULL,0,0xab,&rgba) && rgba==17);
    const light_point_t pair[2]={point,{.position={0,0,20},.intensity=100}};
    CHECK(lights_shade_rgba(&material,position,normal,pair,2,0xab,&rgba) && rgba==0xd96c36ab);
    point.intensity=NAN;rgba=17;
    CHECK(!lights_shade_rgba(&material,position,normal,&point,1,0xab,&rgba) && rgba==17);
    CHECK(!lights_shade_rgba(&material,position,normal,&point,9,0xab,&rgba) && rgba==17);
    const light_material_t saved=material;real(record+8,0);
    CHECK(!lights_material_decode(record,&material) && !memcmp(&saved,&material,sizeof saved));
    real(record+8,1);real(record+24,NAN);
    CHECK(!lights_material_decode(record,&material) && !memcmp(&saved,&material,sizeof saved));
    light_point_t source={.position={0,0,10},.intensity=100,.direction={0,0,1},.kind=LIGHT_PLANAR_FILL};
    CHECK(lights_source_strength(&source,.05f,position,normal,&strength) && strength==.5f);
    const float reversed[3]={0,0,-1};
    CHECK(lights_source_strength(&source,.05f,position,reversed,&strength) && strength==.5f);
    source.kind=LIGHT_PLANAR;
    CHECK(lights_source_strength(&source,.05f,position,normal,&strength) && strength==0);
    CHECK(lights_source_strength(&source,.05f,position,reversed,&strength) && strength==.5f);
    source.position[2]=-10;
    CHECK(lights_source_strength(&source,.05f,position,reversed,&strength) && strength==.5f);
    source.kind=LIGHT_INFINITE_DIRECTIONAL;
    CHECK(lights_source_strength(&source,.05f,position,reversed,&strength) && strength==5);
    source.position[2]=-1000;
    CHECK(lights_source_strength(&source,.05f,position,reversed,&strength) && strength==5);
    source.kind=LIGHT_PLANAR_FILL;source.position[2]=0;strength=17;
    CHECK(!lights_source_strength(&source,.05f,position,normal,&strength) && strength==17);
    source.kind=LIGHT_DIRECTIONAL;source.position[2]=10;source.direction[2]=-1;
    CHECK(lights_source_strength(&source,.05f,position,normal,&strength) && strength==.5f);
    CHECK(lights_source_strength(&source,-.05f,position,normal,&strength) && strength==-.5f);
    source.direction[2]=1;CHECK(lights_source_strength(&source,.05f,position,normal,&strength) && strength==0);
    light_material_t dark={.normal={0,0,1},.albedo={1,.5f,.25f},.ambient=-1,.response=.05f};
    CHECK(lights_shade_rgba(&dark,position,normal,&point,0,0xab,&rgba) && rgba==0xab);
    dark.ambient=.75f;dark.response=-.05f;point=(light_point_t){.position={0,0,10},.intensity=100};
    CHECK(lights_shade_rgba(&dark,position,normal,&point,1,0xab,&rgba) && rgba==0x402010ab);
    source.kind=LIGHT_INFINITE_DIRECTIONAL;source.direction[2]=NAN;strength=17;
    CHECK(!lights_source_strength(&source,.05f,position,normal,&strength) && strength==17);
    light_candidate_t candidates[12]={0};
    for(unsigned i=0;i<12;++i) {
        candidates[i].active=true;candidates[i].home=i&1;
        candidates[i].light=(light_point_t){.position={(float)(i+1),0,0},.intensity=1};
    }
    const light_point_t default_light={.intensity=1};light_point_t chosen[8];unsigned selected=99;
    CHECK(lights_select(&default_light,candidates,12,-1,chosen,&selected) && selected==8);
    for(unsigned i=0;i<8;++i)CHECK(chosen[i].position[0]==(float)i);
    candidates[0].active=false;candidates[1].light.intensity=-1;
    candidates[2].light.intensity=.0001f;candidates[3].light.intensity=0;
    candidates[4].override_rooms=true;candidates[4].affected=1ull<<1; // excludes home zero
    CHECK(lights_select(&default_light,candidates,12,0,chosen,&selected) && selected==4);
    CHECK(chosen[0].position[0]==0 && chosen[1].position[0]==7 && chosen[2].position[0]==9 && chosen[3].position[0]==11);
    CHECK(lights_select(&default_light,candidates,12,1,chosen,&selected) && selected==6);
    CHECK(chosen[1].position[0]==5 && chosen[2].position[0]==6 && chosen[5].position[0]==12);
    candidates[4].affected=0;
    CHECK(lights_select(&default_light,candidates,12,1,chosen,&selected) && selected==5);
    CHECK(lights_select(&default_light,candidates,12,-1,chosen,&selected) && selected==8 && chosen[1].position[0]==5);
    light_point_t saved_chosen[8];memcpy(saved_chosen,chosen,sizeof chosen);const unsigned saved_count=selected;
    candidates[11].light.intensity=NAN;
    CHECK(!lights_select(&default_light,candidates,12,-1,chosen,&selected));
    CHECK(selected==saved_count && !memcmp(chosen,saved_chosen,sizeof chosen));
    CHECK(!lights_select(&default_light,candidates,0,64,chosen,&selected));
    uint16_t order_ids[4];light_order_t order;
    CHECK(lights_order_init(&order,order_ids,4));
    CHECK(lights_order_set(&order,2,true) && lights_order_set(&order,0,true) && lights_order_set(&order,3,true));
    CHECK(order.count==3 && order.ids[0]==2 && order.ids[1]==0 && order.ids[2]==3);
    CHECK(lights_order_set(&order,0,true) && order.count==3 && order.ids[1]==0);
    CHECK(lights_order_set(&order,2,false) && lights_order_set(&order,2,true));
    CHECK(order.ids[0]==0 && order.ids[1]==3 && order.ids[2]==2);
    CHECK(lights_order_set(&order,1,true) && order.count==4);
    CHECK(!lights_order_set(&order,4,true) && order.count==4);
    order.ids[3]=0;CHECK(!lights_order_valid(&order));
    CHECK(!lights_order_set(&order,2,false) && order.count==4 && order.ids[2]==2);
    uint8_t flicker_record[24];const float flicker_fields[6]={.05f,1,-1,1,-.1f,.1f};
    for(int i=0;i<6;++i)real(flicker_record+4*i,flicker_fields[i]);
    light_flicker_def_t flicker;
    CHECK(lights_flicker_decode(flicker_record,&flicker));
    light_flicker_t flicker_state={1,0};uint32_t flicker_rng=1;float flicker_value=0;
    for(int i=0;i<1024;++i){
        uint32_t next_rng=flicker_rng*1103515245u+12345u;next_rng=next_rng*1103515245u+12345u;
        CHECK(lights_flicker_step(&flicker,&flicker_state,&flicker_rng,.016f,&flicker_value));
        CHECK(flicker_rng==next_rng && flicker_state.value>=flicker.low && flicker_state.value<=flicker.high);
        CHECK(flicker_state.speed>=-1 && flicker_state.speed<=1 && flicker_value>=-.051f && flicker_value<=1.101f);
    }
    const light_flicker_t saved_flicker=flicker_state;const uint32_t saved_rng=flicker_rng;const float saved_value=flicker_value;
    for(int failure=0;failure<4;++failure){
        light_flicker_def_t bad=flicker;float dt=.016f;
        if(failure==0)bad.low=2;
        if(failure==1)bad.minor_low=NAN;
        if(failure==2)dt=-1;
        if(failure==3)bad.speed_low=2;
        CHECK(!lights_flicker_step(&bad,&flicker_state,&flicker_rng,dt,&flicker_value));
        CHECK(!memcmp(&saved_flicker,&flicker_state,sizeof saved_flicker) && flicker_rng==saved_rng && flicker_value==saved_value);
    }
    real(flicker_record,NAN);const light_flicker_def_t saved_definition=flicker;
    CHECK(!lights_flicker_decode(flicker_record,&flicker) && !memcmp(&flicker,&saved_definition,sizeof flicker));
    flicker_state=(light_flicker_t){2,-1};flicker.low=0;flicker.high=0;
    CHECK(lights_flicker_step(&flicker,&flicker_state,&flicker_rng,0,&flicker_value) && flicker_state.value==0 && flicker_state.speed<0);
    puts(failures ? "FAIL light keys" : "ok light keys");return failures?1:0;
}
