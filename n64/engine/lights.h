// Portable authored light-color controllers; scene/renderer bindings are
// separate from these clocks. No original game data is embedded here.
#pragma once
#include <stdbool.h>
#include <stdint.h>
#define LIGHT_MAX_KEYS 8

typedef struct {
    float period;
    unsigned count;
    float colors[LIGHT_MAX_KEYS][3];
} light_keys_t;

// Big-endian count u32, period f32, eight RGB f32 keys; unused keys zero.
bool lights_keys_decode(const uint8_t record[104],light_keys_t *keys);

// Each key has an equal interval, including the last-to-first interval.
// The caller freezes hidden lights by not advancing their clocks. Invalid
// definitions/state leave both the clock and output unchanged.
bool lights_key_step(const light_keys_t *keys,float *clock,float dt,float color[3]);

// Unclamped point-light contribution. material_response is the surface's
// diffuse coefficient multiplied by 0.05 during conversion. Normals and
// positions share one orthonormal coordinate frame. The reciprocal follows
// the source renderer's 12-bit mantissa distance precision without its tables.
bool lights_point_strength(float intensity,float material_response,const float light[3],
                           const float position[3],const float normal[3],float *strength);

typedef struct { float low,high,speed_low,speed_high,minor_low,minor_high; } light_flicker_def_t;
typedef struct { float value,speed; } light_flicker_t;
bool lights_flicker_decode(const uint8_t record[24],light_flicker_def_t *definition);
// Two draws from the caller's shared random stream per active update. Hidden
// controllers freeze by not calling this function. Invalid input is atomic.
bool lights_flicker_step(const light_flicker_def_t *definition,light_flicker_t *state,
                         uint32_t *random,float dt,float *value);

#define LIGHT_MAX_COLOR_NODES 8
enum { LIGHT_COLOR_KEY=1,LIGHT_COLOR_CHANNEL=2,LIGHT_COLOR_MULTIPLY=3,LIGHT_COLOR_HELD_KEY=4 };
typedef struct {
    uint16_t kind,a,b,c;
    float initial_clock;
    union { light_keys_t keys;light_flicker_def_t channels[3]; } data;
} light_color_node_t;
typedef struct { unsigned count,root;light_color_node_t nodes[LIGHT_MAX_COLOR_NODES]; } light_color_program_t;
typedef struct { float clock,color[3];light_flicker_t channels[3]; } light_color_state_node_t;
typedef struct { light_color_state_node_t nodes[LIGHT_MAX_COLOR_NODES]; } light_color_state_t;
bool lights_color_decode(const uint8_t *data,unsigned size,light_color_program_t *program);
void lights_color_reset(light_color_state_t *state);
// Postorder preserves native LHS-before-RHS and R/G/B random-draw order.
// Caller freezes inactive programs by not stepping. Invalid input is atomic.
bool lights_color_step(const light_color_program_t *program,light_color_state_t *state,
                       uint32_t *random,float dt,float color[3]);

#define LIGHT_MAX_RENDER 8
typedef struct { float normal[3],albedo[3],ambient,response; } light_material_t;
// Finite directional lights use a narrow beam over point-light falloff.
enum { LIGHT_POINT=0, LIGHT_DIRECTIONAL=1, LIGHT_PLANAR=2, LIGHT_PLANAR_FILL=3, LIGHT_INFINITE_DIRECTIONAL=4 };
// Legacy point initializers leave kind zero. Direction uses the same frame as
// geometry; the scene normalizes authored directions when constructing lights.
typedef struct { float position[3],intensity,direction[3];uint32_t kind; } light_point_t;
// A checked borrow of selected source fields. Keep the array immutable and
// alive through every shader call; prepare again after any source change.
typedef struct { double beam; float inverse; } light_beam_t;
typedef struct {
    const light_point_t *points;
    unsigned count, beam_slot;
    light_beam_t *beam; // Zero means empty. A negative value caches a beam outside the light cone.
} light_batch_t;
// Invalid input preserves the previous batch. No allocation or GPU references.
bool lights_batch_prepare(light_batch_t *batch,const light_point_t *points,unsigned count);
// Finite scalar contributions; zero-distance planar singularities reject.
bool lights_source_strength(const light_point_t *light,float material_response,
                            const float position[3],const float normal[3],float *strength);
#define LIGHT_MAX_ORDER 2048
// Stable scene IDs in oldest-active-first order, including static and pooled
// lights. Storage belongs to the scene and is allocated only at scene setup.
typedef struct { uint16_t *ids;unsigned capacity,count; } light_order_t;
bool lights_order_init(light_order_t *order,uint16_t *storage,unsigned capacity);
bool lights_order_valid(const light_order_t *order);
// Repeated desired state is idempotent; reactivation appends after survivors.
bool lights_order_set(light_order_t *order,unsigned id,bool active);

typedef struct {
    light_point_t light;
    uint64_t affected;
    int home;
    // Resolved native override; an empty authored list falls back to home.
    bool override_rooms,active;
} light_candidate_t;
// Candidates are already in activation-list order. Default comes first;
// only positive intensities strictly above 0.0001 consume the eight slots.
// room -1 means the native null-room query (all active candidates).
// Validates all input before replacing output/count, including omitted entries.
bool lights_select(const light_point_t *default_light,const light_candidate_t *candidates,unsigned count,
                   int room,light_point_t output[LIGHT_MAX_RENDER],unsigned *selected);
// Big-endian 32-byte material, independent of compiler padding/endianness.
bool lights_material_decode(const uint8_t record[32],light_material_t *material);
bool lights_shade_rgba(const light_material_t *material,const float position[3],const float normal[3],
                       const light_point_t *points,unsigned count,uint8_t alpha,uint32_t *rgba);
// Native cached room shading uses a quantized palette coordinate and a 17%
// darkest-color floor. RGB output approximates its final nearest-palette step.
// The linear component shader above keeps its existing contract.
bool lights_shade_palette_rgba(const light_material_t *material,const float position[3],const float normal[3],
                               const light_point_t *points,unsigned count,uint8_t alpha,uint32_t *rgba);

// Each clear bit reuses a previously successful contribution at that slot.
// Caller must keep the entire source, material, position and normal identical;
// new/replaced slots require a set bit. Invalid calls preserve cache and output.
bool lights_shade_palette_cached_rgba(const light_material_t *material,const float position[3],const float normal[3],
                                      const light_point_t *points,unsigned count,uint8_t alpha,
                                      float cached[LIGHT_MAX_RENDER],unsigned changed,uint32_t *rgba);

// Same scalar/vertex validation and atomic cache/output contract, using a batch
// initialized by lights_batch_prepare. Point source checks occur once per batch.
// Evaluate every selected source; keep only the first slots for the next draw.
bool lights_shade_palette_batch_slots(const light_material_t *material,const float position[3],const float normal[3],
                                     const light_batch_t *batch,uint8_t alpha,float *cached,unsigned slots,
                                     unsigned changed,uint32_t *rgba);
bool lights_shade_prewarmed_vertex(const light_material_t *material,const float position[3],const float normal[3],
                                     const light_batch_t *batch,uint8_t alpha,float *cached,unsigned slots,
                                     unsigned changed,uint32_t *rgba);
bool lights_shade_palette_batch_cached_rgba(const light_material_t *material,const float position[3],const float normal[3],
                                            const light_batch_t *batch,uint8_t alpha,
                                            float cached[LIGHT_MAX_RENDER],unsigned changed,uint32_t *rgba);
