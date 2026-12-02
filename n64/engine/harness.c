#include "harness.h"

#define MAX_DUMPS 16

static uint32_t frame_number;
static uint32_t dumps[MAX_DUMPS];
static int dump_count;

void harness_init(const char *name) {
    debug_init_isviewer();
    debugf("MR64 BEGIN %s ram=%d\n", name, get_memory_size() >> 20);
}

void harness_dump_at(uint32_t frame) {
    for (int i=0;i<dump_count;++i) if (dumps[i]==frame) return;
    if (dump_count < MAX_DUMPS) dumps[dump_count++] = frame;
    else debugf("MR64 capture queue full frame=%lu\n",(unsigned long)frame);
}

uint32_t harness_frame_number(void) { return frame_number; }

void harness_dump_saved(const surface_t *s,uint32_t frame) {
    static const char hex[] = "0123456789abcdef";
    static char line[2 * 640 * 4 + 1];
    const int bpp = TEX_FORMAT_BITDEPTH(surface_get_format(s)) / 8;
    debugf("MR64FB BEGIN %lu %d %d %d\n", (unsigned long)frame, s->width, s->height, bpp);
    for (int y = 0; y < s->height; ++y) {
        const uint8_t *row = (const uint8_t *)s->buffer + y * s->stride;
        int n = 0;
        for (int i = 0; i < s->width * bpp; ++i) {
            line[n++] = hex[row[i] >> 4];
            line[n++] = hex[row[i] & 15];
        }
        line[n] = 0;
#ifdef MR64_SHORT_FRAME_ROWS
        // Some Android cores truncate an ISViewer message at 250 bytes.
        for (int offset=0;offset<n;offset+=192)
            debugf("MR64FB PART %d %d %.192s\n",y,offset/2,line+offset);
#else
        debugf("MR64FB %d %s\n", y, line);
#endif
    }
    debugf("MR64FB END %lu\n", (unsigned long)frame);
}

bool harness_wants_dump(void) {
    for (int i = 0; i < dump_count; ++i)
        if (dumps[i] == frame_number) return true;
    return false;
}

void harness_frame(const surface_t *surface) {
    // Requests bound pending captures, not the lifetime number of screenshots.
    for (int i=0;i<dump_count;) {
        if (dumps[i]>frame_number) { ++i; continue; }
        const uint32_t requested=dumps[i]; dumps[i]=dumps[--dump_count];
        if (requested==frame_number && surface) harness_dump_saved(surface,frame_number);
        else debugf("MR64 capture missed frame=%lu\n",(unsigned long)requested);
    }
    ++frame_number;
}

void harness_done(const char *result) {
    debugf("MR64 DONE %s frames=%lu\n", result, frame_number);
    for (;;) {}
}
