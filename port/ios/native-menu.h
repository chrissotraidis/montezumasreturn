#pragma once

#include <SDL3/SDL.h>
#include <cstdint>

enum class MonteMenuAction : int {
    None, StartGame, ImportDisc, ExportSaves, ImportSaves, ConfigureLauncher, QuitLauncher,
    Display, EditLayout, AlwaysShow, AutoHide, Rumble, PauseGame, StopGame
};

inline constexpr Sint32 MonteMenuEvent = 0x4d5a4d4e;

inline MonteMenuAction montezuma_menu_action(const SDL_Event &event) {
    return event.type == SDL_EVENT_USER && event.user.code == MonteMenuEvent
        ? static_cast<MonteMenuAction>(reinterpret_cast<intptr_t>(event.user.data1))
        : MonteMenuAction::None;
}

// The normal SDL launcher and game share a UIKit Menu button on their window.
// Layout is in UIKit points; the game can place it below the original HUD.
void montezuma_menu_launcher(SDL_Window *window, bool ready);
void montezuma_menu_game(SDL_Window *window, int x, int y, bool always_show,
                         bool auto_hide, bool touch_feedback, bool controller_connected, bool smooth);
void montezuma_menu_remove(SDL_Window *window);
bool montezuma_menu_visible();
bool montezuma_menu_take_focus_reset();
