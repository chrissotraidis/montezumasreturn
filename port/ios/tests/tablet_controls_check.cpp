// Run against the bundled layout and, optionally, a private pre-grouping save.
#include "host/controls/editor.h"
#include "host/controls/overlay.h"
#include "host/controls/router.h"

#include <cassert>
#include <fstream>
#include <iostream>

using namespace controls;

struct Sink : ControlsSink {
    std::set<int> held;
    void key(int code, bool down) override {
        if (down)
            held.insert(code);
        else
            held.erase(code);
    }
    void action(const std::string &) override {}
    void switch_layout(const std::string &) override {}
    void group_visibility_changed() override {}
    void tap() override {}
};

static void tap(Editor &editor, Rect r) {
    editor.finger_down(1, r.x + r.w / 2, r.y + r.h / 2);
    editor.finger_up(1);
}

static void tool(Editor &editor, Tool tool) {
    for (const auto &item : editor.toolbar())
        if (item.tool == tool)
            return tap(editor, item.rect);
    assert(false);
}

static void check(Layout layout, Screen screen) {
    Sink sink;
    Router router;
    router.set_layout(&layout, sink);
    router.set_screen(screen);
    router.set_enabled(true, sink);
    int pads = 0;
    for (int g = 0; g < int(layout.groups.size()); ++g) {
        const auto &group = layout.groups[g];
        if (!group.direction_pad())
            continue;
        ++pads;
        Rect box = group_rect(layout, g, screen);
        const int cell = box.w / 3;
        assert(box.w == box.h && group.controls.size() == 4);
        const char *arrows[] = {"Up", "Right", "Down", "Left"};
        const char *camera[] = {"PageUp", "X", "PageDown", "Z"};
        const auto names = group.id == "d-pad" ? arrows : camera;
        const int col[] = {1, 2, 1, 0}, row[] = {0, 1, 2, 1};
        for (int i = 0; i < 4; ++i) {
            const Rect r = control_rect(layout, g, i, screen);
            assert(r.w == cell && r.h == cell);
            assert(r.x == box.x + col[i] * cell && r.y == box.y + row[i] * cell);
            assert(router.finger_down(i, r.x + cell / 2, r.y + cell / 2, 0, sink));
            assert(sink.held == std::set<int>{scancode_from_name(names[i])});
            router.finger_up(i, 1, sink);
            assert(sink.held.empty());
        }
        // Holding two arrows must still send two distinct keys. Opening
        // the menu releases both and makes the entire group pass through.
        router.finger_down(1, box.x + cell * 1.5, box.y + cell / 2, 0, sink);
        router.finger_down(2, box.x + cell * 2.5, box.y + cell * 1.5, 0, sink);
        assert(sink.held.size() == 2);
        router.set_gameplay_hidden(true, sink);
        assert(sink.held.empty());
        assert(!router.finger_down(1, box.x + cell * 1.5, box.y + cell / 2, 0, sink));
        assert(make_view(layout, router, screen, 1).backdrops.empty());
        router.set_gameplay_hidden(false, sink);

        Editor editor;
        editor.set_screen(screen);
        editor.open(layout, Form::Tablet, false);
        // Drag by the top arrow, then resize from the empty center.
        int x = box.x + cell * 1.5, y = box.y + cell / 2;
        int dx = group.id == "d-pad" ? 80 : -80;
        editor.finger_down(1, x, y);
        editor.finger_motion(1, x + dx, y - 80);
        editor.finger_up(1);
        Rect moved = make_view(editor, screen).selected_pad;
        assert(moved.x == box.x + dx && moved.y == box.y - 80 && moved.w == box.w);
        tap(editor, moved);
        tool(editor, Tool::Larger);
        assert(group_rect(editor.layout(), g, screen).w > box.w);
        tool(editor, Tool::Smaller);
        assert(group_rect(editor.layout(), g, screen).w == box.w);
        editor.finger_down(1, x + dx, y - 80);
        editor.finger_down(2, x + dx + 100, y - 80);
        editor.finger_motion(2, x + dx + 125, y - 80);
        editor.finger_up(2);
        editor.finger_up(1);
        Rect resized = group_rect(editor.layout(), g, screen);
        assert(resized.w > box.w && resized.x + resized.w / 2 == moved.x + moved.w / 2);
        tool(editor, Tool::Done);
        assert(editor.take_save());
        Layout saved;
        std::string error;
        assert(parse_layout(write_layout(editor.layout()), &saved, &error));
        group_tablet_arrows(saved);
        assert(saved.groups.size() == layout.groups.size());
        Rect restored = group_rect(saved, g, screen);
        assert(restored.w == resized.w && restored.x == resized.x && restored.y == resized.y);
        editor.open(saved, Form::Tablet, true);
        tool(editor, Tool::Reset);
        assert(!editor.take_reset());
        tap(editor, editor.picker().back().rect);
        assert(!editor.take_reset());
        tool(editor, Tool::Cancel);
        assert(editor.take_cancel() && !editor.take_save());
        editor.open(saved, Form::Tablet, true);
        tool(editor, Tool::More);
        tap(editor, editor.picker().front().rect);
        assert(editor.picker().front().label == "Key");
        tool(editor, Tool::Reset);
        tap(editor, editor.picker().front().rect);
        assert(editor.take_reset());
    }
    assert(pads == 2);
}

int main(int argc, char **argv) {
    assert(argc >= 2);
    for (int i = 1; i < argc; ++i) {
        std::ifstream file(argv[i]);
        Layout layout;
        std::string error;
        assert(parse_layout(std::string(std::istreambuf_iterator<char>(file), {}), &layout, &error));
        group_tablet_arrows(layout);
        check(layout, {2732, 2048, 2, {0, 48, 2732, 1960}, {}});
        if (i == 1)
            check(layout, {2266, 1488, 2, {0, 48, 2266, 1400}, {}});
    }
    std::cout << "iPad controls passed\n";
}
