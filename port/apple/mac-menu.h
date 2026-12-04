#pragma once

#include <SDL3/SDL.h>

// The Mac game window's ••• menu. AppKit calls run on the main thread, like the
// host's frame loop, which applies the chosen action on its next pass.
enum class MacMenuAction : int { None, Pause, Smooth, FullScreen, Quit };

struct MacMenuState {
    bool live = false;       // gameplay, with no original menu open
    bool controller = false;
    bool smooth = false;
    bool fullscreen = false;
    bool captured = false;   // the pointer belongs to the game
};

void montezuma_mac_menu_update(SDL_Window *window, const MacMenuState &state);
MacMenuAction montezuma_mac_menu_take_action();

bool montezuma_mac_balanced_view();
