#ifndef MONTEZUMA_NATIVE_ADAPTERS_H
#define MONTEZUMA_NATIVE_ADAPTERS_H
#include "watcom.h"
#ifdef __cplusplus
extern "C" {
#endif
void montezuma_trace_gameplay_tick(X86 *c);
#ifdef __cplusplus
}
#endif
#define FN_00443cbc montezuma_trace_gameplay_tick
#endif
