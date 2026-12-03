# Montezuma's Return! N64 engine and test ROMs.
# Run through scripts/n64/build.sh, which sets N64_INST and T3D_INST and
# moves the ROMs into build/n64/rom. ROMs with level data need
# scripts/n64/assets.sh first; that data comes from the player's disc.
ENGINE_MAKE_DIR := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
BUILD_DIR ?= ../../build/n64/obj
FS_ROOT ?= ../../build/n64/fs

include $(N64_INST)/include/n64.mk
include $(T3D_INST)/t3d.mk

N64_CFLAGS += -std=gnu2x -O2 -Wall -Werror -fno-fast-math -ffp-contract=off
N64_ROM_EXPANSIONPAK = required
N64_ROM_CONTROLLER1 = n64,pak=controller

ENGINE = $(BUILD_DIR)/harness.o $(BUILD_DIR)/level.o $(BUILD_DIR)/room_anchor.o $(BUILD_DIR)/world.o $(BUILD_DIR)/camera.o \
         $(BUILD_DIR)/objects.o $(BUILD_DIR)/poses.o $(BUILD_DIR)/bodies.o $(BUILD_DIR)/events.o \
         $(BUILD_DIR)/input.o $(BUILD_DIR)/player.o $(BUILD_DIR)/autopilot.o $(BUILD_DIR)/actors.o $(BUILD_DIR)/combat.o \
         $(BUILD_DIR)/animation.o $(BUILD_DIR)/campaign.o $(BUILD_DIR)/session.o $(BUILD_DIR)/hud.o $(BUILD_DIR)/frontend.o $(BUILD_DIR)/frontend_draw.o $(BUILD_DIR)/music.o $(BUILD_DIR)/effects.o \
         $(BUILD_DIR)/snapshot.o $(BUILD_DIR)/scene_light_frames.o $(BUILD_DIR)/scene_lights.o $(BUILD_DIR)/lights.o $(BUILD_DIR)/pak.o $(BUILD_DIR)/factories.o $(BUILD_DIR)/particles.o $(BUILD_DIR)/factory_clock.o $(BUILD_DIR)/residency.o $(BUILD_DIR)/stream.o
ifeq ($(MR64_RDP_COMPAT),1)
N64_CFLAGS += -DMR64_RDP_COMPAT
ENGINE += $(BUILD_DIR)/render_queue.o
endif
ifeq ($(MR64_PLAYER_OPENING),1)
N64_CFLAGS += -DMR64_PLAYER_OPENING
ENGINE += $(BUILD_DIR)/player_opening.o
endif
ifeq ($(MR64_CHAIN_AUDIO_ONLY),1)
$(BUILD_DIR)/assembled/tests/n5_full_campaign_ending.o: N64_CFLAGS += -DMR64_CHAIN_AUDIO_ONLY
endif
ifeq ($(MR64_SHORT_FRAME_ROWS),1)
$(BUILD_DIR)/music.o $(BUILD_DIR)/assembled/music.o $(BUILD_DIR)/harness.o $(BUILD_DIR)/tests/n4_player_view.o $(BUILD_DIR)/tests/n4_player_view_hidden.o: N64_CFLAGS += -DMR64_SHORT_FRAME_ROWS
endif
TESTS = n0_triangle
LEVEL_TESTS = n1_room n2_walk n2b_walk n2c_walk n3_replay n4_walk

all: $(TESTS:%=%.z64)
levels: $(LEVEL_TESTS:%=%.z64)
campaign: n4_temple.z64 n4_play.z64 n4_restart.z64 n4_controls.z64 n4_music.z64 n4_effects.z64 n4_pak.z64 n4_pak_controls.z64

torch: n4_torch.z64
n4_torch.z64: N64_ROM_TITLE = "MR64 Torch actors"
n4_torch.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_torch.elf: $(BUILD_DIR)/tests/n4_torch.o $(ENGINE)

fire: n4_fire.z64
n4_fire.z64: N64_ROM_TITLE = "MR64 Fire zones"
n4_fire.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_fire.elf: $(BUILD_DIR)/tests/n4_fire.o $(ENGINE)

profile: n4_profile.z64
n4_profile.z64: N64_ROM_TITLE = "MR64 Temple profile"
n4_profile.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n4_profile.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_profile.elf: $(BUILD_DIR)/tests/n4_profile.o $(BUILD_DIR)/profile.o $(ENGINE)

av: n4_av.z64
n4_av.z64: N64_ROM_TITLE = "MR64 Temple AV proof"
n4_av.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n4_av.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_av.elf: $(BUILD_DIR)/tests/n4_av.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

pakfs: n4_pak_fs.z64
n4_pak_fs.z64: N64_ROM_TITLE = "MR64 Pak durability"
n4_pak_fs.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_pak_fs.elf: $(BUILD_DIR)/tests/n4_pak_fs.o $(ENGINE)

pakmissing: n4_pak_missing.z64
n4_pak_missing.z64: N64_ROM_TITLE = "MR64 Missing Pak"
n4_pak_missing.z64: N64_ROM_CONTROLLER1 = n64
n4_pak_missing.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_pak_missing.elf: $(BUILD_DIR)/tests/n4_pak_missing.o $(ENGINE)

n4_pak_controls.z64: N64_ROM_TITLE = "MR64 Pak menu proof"
n4_pak_controls.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_pak_controls.elf: $(BUILD_DIR)/tests/n4_pak_controls.o $(ENGINE)

n4_pak.z64: N64_ROM_TITLE = "MR64 Pak Temple"
n4_pak.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_pak.elf: $(BUILD_DIR)/tests/n4_pak.o $(ENGINE)

pakprobe: n4_pakprobe.z64
n4_pakprobe.z64: N64_ROM_TITLE = "MR64 Pak read probe"
$(BUILD_DIR)/n4_pakprobe.elf: $(BUILD_DIR)/tests/n4_pakprobe.o $(BUILD_DIR)/harness.o

n4_effects.z64: N64_ROM_TITLE = "MR64 N4 effects"
n4_effects.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_effects.elf: $(BUILD_DIR)/tests/n4_effects.o $(ENGINE)

n4_music.z64: N64_ROM_TITLE = "MR64 N4 music"
n4_music.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_music.elf: $(BUILD_DIR)/tests/n4_music.o $(ENGINE)

ifeq ($(MR64_PLAYER_OPENING),1)
n4_player_view.z64 n4_player_view_ref.z64 n4_player_view_hidden.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_player_view.elf: $(BUILD_DIR)/tests/n4_player_view.o $(ENGINE)
$(BUILD_DIR)/n4_player_view_hidden.elf: $(BUILD_DIR)/tests/n4_player_view_hidden.o $(ENGINE)
$(BUILD_DIR)/n4_player_view_ref.elf: $(BUILD_DIR)/tests/n4_player_view_ref.o $(ENGINE)
endif

n4_controls.z64: N64_ROM_TITLE = "MR64 N4 controls"
n4_controls.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_controls.elf: $(BUILD_DIR)/tests/n4_controls.o $(ENGINE)

n4_play.z64: N64_CFLAGS += -ffile-prefix-map=$(ENGINE_MAKE_DIR)=
# FZ labels region byte zero as "(Demo)". Standard console builds keep native TV selection.
ifeq ($(MR64_RDP_COMPAT),1)
n4_play.z64 n5_campaign_play.z64: N64_ROM_REGION = E
endif
n4_play.z64: N64_ROM_TITLE = "Montezuma Temple"
# Keep full line and inline diagnostics in the production cartridge. The GNU
# resolver in binutils 2.45 breaks tied DWARF ranges by host pointer address.
n4_play.z64 n5_campaign_play.z64 n5_campaign_assets.z64: N64_SYM := python3 "$(ENGINE_MAKE_DIR)../../scripts/n64/production_symbols.py" "$(N64_BINDIR)/n64sym"
n4_play.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_play.elf: $(BUILD_DIR)/tests/n4_play.o $(ENGINE)

n4_restart.z64: N64_ROM_TITLE = "MR64 N4 restart"
n4_restart.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_restart.elf: $(BUILD_DIR)/tests/n4_restart.o $(ENGINE)

n4_temple.z64: N64_ROM_TITLE = "MR64 N4 Temple"
n4_temple.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_temple.elf: $(BUILD_DIR)/tests/n4_temple.o $(ENGINE)

n0_triangle.z64: N64_ROM_TITLE = "MR64 N0 triangle"
$(BUILD_DIR)/n0_triangle.elf: $(BUILD_DIR)/tests/n0_triangle.o $(BUILD_DIR)/harness.o

$(BUILD_DIR)/t1.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/t1
$(BUILD_DIR)/t1.dfs: $(wildcard $(FS_ROOT)/t1/*) $(wildcard $(FS_ROOT)/t1/tex/*) $(wildcard $(FS_ROOT)/t1/player/*) $(wildcard $(FS_ROOT)/t1/music/*) $(wildcard $(FS_ROOT)/t1/effects/*)

n1_room.z64: N64_ROM_TITLE = "MR64 N1 room"
n1_room.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n1_room.elf: $(BUILD_DIR)/tests/n1_room.o $(ENGINE)

n2_walk.z64: N64_ROM_TITLE = "MR64 N2 walk"
n2_walk.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n2_walk.elf: $(BUILD_DIR)/tests/n2_walk.o $(ENGINE)

n2b_walk.z64: N64_ROM_TITLE = "MR64 N2 walk B"
n2b_walk.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n2b_walk.elf: $(BUILD_DIR)/tests/n2b_walk.o $(ENGINE)

n2c_walk.z64: N64_ROM_TITLE = "MR64 N2 walk C"
n2c_walk.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n2c_walk.elf: $(BUILD_DIR)/tests/n2c_walk.o $(ENGINE)

n4_walk.z64: N64_ROM_TITLE = "MR64 N4 walk"
n4_walk.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_walk.elf: $(BUILD_DIR)/tests/n4_walk.o $(ENGINE)

n3_replay.z64: N64_ROM_TITLE = "MR64 N3 replay"
n3_replay.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n3_replay.elf: $(BUILD_DIR)/tests/n3_replay.o $(ENGINE)

clean:
	rm -rf $(BUILD_DIR) *.z64

-include $(wildcard $(BUILD_DIR)/*.d $(BUILD_DIR)/*/*.d)

.PHONY: all levels campaign clean profile av torch fire pakfs pakmissing pakprobe

factory: n4_factory.z64
n4_factory.z64: N64_ROM_TITLE = "MR64 Factory lifecycle"
n4_factory.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_factory.elf: $(BUILD_DIR)/tests/n4_factory.o $(ENGINE)

n5_entrance_frames.z64: N64_ROM_TITLE = "MR64 Entrance frames"
n5_entrance_frames.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_entrance_frames.elf: $(BUILD_DIR)/tests/n5_entrance_frames.o $(ENGINE)

n5_level.z64: N64_ROM_TITLE = "MR64 Level probe"
n5_level.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_level.elf: $(BUILD_DIR)/tests/n5_level.o $(ENGINE)

n5_swim.z64: N64_ROM_TITLE = "MR64 Swimming probe"
n5_swim.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_swim.elf: $(BUILD_DIR)/tests/n5_swim.o $(ENGINE)

n5_waterwheel.z64: N64_ROM_TITLE = "MR64 Water wheel probe"
n5_waterwheel.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_waterwheel.elf: $(BUILD_DIR)/tests/n5_waterwheel.o $(ENGINE)

n5_appearance.z64: N64_ROM_TITLE = "MR64 Body appearance"
n5_appearance.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_appearance.elf: $(BUILD_DIR)/tests/n5_appearance.o $(ENGINE)

n5_rope.z64: N64_ROM_TITLE = "MR64 Bull rope"
n5_rope.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_rope.elf: $(BUILD_DIR)/tests/n5_rope.o $(ENGINE)

n5_conveyor.z64: N64_ROM_TITLE = "MR64 Conveyor"
n5_conveyor.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_conveyor.elf: $(BUILD_DIR)/tests/n5_conveyor.o $(ENGINE)

n5_t2.z64: N64_ROM_TITLE = "MR64 Spikes full level"
n5_t2.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_t2.elf: $(BUILD_DIR)/tests/n5_t2.o $(ENGINE)

n5_t2_av.z64: N64_ROM_TITLE = "MR64 Spikes AV"
n5_t2_av.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_t2_av.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_t2_av.elf: $(BUILD_DIR)/tests/n5_t2_av.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_t2_play.z64: N64_ROM_TITLE = "MR64 Spikes live"
n5_t2_play.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_t2_play.elf: $(BUILD_DIR)/tests/n5_t2_play.o $(ENGINE)

n5_t2_controls.z64: N64_ROM_TITLE = "MR64 Spikes controls"
n5_t2_controls.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_t2_controls.elf: $(BUILD_DIR)/tests/n5_t2_controls.o $(ENGINE)

n5_bumpers.z64: N64_ROM_TITLE = "MR64 Bumper probe"
n5_bumpers.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_bumpers.elf: $(BUILD_DIR)/tests/n5_bumpers.o $(ENGINE)

.PHONY: particles
particles: n4_particles.z64
n4_particles.z64: N64_ROM_TITLE = "MR64 Feather bursts"
n4_particles.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_particles.elf: $(BUILD_DIR)/tests/n4_particles.o $(ENGINE)

.PHONY: factorysounds
factorysounds: n4_factory_sounds.z64
n4_factory_sounds.z64: N64_ROM_TITLE = "MR64 Factory sounds"
n4_factory_sounds.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_factory_sounds.elf: $(BUILD_DIR)/tests/n4_factory_sounds.o $(ENGINE)

.PHONY: depth
depth: n4_depth.z64
n4_depth.z64: N64_ROM_TITLE = "MR64 Part depth"
n4_depth.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_depth.elf: $(BUILD_DIR)/tests/n4_depth.o $(ENGINE)

.PHONY: depthcampaign
depthcampaign: n4_depth_temple.z64
n4_depth_temple.z64: N64_ROM_TITLE = "MR64 Temple depth"
n4_depth_temple.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_depth_temple.elf: $(BUILD_DIR)/tests/n4_depth_temple.o $(ENGINE)

.PHONY: avpipeline
avpipeline: n4_av_pipeline.z64
n4_av_pipeline.z64: N64_ROM_TITLE = "MR64 Pipelined AV proof"
n4_av_pipeline.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n4_av_pipeline.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_av_pipeline.elf: $(BUILD_DIR)/tests/n4_av_pipeline.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

templehud: n4_temple_hud.z64
n4_temple_hud.z64: N64_ROM_TITLE = "MR64 Temple HUD"
n4_temple_hud.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n4_temple_hud.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_temple_hud.elf: $(BUILD_DIR)/tests/n4_temple_hud.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)
n4_treasure_burst.z64: N64_ROM_TITLE = "MR64 Treasure Burst"
n4_treasure_burst.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n4_treasure_burst.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_treasure_burst.elf: $(BUILD_DIR)/tests/n4_treasure_burst.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_swim_hud.z64: N64_ROM_TITLE = "MR64 Swimming HUD"
n5_swim_hud.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_swim_hud.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_swim_hud.elf: $(BUILD_DIR)/tests/n5_swim_hud.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_inventory.z64: N64_ROM_TITLE = "MR64 Inventory probe"
n5_inventory.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_inventory.elf: $(BUILD_DIR)/tests/n5_inventory.o $(ENGINE)

n5_well.z64: N64_ROM_TITLE = "MR64 WELL probe"
n5_well.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_well.elf: $(BUILD_DIR)/tests/n5_well.o $(ENGINE)

n5_boojump.z64: N64_ROM_TITLE = "MR64 Model contacts"
n5_boojump.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_boojump.elf: $(BUILD_DIR)/tests/n5_boojump.o $(ENGINE)

n5_guard.z64: N64_ROM_TITLE = "MR64 Walker support"
n5_guard.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_guard.elf: $(BUILD_DIR)/tests/n5_guard.o $(ENGINE)

n5_funnel.z64: N64_ROM_TITLE = "MR64 Wrapped bumpers"
n5_funnel.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_funnel.elf: $(BUILD_DIR)/tests/n5_funnel.o $(ENGINE)

n5_ring.z64: N64_ROM_TITLE = "MR64 Maze ring"
n5_ring.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_ring.elf: $(BUILD_DIR)/tests/n5_ring.o $(ENGINE)

n5_t2_pak.z64: N64_ROM_TITLE = "MR64 Spikes Pak"
n5_t2_pak.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_t2_pak.elf: $(BUILD_DIR)/tests/n5_t2_pak.o $(ENGINE)

n5_t2_pak_av.z64: N64_ROM_TITLE = "MR64 Spikes Pak AV"
n5_t2_pak_av.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_t2_pak_av.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_t2_pak_av.elf: $(BUILD_DIR)/tests/n5_t2_pak_av.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_bonus_finish.z64: N64_ROM_TITLE = "MR64 Bonus result"
n5_bonus_finish.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_bonus_finish.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_bonus_finish.elf: $(BUILD_DIR)/tests/n5_bonus_finish.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_bonus_timeout.z64: N64_ROM_TITLE = "MR64 Bonus clock"
n5_bonus_timeout.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_bonus_timeout.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_bonus_timeout.elf: $(BUILD_DIR)/tests/n5_bonus_timeout.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_lair_complete.z64: N64_ROM_TITLE = "MR64 Lair exit"
n5_lair_complete.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_lair_complete.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_lair_complete.elf: $(BUILD_DIR)/tests/n5_lair_complete.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_rat_complete.z64: N64_ROM_TITLE = "MR64 Rat Race exit"
n5_rat_complete.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_rat_complete.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_rat_complete.elf: $(BUILD_DIR)/tests/n5_rat_complete.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_perfect_stage.z64: N64_ROM_TITLE = "MR64 Perfect route"
n5_perfect_stage.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_perfect_stage.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_perfect_stage.elf: $(BUILD_DIR)/tests/n5_perfect_stage.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_halls_complete.z64: N64_ROM_TITLE = "MR64 Halls exit"
n5_halls_complete.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_halls_complete.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_halls_complete.elf: $(BUILD_DIR)/tests/n5_halls_complete.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_circus_west_gong.z64: N64_ROM_TITLE = "MR64 Circus ice ramp"
n5_circus_west_gong.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_circus_west_gong.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_circus_west_gong.elf: $(BUILD_DIR)/tests/n5_circus_west_gong.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_circus_shaft.z64: N64_ROM_TITLE = "MR64 Circus launcher"
n5_circus_shaft.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_circus_shaft.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_circus_shaft.elf: $(BUILD_DIR)/tests/n5_circus_shaft.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_circus_west_key.z64: N64_ROM_TITLE = "MR64 Circus west key"
n5_circus_west_key.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_circus_west_key.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_circus_west_key.elf: $(BUILD_DIR)/tests/n5_circus_west_key.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_circus_arena.z64: N64_ROM_TITLE = "MR64 Circus arena"
n5_circus_arena.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_circus_arena.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_circus_arena.elf: $(BUILD_DIR)/tests/n5_circus_arena.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_circus_finish.z64: N64_ROM_TITLE = "MR64 Circus finish"
n5_circus_finish.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_circus_finish.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_circus_finish.elf: $(BUILD_DIR)/tests/n5_circus_finish.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_circus_alternate.z64: N64_ROM_TITLE = "MR64 Circus alternate"
n5_circus_alternate.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_circus_alternate.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_circus_alternate.elf: $(BUILD_DIR)/tests/n5_circus_alternate.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_monkey_socket.z64: N64_ROM_TITLE = "MR64 Monkey socket"
n5_monkey_socket.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_monkey_socket.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_monkey_socket.elf: $(BUILD_DIR)/tests/n5_monkey_socket.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)
n5_level_prefix_av.z64: N64_ROM_TITLE = "MR64 Level prefix AV"
n5_level_prefix_av.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_level_prefix_av.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_level_prefix_av.elf: $(BUILD_DIR)/tests/n5_level_prefix_av.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_alternate_exit.z64: N64_ROM_TITLE = "MR64 Alternate exit"
n5_alternate_exit.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_alternate_exit.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_alternate_exit.elf: $(BUILD_DIR)/tests/n5_alternate_exit.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_dragonfly_finish.z64: N64_ROM_TITLE = "Dragonfly replay"
n5_dragonfly_finish.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_dragonfly_finish.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_dragonfly_finish.elf: $(BUILD_DIR)/tests/n5_dragonfly_finish.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_dragonfly_collection.z64: N64_ROM_TITLE = "Dragonfly collection"
n5_dragonfly_collection.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_dragonfly_collection.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_dragonfly_collection.elf: $(BUILD_DIR)/tests/n5_dragonfly_collection.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_dragonfly_water.z64: N64_ROM_TITLE = "MR64 Water route"
n5_dragonfly_water.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_dragonfly_water.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_dragonfly_water.elf: $(BUILD_DIR)/tests/n5_dragonfly_water.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

n5_monkey_complete.z64: N64_ROM_TITLE = "MR64 Monkey exit"
n5_monkey_complete.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_monkey_complete.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_monkey_complete.elf: $(BUILD_DIR)/tests/n5_monkey_complete.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

# Partial multi-stage cartridge filesystem, built by campaign_assets.sh.
n5_campaign_assets.z64 n5_campaign_boss_assets.z64 n5_campaign_play.z64 n5_campaign_players.z64 n5_cat_lair_transfer.z64 n5_lair_dragonfly_transfer.z64 n5_dragonfly_monkey_transfer.z64 n5_monkey_circus_transfer.z64 n5_circus_spikes_transfer.z64 n5_spikes_rat_transfer.z64 n5_rat_halls_transfer.z64 n5_halls_finale_return.z64 n5_live_lair.z64 n5_live_chain.z64 n5_live_boss_start.z64 n5_cold_boss_start.z64 n5_early_boss_start.z64 n5_live_dragonfly_chain.z64 n5_late_chain.z64 n5_halls_live_ending.z64 n5_second_half_ending.z64 n5_full_campaign_ending.z64 n5_full_boss_map.z64 n5_earned_dragonfly_bonus.z64 n5_earned_temple_bonus.z64 n5_earned_cat_bonus.z64 n5_earned_rat_bonus.z64 n5_earned_monkey_bonus.z64 n5_earned_lair_bonus.z64 n5_earned_circus_bonus.z64 n5_earned_spikes_bonus.z64 n5_earned_halls_bonus.z64 n5_all_bonuses.z64 n5_all_bonuses_cold.z64 n5_campaign_cold_pak.z64 n5_cold_landing.z64 n5_campaign_bonus_map.z64 n5_campaign_map_pak.z64 n5_perfect_bonus_cold.z64 n5_temple_bonus_cold.z64 n5_cat_bonus_cold.z64 n5_rat_bonus_cold.z64 n5_monkey_bonus_cold.z64 n5_lair_bonus_cold.z64 n5_circus_bonus_cold.z64 n5_spikes_bonus_cold.z64 n5_halls_bonus_cold.z64 n5_partial_bonus_cold.z64 n5_trap_bonus_history.z64 n5_cleared_boss_start.z64 n5_campaign_frontend.z64 n5_campaign_temple_hud.z64 n5_campaign_transition.z64: N64_CFLAGS += -ffile-prefix-map=$(abspath $(dir $(firstword $(MAKEFILE_LIST))))=n64/engine -ffile-prefix-map=$(CURDIR)=.
n5_campaign_assets.z64: N64_ROM_TITLE = "MR64 Campaign assets"
n5_campaign_boss_assets.z64: N64_ROM_TITLE = "MR64 Boss Start assets"
n5_campaign_assets.z64 n5_campaign_boss_assets.z64: $(BUILD_DIR)/campaign.dfs
$(BUILD_DIR)/campaign.dfs: N64_MKDFS_ROOT = $(FS_ROOT)
$(BUILD_DIR)/campaign.dfs: $(wildcard $(FS_ROOT)/*/* $(FS_ROOT)/*/*/*)
$(BUILD_DIR)/n5_campaign_assets.elf: $(BUILD_DIR)/assembled/tests/n5_campaign_assets.o $(BUILD_DIR)/assembled/stage_paths.o $(BUILD_DIR)/harness.o
$(BUILD_DIR)/n5_campaign_boss_assets.elf: $(BUILD_DIR)/assembled/tests/n5_campaign_boss_assets.o $(BUILD_DIR)/assembled/stage_paths.o $(BUILD_DIR)/harness.o

# Redirect just the pinned decoder's uncached pixel allocation. Its ordinary
# metadata allocations and all other SDK users keep their original allocator.
FINALE_OBJECTS = $(BUILD_DIR)/finale_pixels.o $(BUILD_DIR)/finale_decoder.o
$(BUILD_DIR)/finale_decoder.o: $(N64_LIBDIR)/libdragon.a
	@mkdir -p $(dir $@)
	$(N64_AR) p $< h264_decoder.o > $@.input
	$(N64_OBJCOPY) --redefine-sym malloc_uncached=finale_alloc_pixels --redefine-sym free_uncached=finale_free_pixels $@.input $@
	@rm $@.input

n5_audio_clock.z64: N64_ROM_TITLE = "MR64 AI clock"
$(BUILD_DIR)/n5_audio_clock.elf: $(BUILD_DIR)/tests/n5_audio_clock.o $(BUILD_DIR)/harness.o

# Exercise the original ending independently of the Halls exit.
n5_campaign_ending.z64: N64_CFLAGS += -ffile-prefix-map=$(ENGINE_MAKE_DIR)=n64/engine/ -ffile-prefix-map=$(CURDIR)=.
ifeq ($(MR64_ENDING_PLANE_TRACE),1)
$(BUILD_DIR)/tests/n5_campaign_ending.o: N64_CFLAGS += -DMR64_ENDING_PLANE_TRACE
endif
n5_campaign_ending.z64: N64_ROM_TITLE = "MR64 Finale"
n5_campaign_ending.z64: $(BUILD_DIR)/campaign.dfs
$(BUILD_DIR)/n5_campaign_ending.elf: $(BUILD_DIR)/tests/n5_campaign_ending.o $(BUILD_DIR)/harness.o $(FINALE_OBJECTS)

# Only stage-local file lookups need a different object in the campaign build.
STAGED_NAMES = level objects effects music frontend frontend_draw hud pak
ifeq ($(MR64_PLAYER_OPENING),1)
STAGED_NAMES += player_opening
endif
STAGED_ENGINE = $(FINALE_OBJECTS) $(filter-out $(addprefix $(BUILD_DIR)/,$(addsuffix .o,$(STAGED_NAMES))),$(ENGINE)) \
                $(addprefix $(BUILD_DIR)/assembled/,$(addsuffix .o,$(STAGED_NAMES) stage_paths campaign_stage))
$(BUILD_DIR)/assembled/%.o: $(SOURCE_DIR)/%.c
	@mkdir -p $(dir $@)
	$(CC) -c $(CFLAGS) -DMR64_ASSEMBLED -o $@ $<

n5_campaign_play.z64: N64_ROM_TITLE = "Montezuma Campaign"
n5_campaign_play.z64 n5_campaign_players.z64 n5_cat_lair_transfer.z64 n5_lair_dragonfly_transfer.z64 n5_dragonfly_monkey_transfer.z64 n5_monkey_circus_transfer.z64 n5_circus_spikes_transfer.z64 n5_spikes_rat_transfer.z64 n5_rat_halls_transfer.z64 n5_halls_finale_return.z64 n5_live_lair.z64 n5_live_chain.z64 n5_live_boss_start.z64 n5_cold_boss_start.z64 n5_early_boss_start.z64 n5_live_dragonfly_chain.z64 n5_late_chain.z64 n5_halls_live_ending.z64 n5_second_half_ending.z64 n5_full_campaign_ending.z64 n5_full_boss_map.z64 n5_earned_dragonfly_bonus.z64 n5_earned_temple_bonus.z64 n5_earned_cat_bonus.z64 n5_earned_rat_bonus.z64 n5_earned_monkey_bonus.z64 n5_earned_lair_bonus.z64 n5_earned_circus_bonus.z64 n5_earned_spikes_bonus.z64 n5_earned_halls_bonus.z64 n5_all_bonuses.z64 n5_all_bonuses_cold.z64 n5_campaign_cold_pak.z64 n5_cold_landing.z64 n5_campaign_bonus_map.z64 n5_campaign_map_pak.z64 n5_perfect_bonus_cold.z64 n5_temple_bonus_cold.z64 n5_cat_bonus_cold.z64 n5_rat_bonus_cold.z64 n5_monkey_bonus_cold.z64 n5_lair_bonus_cold.z64 n5_circus_bonus_cold.z64 n5_spikes_bonus_cold.z64 n5_halls_bonus_cold.z64 n5_partial_bonus_cold.z64 n5_trap_bonus_history.z64 n5_cleared_boss_start.z64 n5_campaign_frontend.z64 n5_campaign_temple_hud.z64 n5_campaign_transition.z64: $(BUILD_DIR)/campaign.dfs
$(BUILD_DIR)/n5_campaign_bonus_map.elf: $(BUILD_DIR)/assembled/tests/n5_campaign_bonus_map.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_cleared_boss_start.elf: $(BUILD_DIR)/assembled/tests/n5_cleared_boss_start.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_trap_bonus_history.elf: $(BUILD_DIR)/assembled/tests/n5_trap_bonus_history.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_campaign_players.elf: $(BUILD_DIR)/assembled/tests/n5_campaign_players.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_partial_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_partial_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_perfect_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_perfect_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_temple_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_temple_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_cat_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_cat_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_rat_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_rat_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_lair_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_lair_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_circus_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_circus_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_monkey_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_monkey_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_spikes_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_spikes_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_halls_bonus_cold.elf: $(BUILD_DIR)/assembled/tests/n5_halls_bonus_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_campaign_map_pak.elf: $(BUILD_DIR)/assembled/tests/n5_campaign_map_pak.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_cold_landing.elf: $(BUILD_DIR)/assembled/tests/n5_cold_landing.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_campaign_cold_pak.elf: $(BUILD_DIR)/assembled/tests/n5_campaign_cold_pak.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_live_lair.elf: $(BUILD_DIR)/assembled/tests/n5_live_lair.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_circus_spikes_transfer.elf: $(BUILD_DIR)/assembled/tests/n5_circus_spikes_transfer.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_halls_finale_return.elf: $(BUILD_DIR)/assembled/tests/n5_halls_finale_return.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_rat_halls_transfer.elf: $(BUILD_DIR)/assembled/tests/n5_rat_halls_transfer.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_spikes_rat_transfer.elf: $(BUILD_DIR)/assembled/tests/n5_spikes_rat_transfer.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_monkey_circus_transfer.elf: $(BUILD_DIR)/assembled/tests/n5_monkey_circus_transfer.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_dragonfly_monkey_transfer.elf: $(BUILD_DIR)/assembled/tests/n5_dragonfly_monkey_transfer.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_lair_dragonfly_transfer.elf: $(BUILD_DIR)/assembled/tests/n5_lair_dragonfly_transfer.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_early_boss_start.elf: $(BUILD_DIR)/assembled/tests/n5_early_boss_start.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_cold_boss_start.elf: $(BUILD_DIR)/assembled/tests/n5_cold_boss_start.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_live_boss_start.elf: $(BUILD_DIR)/assembled/tests/n5_live_boss_start.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_live_chain.elf: $(BUILD_DIR)/assembled/tests/n5_live_chain.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_live_dragonfly_chain.elf: $(BUILD_DIR)/assembled/tests/n5_live_dragonfly_chain.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_full_boss_map.elf: $(BUILD_DIR)/assembled/tests/n5_full_boss_map.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_full_campaign_ending.elf: $(BUILD_DIR)/assembled/tests/n5_full_campaign_ending.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_earned_dragonfly_bonus.elf: $(BUILD_DIR)/assembled/tests/n5_earned_dragonfly_bonus.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_earned_temple_bonus.elf: $(BUILD_DIR)/assembled/tests/n5_earned_temple_bonus.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_earned_cat_bonus.elf: $(BUILD_DIR)/assembled/tests/n5_earned_cat_bonus.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_earned_rat_bonus.elf: $(BUILD_DIR)/assembled/tests/n5_earned_rat_bonus.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_earned_lair_bonus.elf: $(BUILD_DIR)/assembled/tests/n5_earned_lair_bonus.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_earned_circus_bonus.elf: $(BUILD_DIR)/assembled/tests/n5_earned_circus_bonus.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_earned_monkey_bonus.elf: $(BUILD_DIR)/assembled/tests/n5_earned_monkey_bonus.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_earned_spikes_bonus.elf: $(BUILD_DIR)/assembled/tests/n5_earned_spikes_bonus.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_all_bonuses.elf: $(BUILD_DIR)/assembled/tests/n5_all_bonuses.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_all_bonuses_cold.elf: $(BUILD_DIR)/assembled/tests/n5_all_bonuses_cold.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_earned_halls_bonus.elf: $(BUILD_DIR)/assembled/tests/n5_earned_halls_bonus.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_second_half_ending.elf: $(BUILD_DIR)/assembled/tests/n5_second_half_ending.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_halls_live_ending.elf: $(BUILD_DIR)/assembled/tests/n5_halls_live_ending.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_late_chain.elf: $(BUILD_DIR)/assembled/tests/n5_late_chain.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_cat_lair_transfer.elf: $(BUILD_DIR)/assembled/tests/n5_cat_lair_transfer.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_campaign_transition.elf: $(BUILD_DIR)/assembled/tests/n4_live_finish.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_campaign_play.elf: $(BUILD_DIR)/assembled/tests/n4_play.o $(STAGED_ENGINE)
$(BUILD_DIR)/n5_campaign_frontend.elf: $(BUILD_DIR)/assembled/tests/n4_frontend.o $(STAGED_ENGINE)
n5_campaign_temple_hud.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
$(BUILD_DIR)/n5_campaign_temple_hud.elf: $(BUILD_DIR)/assembled/tests/n4_temple_hud.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(STAGED_ENGINE)
-include $(wildcard $(BUILD_DIR)/assembled/*.d $(BUILD_DIR)/assembled/tests/*.d)

# Pure synthetic FPU/contact equivalence; no game assets in this ROM.
n5_closest_query.z64: N64_ROM_TITLE = "MR64 Closest check"
$(BUILD_DIR)/n5_closest_query.elf: $(BUILD_DIR)/tests/n5_closest_query.o $(ENGINE)

# Asset-free full-grid byte/order differential on the actual N64 FPU.
pointforce: n5_point_force.z64 n5_timed_factory.z64
# Private supplied waveform, synthetic live-particle sound lifecycle.
n5_particle_audio.z64: N64_ROM_TITLE = "MR64 Particle Audio"
n5_particle_audio.z64: $(BUILD_DIR)/particle-audio.dfs
$(BUILD_DIR)/particle-audio.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/particle-audio
$(BUILD_DIR)/particle-audio.dfs: $(wildcard $(FS_ROOT)/particle-audio/*) $(wildcard $(FS_ROOT)/particle-audio/effects/*)
$(BUILD_DIR)/n5_particle_audio.elf: $(BUILD_DIR)/tests/n5_particle_audio.o $(BUILD_DIR)/particles.o $(BUILD_DIR)/effects.o $(BUILD_DIR)/music.o $(BUILD_DIR)/factory_clock.o $(BUILD_DIR)/harness.o $(BUILD_DIR)/lights.o
# Privately supplied isolated room component; separate from campaign staging.
n5_lit_room.z64: N64_ROM_TITLE = "MR64 Lit Room"
n5_lit_room.z64: $(BUILD_DIR)/lit-room.dfs
$(BUILD_DIR)/lit-room.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/lit-room
$(BUILD_DIR)/lit-room.dfs: $(wildcard $(FS_ROOT)/lit-room/*) $(wildcard $(FS_ROOT)/lit-room/tex/*)
$(BUILD_DIR)/n5_lit_room.elf: $(BUILD_DIR)/tests/n5_lit_room.o $(ENGINE)
n5_lit_geometry.z64: N64_ROM_TITLE = "MR64 Lit Geometry"
$(BUILD_DIR)/n5_lit_geometry.elf: $(BUILD_DIR)/tests/n5_lit_geometry.o $(ENGINE)
# Authored controller program in isolated private staging.
n5_scene_lights.z64: N64_ROM_TITLE = "MR64 Scene Lights"
n5_halls_actions.z64: N64_ROM_TITLE = "MR64 Halls Actions"
n5_halls_actions.z64: $(BUILD_DIR)/halls-actions.dfs
$(BUILD_DIR)/halls-actions.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/halls-actions
$(BUILD_DIR)/halls-actions.dfs: $(wildcard $(FS_ROOT)/halls-actions/*/*.bin)
$(BUILD_DIR)/n5_halls_actions.elf: $(BUILD_DIR)/tests/n5_halls_actions.o $(ENGINE)

n5_halls_clock.z64: N64_ROM_TITLE = "MR64 Halls Clock"
n5_halls_clock.z64: $(BUILD_DIR)/halls-clock.dfs
$(BUILD_DIR)/halls-clock.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/halls-clock
$(BUILD_DIR)/halls-clock.dfs: $(wildcard $(FS_ROOT)/halls-clock/*)
$(BUILD_DIR)/n5_halls_clock.elf: $(BUILD_DIR)/tests/n5_halls_clock.o $(ENGINE)

n5_halls_throws.z64: N64_ROM_TITLE = "MR64 Halls Throws"
n5_halls_throws.z64: $(BUILD_DIR)/halls-throws.dfs
$(BUILD_DIR)/halls-throws.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/halls-throws
$(BUILD_DIR)/halls-throws.dfs: $(wildcard $(FS_ROOT)/halls-throws/*)
$(BUILD_DIR)/n5_halls_throws.elf: $(BUILD_DIR)/tests/n5_halls_throws.o $(ENGINE)

n5_halls_light.z64: N64_ROM_TITLE = "MR64 Halls Lights"
n5_halls_light.z64: $(BUILD_DIR)/halls-light.dfs
$(BUILD_DIR)/halls-light.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/halls-light
$(BUILD_DIR)/halls-light.dfs: $(wildcard $(FS_ROOT)/halls-light/*)
$(BUILD_DIR)/n5_halls_light.elf: $(BUILD_DIR)/tests/n5_halls_light.o $(ENGINE)
n5_light_messages.z64: N64_ROM_TITLE = "MR64 Light Messages"
n5_light_messages.z64: $(BUILD_DIR)/light-messages.dfs
$(BUILD_DIR)/light-messages.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/light-messages
$(BUILD_DIR)/light-messages.dfs: $(wildcard $(FS_ROOT)/light-messages/*)
$(BUILD_DIR)/n5_light_messages.elf: $(BUILD_DIR)/tests/n5_light_messages.o $(ENGINE)
n5_scene_lights.z64: $(BUILD_DIR)/scene-lights.dfs
$(BUILD_DIR)/scene-lights.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/scene-lights
$(BUILD_DIR)/scene-lights.dfs: $(wildcard $(FS_ROOT)/scene-lights/*)
$(BUILD_DIR)/n5_scene_lights.elf: $(BUILD_DIR)/tests/n5_scene_lights.o $(ENGINE)
n5_scene_lit_room.z64: N64_ROM_TITLE = "MR64 Scene Lit Room"
n5_scene_lit_room.z64: $(BUILD_DIR)/scene-lit-room.dfs
$(BUILD_DIR)/scene-lit-room.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/scene-lit-room
$(BUILD_DIR)/scene-lit-room.dfs: $(wildcard $(FS_ROOT)/scene-lit-room/*) $(wildcard $(FS_ROOT)/scene-lit-room/tex/*)
$(BUILD_DIR)/n5_scene_lit_room.elf: $(BUILD_DIR)/tests/n5_scene_lit_room.o $(ENGINE)
n5_color_program.z64: N64_ROM_TITLE = "MR64 Color Program"
n5_color_program.z64: $(BUILD_DIR)/color-program.dfs
$(BUILD_DIR)/color-program.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/color-program
$(BUILD_DIR)/color-program.dfs: $(wildcard $(FS_ROOT)/color-program/*)
$(BUILD_DIR)/n5_color_program.elf: $(BUILD_DIR)/tests/n5_color_program.o $(BUILD_DIR)/lights.o $(BUILD_DIR)/harness.o
n5_light_keys.z64: N64_ROM_TITLE = "MR64 Light Keys"
$(BUILD_DIR)/n5_light_keys.elf: $(BUILD_DIR)/tests/n5_light_keys.o $(BUILD_DIR)/lights.o $(BUILD_DIR)/harness.o
n5_sprite_view.z64: N64_ROM_TITLE = "MR64 Sprite View"
$(BUILD_DIR)/n5_sprite_view.elf: $(BUILD_DIR)/tests/n5_sprite_view.o $(BUILD_DIR)/particles.o $(BUILD_DIR)/camera.o $(BUILD_DIR)/harness.o $(BUILD_DIR)/lights.o
n5_continuous_particles.z64: N64_ROM_TITLE = "MR64 Continuous FX"
$(BUILD_DIR)/n5_continuous_particles.elf: $(BUILD_DIR)/tests/n5_continuous_particles.o $(BUILD_DIR)/particles.o $(BUILD_DIR)/snapshot.o $(BUILD_DIR)/harness.o $(BUILD_DIR)/lights.o

n5_continuous_pak.z64 n5_continuous_pak_reader.z64 n5_continuous_pak_fallback.z64: N64_ROM_TITLE = "MR64 Continuous Pak"
$(BUILD_DIR)/n5_continuous_pak.elf: $(BUILD_DIR)/tests/n5_continuous_pak.o $(BUILD_DIR)/particles.o $(BUILD_DIR)/snapshot.o $(BUILD_DIR)/harness.o $(BUILD_DIR)/lights.o $(BUILD_DIR)/pak.o
$(BUILD_DIR)/n5_continuous_pak_reader.elf: $(BUILD_DIR)/tests/n5_continuous_pak_reader.o $(BUILD_DIR)/particles.o $(BUILD_DIR)/snapshot.o $(BUILD_DIR)/harness.o $(BUILD_DIR)/lights.o $(BUILD_DIR)/pak.o
$(BUILD_DIR)/n5_continuous_pak_fallback.elf: $(BUILD_DIR)/tests/n5_continuous_pak_fallback.o $(BUILD_DIR)/particles.o $(BUILD_DIR)/snapshot.o $(BUILD_DIR)/harness.o $(BUILD_DIR)/lights.o $(BUILD_DIR)/pak.o
n5_point_force.z64: N64_ROM_TITLE = "MR64 Point force"
$(BUILD_DIR)/n5_point_force.elf: $(BUILD_DIR)/tests/n5_point_force.o $(ENGINE)
n5_timed_factory.z64: N64_ROM_TITLE = "MR64 Timed factory"
$(BUILD_DIR)/n5_timed_factory.elf: $(BUILD_DIR)/tests/n5_timed_factory.o $(ENGINE)

gridbounds: n5_grid_bounds.z64
n5_grid_bounds.z64: N64_ROM_TITLE = "MR64 Grid bounds"
$(BUILD_DIR)/n5_grid_bounds.elf: $(BUILD_DIR)/tests/n5_grid_bounds.o $(BUILD_DIR)/harness.o


n5_tri_query.z64: N64_ROM_TITLE = "MR64 Query check"
$(BUILD_DIR)/n5_tri_query.elf: $(BUILD_DIR)/tests/n5_tri_query.o $(ENGINE)

# Synthetic rendering regression: no retail assets or DFS payload.
n5_render.z64: N64_ROM_TITLE = "MR64 Render check"
$(BUILD_DIR)/n5_render.elf: $(BUILD_DIR)/tests/n5_render.o $(ENGINE)

n4_ac_pacing.z64: N64_ROM_TITLE = "MR64 Temple AC pacing"
n4_ac_pacing.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_ac_pacing.elf: $(BUILD_DIR)/tests/n4_ac_pacing.o $(ENGINE)

n4_ac_catchup.z64: N64_ROM_TITLE = "MR64 Temple AC catchup"
n4_ac_catchup.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_ac_catchup.elf: $(BUILD_DIR)/tests/n4_ac_catchup.o $(ENGINE)

n4_ac_profile.z64: N64_ROM_TITLE = "MR64 Temple AC profile"
n4_ac_catchup_profile.z64: N64_ROM_TITLE = "MR64 Catchup profile"
n4_ac_profile.z64 n4_ac_catchup_profile.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n4_ac_profile.z64 n4_ac_catchup_profile.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_ac_catchup_profile.elf: $(BUILD_DIR)/tests/n4_ac_catchup_profile.o $(BUILD_DIR)/profile.o $(ENGINE)
$(BUILD_DIR)/n4_ac_profile.elf: $(BUILD_DIR)/tests/n4_ac_profile.o $(BUILD_DIR)/profile.o $(ENGINE)

n4_idle.z64: N64_ROM_TITLE = "MR64 Temple live idle"
n4_idle.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_idle.elf: $(BUILD_DIR)/tests/n4_idle.o $(ENGINE)

n4_idle_feet.z64: N64_ROM_TITLE = "MR64 Temple resting feet"
n4_idle_feet.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_idle_feet.elf: $(BUILD_DIR)/tests/n4_idle_feet.o $(ENGINE)

n4_early.z64: N64_ROM_TITLE = "MR64 Temple early live"
n4_early.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_early.elf: $(BUILD_DIR)/tests/n4_early.o $(ENGINE)

# Synthetic shared model / per-instance node matrix regression.
n5_model_block.z64: N64_ROM_TITLE = "MR64 Shared model"
$(BUILD_DIR)/n5_model_block.elf: $(BUILD_DIR)/tests/n5_model_block.o $(ENGINE)

n5_hud.z64: N64_ROM_TITLE = "MR64 HUD equivalence"
$(BUILD_DIR)/n5_hud.elf: $(BUILD_DIR)/tests/n5_hud.o $(BUILD_DIR)/tests/hud_reference.o $(ENGINE)

# Synthetic temporary allocation; no game assets or DFS payload.
n5_memory_pulse.z64: N64_ROM_TITLE = "MR64 Heap pulse"
n5_memory_pulse.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
$(BUILD_DIR)/n5_memory_pulse.elf: $(BUILD_DIR)/tests/n5_memory_pulse.o $(BUILD_DIR)/profile.o $(ENGINE)

# Synthetic independently packed adjacent rooms; production matrix binding.
n5_room_seam.z64: N64_ROM_TITLE = "MR64 Room seam"
$(BUILD_DIR)/n5_room_seam.elf: $(BUILD_DIR)/tests/n5_room_seam.o $(ENGINE)

# Lossless packing comparison through both actual ROM/RSP streaming paths.
n5_effect_pairs.z64: N64_ROM_TITLE = "MR64 Effects parity"
n5_effect_pairs.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_effect_pairs.elf: $(BUILD_DIR)/tests/n5_effect_pairs.o $(BUILD_DIR)/harness.o

# Asset-free large scene persistence and malformed compact-mask checks.
n5_scene_compact_save.z64: N64_ROM_TITLE = "MR64 Compact Lights"
n5_scene_compact_save.z64: $(BUILD_DIR)/scene-compact.dfs
$(BUILD_DIR)/scene-compact.dfs: N64_MKDFS_ROOT = $(FS_ROOT)/scene-compact
$(BUILD_DIR)/scene-compact.dfs: $(wildcard $(FS_ROOT)/scene-compact/*)
$(BUILD_DIR)/n5_scene_compact_save.elf: $(BUILD_DIR)/tests/n5_scene_compact_save.o $(ENGINE)

n5_vertical_rope.z64: N64_ROM_TITLE = "MR64 Vertical rope"
$(BUILD_DIR)/n5_vertical_rope.elf: $(BUILD_DIR)/tests/n5_vertical_rope.o $(ENGINE)

n5_path_direction.z64: N64_ROM_TITLE = "MR64 Path direction"
$(BUILD_DIR)/n5_path_direction.elf: $(BUILD_DIR)/tests/n5_path_direction.o $(ENGINE)

n5_path_bounce.z64: N64_ROM_TITLE = "MR64 Parabolic bounce"
$(BUILD_DIR)/n5_path_bounce.elf: $(BUILD_DIR)/tests/n5_path_bounce.o $(ENGINE)

n5_movable_force.z64: N64_ROM_TITLE = "MR64 Movable forces"
$(BUILD_DIR)/n5_movable_force.elf: $(BUILD_DIR)/tests/n5_movable_force.o $(ENGINE)

n5_cat_av.z64: N64_ROM_TITLE = "MR64 Cat Caves AV"
n5_cat_av.z64: N64_LDFLAGS += --wrap=sbrk --wrap=sbrk_top --wrap=malloc --wrap=calloc --wrap=realloc --wrap=memalign
n5_cat_av.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_cat_av.elf: $(BUILD_DIR)/tests/n5_cat_av.o $(BUILD_DIR)/profile.o $(BUILD_DIR)/av_capture.o $(ENGINE)

# Exact scalar contribution reuse; ordinary scene rendering is checked separately.
n5_light_cache.z64: N64_ROM_TITLE = "MR64 Light cache"
$(BUILD_DIR)/n5_light_cache.elf: $(BUILD_DIR)/tests/n5_light_cache.o $(ENGINE)

n5_prepared_lights.z64: N64_ROM_TITLE = "MR64 Prepared lights"
$(BUILD_DIR)/n5_prepared_lights.elf: $(BUILD_DIR)/tests/n5_prepared_lights.o $(ENGINE)

n4_previous_pak.z64: N64_ROM_TITLE = "MR64 Prior Temple"
n4_previous_pak.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_previous_pak.elf: $(BUILD_DIR)/tests/n4_previous_pak.o $(ENGINE)

n4_hud_feedback.z64: N64_ROM_TITLE = "MR64 HUD feedback"
n4_hud_feedback.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_hud_feedback.elf: $(BUILD_DIR)/tests/n4_hud_feedback.o $(ENGINE)

n4_live_finish.z64 n4_treasure_finish.z64 n4_entrance_treasure_finish.z64 n4_james_finish.z64 n4_lift_gems_finish.z64 n4_perfect_finish.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_perfect_finish.elf: $(BUILD_DIR)/tests/n4_perfect_finish.o $(ENGINE)
$(BUILD_DIR)/n4_lift_gems_finish.elf: $(BUILD_DIR)/tests/n4_lift_gems_finish.o $(ENGINE)
$(BUILD_DIR)/n4_james_finish.elf: $(BUILD_DIR)/tests/n4_james_finish.o $(ENGINE)
$(BUILD_DIR)/n4_entrance_treasure_finish.elf: $(BUILD_DIR)/tests/n4_entrance_treasure_finish.o $(ENGINE)
$(BUILD_DIR)/n4_treasure_finish.elf: $(BUILD_DIR)/tests/n4_treasure_finish.o $(ENGINE)
$(BUILD_DIR)/n4_live_finish.elf: $(BUILD_DIR)/tests/n4_live_finish.o $(ENGINE)

n4_pak_feedback.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_pak_feedback.elf: $(BUILD_DIR)/tests/n4_pak_feedback.o $(ENGINE)

n4_frontend.z64: N64_ROM_TITLE = "MR64 Frontend checks"
n4_frontend.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n4_frontend.elf: $(BUILD_DIR)/tests/n4_frontend.o $(ENGINE)

n5_lair_timeline.z64: N64_ROM_TITLE = "MR64 Lair timeline"
n5_lair_timeline.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_lair_timeline.elf: $(BUILD_DIR)/tests/n5_lair_timeline.o $(BUILD_DIR)/harness.o $(BUILD_DIR)/animation.o

n5_lair_mines.z64: N64_ROM_TITLE = "MR64 Lair mines"
n5_lair_mines.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_lair_mines.elf: $(BUILD_DIR)/tests/n5_lair_mines.o $(ENGINE)

n5_dragonfly_play.z64: N64_ROM_TITLE = "Dragonfly Dungeon"
n5_dragonfly_play.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_dragonfly_play.elf: $(BUILD_DIR)/tests/n5_dragonfly_play.o $(ENGINE)

n5_level_play.z64: N64_ROM_TITLE = "MR64 Campaign Level"
n5_level_play.z64: $(BUILD_DIR)/t1.dfs
$(BUILD_DIR)/n5_level_play.elf: $(BUILD_DIR)/tests/n5_level_play.o $(ENGINE)
