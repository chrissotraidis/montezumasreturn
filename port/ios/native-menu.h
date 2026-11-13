#pragma once

#include <SDL3/SDL.h>
#include <cstdint>
#include "mobile-framing.h"

enum class MonteMenuAction : int {
    None, StartGame, ImportDisc, ExportSaves, ImportSaves, ConfigureLauncher, QuitLauncher,
    Display, EditLayout, AlwaysShow, AutoHide, Rumble, PauseGame, StopGame,
    UseDetectedDisc, CancelImport, DismissLauncherMessage
};

enum class MonteLauncherStage { Missing, Ready, Damaged, Importing, Message };

struct MonteLauncherPresentation {
    MonteLauncherStage stage;
    const char *candidate = nullptr;
    const char *detail = nullptr;
    double progress = -1;
    bool can_cancel = false;
    MonteMenuAction focused = MonteMenuAction::None;
    bool can_retry_disc = false;
};

inline constexpr Sint32 MonteMenuEvent = 0x4d5a4d4e;

inline MonteMenuAction montezuma_menu_action(const SDL_Event &event) {
    return event.type == SDL_EVENT_USER && event.user.code == MonteMenuEvent
        ? static_cast<MonteMenuAction>(reinterpret_cast<intptr_t>(event.user.data1))
        : MonteMenuAction::None;
}

// The normal SDL launcher and game share a UIKit Menu button on their window.
// Layout is in UIKit points; the game can place it below the original HUD.
void montezuma_menu_launcher(SDL_Window *window, const MonteLauncherPresentation &presentation);
void montezuma_menu_game(SDL_Window *window, int x, int y, bool always_show,
                         bool auto_hide, bool touch_feedback, bool controller_connected,
                         bool smooth, bool can_start, bool modern_hud);
montezuma_mobile::View montezuma_menu_view();
void montezuma_menu_remove(SDL_Window *window);
bool montezuma_menu_visible();
void montezuma_menu_set_layout_editing(bool editing);
bool montezuma_game_ui_holds_game();
bool montezuma_menu_take_focus_reset();
