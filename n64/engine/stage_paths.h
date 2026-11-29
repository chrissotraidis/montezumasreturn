#pragma once

// Standalone cartridges mount their stage at the DragonFS root. The assembled
// build keeps each stage under its own directory in the same mounted filesystem.
#ifdef MR64_ASSEMBLED
enum { STAGE_PATH_BYTES = 80 };
void stage_directory(const char *directory);
const char *stage_rom_root(void);
const char *stage_path(char buffer[STAGE_PATH_BYTES], const char *root, const char *file);
#define PLAYER_ROM(file) "rom:/t1/player/" file
#define MENU_ROM(file) "rom:/t1/menu/" file
#define STAGE_ROM(file) stage_path((char[STAGE_PATH_BYTES]){}, stage_rom_root(), file)
#define STAGE_DFS(file) stage_path((char[STAGE_PATH_BYTES]){}, stage_rom_root()+4, file)
#else
#define stage_rom_root() "rom:/"
#define PLAYER_ROM(file) "rom:/player/" file
#define MENU_ROM(file) "rom:/menu/" file
#define STAGE_ROM(file) "rom:/" file
#define STAGE_DFS(file) "/" file
#endif
