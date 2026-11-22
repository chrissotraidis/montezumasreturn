// Private diagnostic registry view: source event/body/parent/room/enabled fields,
// without actions or admission of the unsupported full gameplay profile.
#include "../scene_light_frames.h"
typedef struct {
    bodies_t bodies;
    events_t events;
    scene_light_frames_t frames;
} light_frame_fixture_t;
static unsigned fixture_half(const uint8_t *p){return (unsigned)p[0]<<8|p[1];}
static bool light_frame_fixture(scene_lights_t *scene,light_frame_fixture_t *fixture){
    int object_size,registry_size;
    uint8_t *objects=asset_load("rom:/objects.bin",&object_size);
    uint8_t *registry=asset_load("rom:/event-frames.bin",&registry_size);
    if(!objects || !registry || registry_size<16 || memcmp(registry,"MR64EF01",8) ||
       fixture_half(registry+8)!=scene->events || registry_size!=16+8*(int)scene->events)return false;
    for(unsigned i=10;i<16;++i)if(registry[i])return false;
    *fixture=(light_frame_fixture_t){0};
    if(!bodies_init(&fixture->bodies,objects,object_size,(int)scene->rooms))return false;
    event_object_t *events=calloc(scene->events,sizeof *events);
    bool *enabled=calloc(scene->events,sizeof *enabled);
    if(!events || !enabled)return false;
    for(unsigned i=0;i<scene->events;++i){
        const uint8_t *r=registry+16+8*i;
        events[i]=(event_object_t){.instance=(int16_t)fixture_half(r),.parent=(int16_t)fixture_half(r+2),
            .room=(int16_t)fixture_half(r+4),.flags=(uint8_t)fixture_half(r+6)};
        if(fixture_half(r+6)&~(EV_ENABLED|EV_TEMPLATE))return false;
        enabled[i]=(events[i].flags&EV_ENABLED)!=0;
    }
    fixture->events=(events_t){.objects=events,.object_count=(int)scene->events,.enabled=enabled,.bodies=&fixture->bodies};
    return scene_lights_bind_bodies(scene,&fixture->frames,&fixture->events);
}
