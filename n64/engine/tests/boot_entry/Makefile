include $(N64_INST)/include/n64.mk

ifeq ($(MR64_FLOAT_CALLBACK),1)
N64_CFLAGS += -DMR64_FLOAT_CALLBACK
endif

callback.z64: N64_ROM_TITLE = "MR64 VI callback"
$(BUILD_DIR)/callback.elf: $(BUILD_DIR)/vi_callback.o
