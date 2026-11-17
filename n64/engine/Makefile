# Montezuma's Return! N64 engine and test ROMs.
# Run through scripts/n64/build.sh, which sets N64_INST and T3D_INST and
# moves the ROMs into build/n64/rom. ROMs with level data need
# scripts/n64/assets.sh first; that data comes from the player's disc.
BUILD_DIR ?= ../../build/n64/obj
FS_ROOT ?= ../../build/n64/fs

include $(N64_INST)/include/n64.mk
include $(T3D_INST)/t3d.mk

N64_CFLAGS += -std=gnu2x -O2 -Wall -Werror
N64_ROM_EXPANSIONPAK = required

ENGINE = $(BUILD_DIR)/harness.o $(BUILD_DIR)/level.o $(BUILD_DIR)/camera.o
TESTS = n0_triangle
LEVEL_TESTS = n1_room

all: $(TESTS:%=%.z64)
levels: $(LEVEL_TESTS:%=%.z64)

n0_triangle.z64: N64_ROM_TITLE = "MR64 N0 triangle"
$(BUILD_DIR)/n0_triangle.elf: $(BUILD_DIR)/tests/n0_triangle.o $(BUILD_DIR)/harness.o

$(BUILD_DIR)/t1.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/t1
$(BUILD_DIR)/t1.dfs: $(wildcard $(FS_ROOT)/t1/*) $(wildcard $(FS_ROOT)/t1/tex/*)

n1_room.z64: N64_ROM_TITLE = "MR64 N1 room"
n1_room.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n1_room.elf: $(BUILD_DIR)/tests/n1_room.o $(ENGINE)

clean:
	rm -rf $(BUILD_DIR) *.z64

-include $(wildcard $(BUILD_DIR)/*.d $(BUILD_DIR)/*/*.d)

.PHONY: all levels clean
