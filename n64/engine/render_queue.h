#pragma once
#include <libdragon.h>

// Geometry buffers and HUD command blocks stay live until the queue passes
// their last use. The compatibility build observes completion on the RDP.
#ifdef MR64_RDP_COMPAT
typedef uint32_t render_fence_t;
void render_clear_depth(void);
render_fence_t render_fence_new(void);
void render_fence_wait(render_fence_t fence);
#else
typedef rspq_syncpoint_t render_fence_t;
#define render_clear_depth t3d_screen_clear_depth
#define render_fence_new rspq_syncpoint_new
#define render_fence_wait rspq_syncpoint_wait
#endif

// Mupen64Plus FZ can ignore the first RSP wake-up, so the FZ toolchain build
// repeats it while waiting. Kept as a macro on an existing source line so
// the standard cartridge's assertion line numbers, and bytes, are unchanged.
#ifdef LIBDRAGON_MR64_FZ_COMPAT
#define render_fz_kick() rspq_flush()
#else
#define render_fz_kick() ((void)0)
#endif

#include "fz_profile_hint.h"
