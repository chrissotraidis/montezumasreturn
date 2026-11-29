#pragma once
#include <stdbool.h>
enum {JOYPAD_PORT_1, JOYPAD_ACCESSORY_TYPE_CONTROLLER_PAK};
typedef struct {struct {int used,total;} pages,notes;} cpakfs_stats_t;
bool joypad_is_connected(int);
int joypad_get_accessory_type(int);
int cpakfs_mount(int,const char *);
int cpakfs_unmount(int);
int cpakfs_get_stats(int,cpakfs_stats_t *);
#define debugf(...) ((void)0)
