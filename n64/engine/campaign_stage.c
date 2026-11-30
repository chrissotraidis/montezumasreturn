// Stage retirement for the multi-level cartridge. Graphics, fonts, controller
// input and the mounted DragonFS live for the entire application.
#include "campaign_stage.h"
#include <stdlib.h>

static void close_level(level_t *l) {
    world_t *w=&l->world;
    residency_destroy(&l->room_stream.cache);
    for (int i=0;i<w->room_count;++i) {
        if (l->room_light_cache) free(l->room_light_cache[i].beam_positions);
        if (l->blocks[i]) rspq_block_free(l->blocks[i]);
        world_drop_room_grid(w,i);
    }
    for (int i=0;i<w->texture_count;++i)
        if (l->sprites[i]) sprite_free(l->sprites[i]);
    free(l->sprites); free(l->sprite_sizes); free(l->sprite_used); free(l->sprite_keep);
    free(l->blocks); free(l->matrix_ready);
    free_uncached(l->matrices); free_uncached(l->draw_matrices); free_uncached(l->light_vertices);
    free(l->light_materials); free(l->room_light_cache); free(l->room_light_colors);
    free(l->room_light_frames); free(l->room_light_contributions);
    free(w->grids); free(w->stamps); free(w->surface_damage);
    free((void *)w->portals); free(w->data);
}

static void close_objects(objects_t *o) {
    bodies_t *b=o->bodies;
    objects_invalidate(o);
    residency_destroy(&o->model_stream.cache);
    residency_destroy(&o->animation_stream.cache);
    for (int i=0;i<b->count;++i) {
        free(b->list[i].query_indices);
        if (o->matrices[i]) free_uncached(o->matrices[i]);
    }
    for (int m=0;m<b->model_count;++m) {
        free(b->model_boxes[m]);
        free((void *)b->nodes[m]);
    }
    free(b->nodes); free(b->model_boxes); free(b->list); free(b->moving);
    free(b->room_first); free(b->by_room); free(b);
    free(o->draw_next); free(o->draw_actor_rooms);
    free(o->data); free(o->sprite_instances); free(o->drawable_models); free(o->matrices); free(o->blocks);
    free(o->geometry_blocks); free(o->matrix_cache); free(o->resident_actor_rooms); free(o->resident_body_models);
    free(o->poses.actor_angles); free(o->poses.actor_of); free_uncached(o->particle_matrices);
    animations_t *a=&o->animations;
    free((void *)a->data); free((void *)a->program); free(a->binding_of);
    free(a->states); free(a->pose_cache); free(a->program_of);
}

void campaign_stage_close(level_t *level, objects_t *objects, events_t *e,
                          actors_t *a, factories_t *f, particles_t *p,
                          scene_lights_t *lights, stage_assets_t *assets) {
    rspq_wait();
    effects_stage_close();
    music_stage_close();
    close_level(level);
    close_objects(objects);
    scene_lights_free(lights);
    free(p->defs); free(p->emitters); free(p->list); free(p->query_cache);
    free(f->list);
    free(e->enabled); free(e->inside); free(e->counter); free(e->damage_objects);
    free(e->throw_controllers); free(e->water_objects); free(e->light_messages); free(e->bumpers); free(e->forces);
    free(e->inventory_names); free(e->inventory_counts); free(e->inventory_pickup); free(e->inventory_gate);
    free(a->list); free(a->taken); free(a->owned_ropes); free(a->combat);
    free(assets->events); free(assets->actors); free(assets->clips); free(assets->gameplay);
}
