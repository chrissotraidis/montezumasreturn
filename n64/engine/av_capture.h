// Private proof recorder: real framebuffers and the actual mixed AI buffers.
#pragma once
#include <libdragon.h>
void av_init(void);
void av_request(int id,uint32_t tick,float stage);
bool av_frame_pending(void);
void av_frame(const surface_t *fb);
bool av_complete(void);
void av_dump(const char *const names[4]);
