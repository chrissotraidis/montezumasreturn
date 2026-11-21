// Keep the frequently traversed body/bone/curve call chain together on N64.
// The pinned linker collects plain .text before per-function .text.* sections.
// This placement reduces instruction-cache conflicts without changing the math.
#pragma once

#ifdef N64
#define MR64_POSE_TEXT __attribute__((section(".text")))
#else
#define MR64_POSE_TEXT
#endif
