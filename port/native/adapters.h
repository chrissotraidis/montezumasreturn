#ifndef MONTEZUMA_NATIVE_ADAPTERS_H
#define MONTEZUMA_NATIVE_ADAPTERS_H
#include "watcom.h"
#ifdef __APPLE__
#include <TargetConditionals.h>
#endif
#ifdef __cplusplus
extern "C" {
#endif
void montezuma_trace_gameplay_tick(X86 *c);
void montezuma_observe_physics_init(X86 *c);
void montezuma_observe_object_message(X86 *c);
void montezuma_observe_physics_sweep(X86 *c);
void montezuma_observe_body_scale_linear(X86 *c);
void montezuma_observe_body_scale_pulse(X86 *c);
void montezuma_observe_level_step(X86 *c);
int montezuma_playing(void);
void montezuma_mouse_look(double dx, double dy);
void montezuma_clear_mouse_look(void);
void montezuma_turn_command(X86 *c);
void montezuma_mouse_pitch_enabled(X86 *c);
void montezuma_mouse_pitch(X86 *c);
void montezuma_observe_name_prompt(X86 *c);
int montezuma_name_prompt_active(void);
void montezuma_observe_retail_menu(X86 *c);
void montezuma_observe_menu_dispatch(X86 *c);
void montezuma_observe_menu_dialog(X86 *c);
void montezuma_observe_menu_hit_test(X86 *c);
void montezuma_observe_dialog_cursor(X86 *c);
int montezuma_retail_menu_active(void);
void montezuma_place_menu_cursor(int x, int y);
void montezuma_queue_menu_cursor(void);
int montezuma_waiting_for_menu_cursor(void);
int montezuma_menu_cursor_on_item(void);
void montezuma_nudge_menu_cursor(double fx, double fy);
void montezuma_observe_save(X86 *c);
unsigned montezuma_save_count(void);
#if defined(__APPLE__) && TARGET_OS_OSX
void montezuma_title_skip_on_close(X86 *c);
#define FN_004a6f30 montezuma_title_skip_on_close
#endif
#define FN_004a5e88 montezuma_observe_name_prompt
#define FN_0048a0e0 montezuma_observe_retail_menu
#define FN_004a6f10 montezuma_observe_menu_dispatch
#define FN_0048bdc0 montezuma_observe_menu_dialog
#define FN_0048cb14 montezuma_observe_menu_hit_test
#define FN_004bb6c0 montezuma_observe_dialog_cursor
#define FN_004a5958 montezuma_observe_save
#ifdef __cplusplus
}
#endif
#define FN_00443cbc montezuma_trace_gameplay_tick
#define FN_00462848 montezuma_observe_object_message
#define FN_0044dd78 montezuma_observe_physics_init
#define FN_0044f3b4 montezuma_observe_physics_sweep
#define FN_0044a00c montezuma_observe_body_scale_linear
#define FN_00449fac montezuma_observe_body_scale_pulse
#define FN_004442a8 montezuma_observe_level_step
#define FN_00456a00 montezuma_turn_command
#define FN_004baad4 montezuma_mouse_pitch_enabled
#define FN_004ba9d4 montezuma_mouse_pitch
#endif
