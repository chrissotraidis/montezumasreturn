#pragma once

#include <algorithm>
#include <cmath>

namespace montezuma_mobile {

// Space above the portrait game image for the 44-point Settings button
// and eight points of padding on either side.
inline constexpr int portrait_menu_strip = 60;

enum class View { Balanced, Fill, Original };

struct Rect { double x, y, w, h; };
struct Scene { Rect source, destination; };

// The original 3D window inside each software mode's border, measured from
// retail frames. It is the same share of the screen in every mode.
inline const Rect *scene_rect(int width, int height) {
    static constexpr struct { int w, h; Rect scene; } modes[] = {
        {320, 200, {56, 36, 205, 128}},
        {640, 480, {114, 85, 411, 310}},
        {800, 600, {140, 106, 516, 388}},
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
    // One pixel in from each side keeps the gold border out of the crop.
    const double scene_x = scene.x + 1, scene_y = scene.y + 1, scene_w = scene.w - 2,
        scene_h = scene.h - 2;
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

// The original HUD panels, cut from the game's own frame and laid over the
// enlarged scene: health and air bars, spare hats, treasures left and score.
// Rectangles are in 640 x 480 units; every mode draws them at the same share.
inline constexpr Rect hud_bars{14, 4, 262, 45}, hud_hats{12, 420, 200, 50},
    hud_treasure{361, 8, 53, 44}, hud_score{445, 6, 179, 51};
inline constexpr int hud_pieces = 4;

inline void hud(int width, int height, bool portrait, View view, int frame_w, int frame_h,
                Scene out[hud_pieces]) {
    const Rect pieces[hud_pieces] = {hud_bars, hud_hats, hud_treasure, hud_score};
    const Rect d = compose(width, height, portrait, view, frame_w, frame_h).destination;
    const double shorter = std::min(width, height);
    const double m = shorter * .02;
    double k, top;
    if (portrait) {
        const double header = d.y;
        k = std::min(header * .86 / 51, (width - 5 * m) / (262.0 + 53 + 179));
        top = (header - 51 * k) / 2;
    } else {
        k = height / 480.0 * .78;
        top = d.y + m;
    }
    const double left = portrait ? m : d.x + m;
    // The three-dot menu and Start sit at the top right when the scene
    // reaches the edge of a landscape screen.
    const double reserve = !portrait && d.x + d.w > width - shorter * .1 ? shorter * .085 : 0;
    const double right = (portrait ? width : d.x + d.w) - m - reserve;
    const double hats = .7 * k;
    const Rect place[hud_pieces] = {
        {left, top, 262 * k, 45 * k},
        portrait ? Rect{d.x + m, d.y + d.h - m - 50 * hats, 200 * hats, 50 * hats}
                 : Rect{left, top + 45 * k + m * .5, 200 * hats, 50 * hats},
        {right - 179 * k - m * .6 - 53 * k, top + 4 * k, 53 * k, 44 * k},
        {right - 179 * k, top, 179 * k, 51 * k},
    };
    for (int i = 0; i < hud_pieces; ++i) {
        const Rect &p = pieces[i];
        out[i] = {{p.x * frame_w / 640, p.y * frame_h / 480, p.w * frame_w / 640, p.h * frame_h / 480},
                  place[i]};
    }
}

} // namespace montezuma_mobile
