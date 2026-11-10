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
#if defined(TARGET_OS_IOS) && TARGET_OS_IOS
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
#define FN_004a5e88 montezuma_observe_name_prompt
#define FN_0048a0e0 montezuma_observe_retail_menu
#define FN_004a6f10 montezuma_observe_menu_dispatch
#define FN_0048bdc0 montezuma_observe_menu_dialog
#define FN_0048cb14 montezuma_observe_menu_hit_test
#define FN_004bb6c0 montezuma_observe_dialog_cursor
#endif
#ifdef __cplusplus
}
#endif
#define FN_00443cbc montezuma_trace_gameplay_tick
#endif
