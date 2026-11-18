#pragma once
#include <stdbool.h>
#include <stdint.h>

bool music_init(const char *path, int rooms);
void music_room(int room);
void music_reset(void);
// Call throughout each game frame, including while waiting for a deadline.
void music_pump(void);
void music_report(void);
uint64_t music_frames(void);
// Drain/stop AI while blocking Controller Pak I/O holds play, then reopen it.
void music_io_hold(bool hold);
// Optional private capture of the actual stereo samples submitted to N64 AI.
void music_capture(int16_t *samples, uint32_t frames);
void music_capture_at(int16_t *samples, uint32_t frames, uint64_t start_frame);
void music_dump_capture(void);
typedef void (*music_pcm_sink_t)(const int16_t *, uint32_t, uint64_t, int);
void music_set_pcm_sink(music_pcm_sink_t sink);
// Transmit an already retained capture after playback/timing have stopped.
void music_dump_pcm(const int16_t *samples, uint32_t frames, int rate);
