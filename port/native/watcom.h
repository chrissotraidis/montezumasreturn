#ifndef MONTEZUMA_WATCOM_H
#define MONTEZUMA_WATCOM_H
#include "x86.h"
#ifdef __cplusplus
extern "C" {
#endif
void montezuma_watcom_decimal_table(X86 *c);
void montezuma_watcom_longjmp(X86 *c);
#ifdef __cplusplus
}
#endif
#define FN_004c8875 montezuma_watcom_longjmp
#define FN_004cda07 montezuma_watcom_decimal_table
#endif
