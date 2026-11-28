#include "stage_paths.h"
#include <libdragon.h>
#include <stdio.h>
#include <string.h>

static char root_path[sizeof "rom:/12345678/"];

void stage_directory(const char *directory) {
    size_t length = strlen(directory);
    assertf(length && length <= 8 && strspn(directory, "abcdefghijklmnopqrstuvwxyz0123456789") == length, "Invalid stage directory");
    snprintf(root_path, sizeof root_path, "rom:/%s/", directory);
}

const char *stage_rom_root(void) {
    assertf(*root_path, "No stage directory selected");
    return root_path;
}

const char *stage_path(char buffer[STAGE_PATH_BYTES], const char *root, const char *file) {
    int length = snprintf(buffer, STAGE_PATH_BYTES, "%s%s", root, file);
    assertf(length >= 0 && length < STAGE_PATH_BYTES, "Stage path too long: %s", file);
    return buffer;
}
