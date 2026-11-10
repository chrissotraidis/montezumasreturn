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
void montezuma_observe_campaign_menu(X86 *c);
int montezuma_campaign_menu_active(void);
void montezuma_place_campaign_cursor(int x, int y);
void montezuma_queue_campaign_cursor(void);
int montezuma_waiting_for_campaign_cursor(void);
void montezuma_observe_menu_hit_test(X86 *c);
#define FN_004a5e88 montezuma_observe_name_prompt
#define FN_004a4950 montezuma_observe_campaign_menu
#define FN_0048cb14 montezuma_observe_menu_hit_test
#endif
#ifdef __cplusplus
}
#endif
#define FN_00443cbc montezuma_trace_gameplay_tick
#endif
