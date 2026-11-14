#pragma once

#include <algorithm>
#include <cmath>

namespace montezuma_mobile {

enum class View { Balanced, Fill, Original };

struct Rect { double x, y, w, h; };
struct Scene { Rect source, destination; };

// The original 3D window inside each software mode's border, measured from
// retail frames. It is the same share of the screen in every mode.
inline const Rect *scene_rect(int width, int height) {
    static constexpr struct { int w, h; Rect scene; } modes[] = {
        {320, 200, {56, 36, 205, 128}},
        {640, 480, {114, 85, 411, 310}},
        {800, 600, {142, 106, 516, 388}},
    };
    for (const auto &mode : modes)
        if (mode.w == width && mode.h == height)
            return &mode.scene;
    return nullptr;
}

inline bool supported(int width, int height) {
    return scene_rect(width, height) != nullptr;
}

inline int portrait_height(int width, int available) {
    return std::min(int(std::lround(width * .82)), available);
}

inline int portrait_header(int width) {
    return int(std::lround(width * .118));
}

inline Scene compose(int width, int height, bool portrait, View view, int frame_w, int frame_h) {
    const Rect *found = scene_rect(frame_w, frame_h);
    const Rect scene = found ? *found : *scene_rect(320, 200);
    const double scene_x = scene.x, scene_y = scene.y, scene_w = scene.w, scene_h = scene.h;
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
