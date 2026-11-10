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
#define FN_004a5e88 montezuma_observe_name_prompt
#endif
#ifdef __cplusplus
}
#endif
#define FN_00443cbc montezuma_trace_gameplay_tick
#endif
