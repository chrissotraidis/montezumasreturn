// Test harness shared by every N64 test ROM: log lines, frame dumps and
// the end-of-run marker read by scripts/n64/run_ares.py.
#pragma once
#include <libdragon.h>

void harness_init(const char *name);
// Writes the surface as MR64FB lines when the frame number was requested
// with harness_dump_at. Call after rdpq_detach_wait and before showing.
void harness_frame(const surface_t *surface);
void harness_dump_at(uint32_t frame);
uint32_t harness_frame_number(void);
// True if the current frame is one to dump (then pass its surface to harness_frame).
bool harness_wants_dump(void);
// Deferred capture: retain the completed framebuffer during play and dump later.
void harness_dump_saved(const surface_t *surface, uint32_t frame);
__attribute__((noreturn)) void harness_done(const char *result);
