#pragma once

#include <algorithm>
#include <cmath>

namespace montezuma_mobile {

inline constexpr int frame_width = 320, frame_height = 200;
inline constexpr double scene_x = 56, scene_y = 36, scene_w = 205, scene_h = 128;
enum class View { Balanced, Fill, Original };

inline bool supported(int width, int height) {
    return width == frame_width && height == frame_height;
}

inline int portrait_height(int width, int available) {
    return std::min(int(std::lround(width * .82)), available);
}

inline int portrait_header(int width) {
    return int(std::lround(width * .118));
}

struct Rect { double x, y, w, h; };
struct Scene { Rect source, destination; };

inline Scene compose(int width, int height, bool portrait, View view) {
    const int header = portrait ? std::min(portrait_header(width), height / 3) : 0;
    const int area_h = height - header;
    const double sx = width / scene_w, sy = area_h / scene_h;
    // Fill is still available, but on wide phones Balanced crops no more
    // than 8% of either axis and leaves the sides free for touch controls.
    const double scale = view == View::Fill || portrait ? std::max(sx, sy) :
        std::min(std::max(sx, sy), std::min(sx, sy) / .92);
    const double w = std::min(double(width), scene_w * scale);
    const double h = std::min(double(area_h), scene_h * scale);
    const double sw = w / scale, sh = h / scale;
    return {{scene_x + (scene_w - sw) / 2, scene_y + (scene_h - sh) / 2, sw, sh},
            {(width - w) / 2, header + (area_h - h) / 2, w, h}};
}

} // namespace montezuma_mobile
