#import <UIKit/UIKit.h>

#include "native-menu.h"
#include "native-launcher.h"
#include "montezuma-detail.h"
#include "audio.h"
#include "boot.h"
#include <atomic>

@interface MonteMenuButton : UIButton
@property(nonatomic, copy) void (^menuVisibility)(BOOL);
@end

@implementation MonteMenuButton
- (void)contextMenuInteraction:(UIContextMenuInteraction *)interaction
    willDisplayMenuForConfiguration:(UIContextMenuConfiguration *)configuration
    animator:(id<UIContextMenuInteractionAnimating>)animator {
    if (self.menuVisibility)
        self.menuVisibility(YES);
    [super contextMenuInteraction:interaction willDisplayMenuForConfiguration:configuration animator:animator];
}
- (void)contextMenuInteraction:(UIContextMenuInteraction *)interaction
    willEndForConfiguration:(UIContextMenuConfiguration *)configuration
    animator:(id<UIContextMenuInteractionAnimating>)animator {
    [super contextMenuInteraction:interaction willEndForConfiguration:configuration animator:animator];
    // UIKit does not always complete the dismissal animation on iPad.
    if (self.menuVisibility)
        self.menuVisibility(NO);
}
@end

namespace {
using montezuma_mobile::View;
MonteMenuButton *button;
UIButton *start_button;
MonteLauncherView *launcher_view;
SDL_Window *current_window;
bool game;
bool menu_open, sheet_open;
int state = -1;
bool refresh_pending;
bool start_allowed;
std::atomic<View> game_view{View::Balanced};
std::atomic<bool> menu_visible{false};
std::atomic<bool> layout_editing{false};
std::atomic<bool> focus_reset{false};

constexpr int kReady = 1 << 0;
constexpr int kAlways = 1 << 1;
constexpr int kAutoHide = 1 << 2;
constexpr int kRumble = 1 << 3;
constexpr int kController = 1 << 4;
constexpr int kSmooth = 1 << 5;
constexpr int kWide = 1 << 6;
NSString *const volume_key = @"MontezumaMasterVolume";
NSString *const view_key = @"MontezumaGameView";

UIMenu *make_menu();

void refresh_menu() {
    if (menu_open)
        refresh_pending = true;
    else
        dispatch_async(dispatch_get_main_queue(), ^{ button.menu = make_menu(); });
}

UIViewController *controller(SDL_Window *window) {
    UIWindow *native = (__bridge UIWindow *)SDL_GetPointerProperty(
        SDL_GetWindowProperties(window), SDL_PROP_WINDOW_UIKIT_WINDOW_POINTER, nullptr);
    return native.rootViewController;
}

void reconcile() {
    const bool visible = menu_open || sheet_open;
    if (menu_visible.exchange(visible) != visible && visible && game)
        focus_reset.store(true);
    if (game) {
        boot_pause_guest_clock(BootGuestPause::NativeMenu, visible);
        const bool active = UIApplication.sharedApplication.applicationState == UIApplicationStateActive;
        host_audio_pause(visible || layout_editing.load() || !active);
    }
}

void send_action(MonteMenuAction id) {
    SDL_Event event{};
    event.type = SDL_EVENT_USER;
    event.user.code = MonteMenuEvent;
    event.user.windowID = current_window ? SDL_GetWindowID(current_window) : 0;
    event.user.data1 = reinterpret_cast<void *>(static_cast<intptr_t>(id));
    SDL_PushEvent(&event);
}

UIAction *action(NSString *title, NSString *symbol, MonteMenuAction id,
                 UIMenuElementAttributes attributes = UIMenuElementAttributes(0)) {
    UIAction *item = [UIAction actionWithTitle:title image:[UIImage systemImageNamed:symbol]
        identifier:nil handler:^(__kindof UIAction *) {
            if (id != MonteMenuAction::None)
                send_action(id);
        }];
    item.attributes = attributes;
    return item;
}

UIMenu *group(NSString *title, NSString *symbol, NSArray<UIMenuElement *> *children) {
    return [UIMenu menuWithTitle:title image:[UIImage systemImageNamed:symbol] identifier:nil
        options:0 children:children];
}

int master_volume() {
    NSUserDefaults *settings = NSUserDefaults.standardUserDefaults;
    if (![settings objectForKey:volume_key])
        return 100;
    const NSInteger value = [settings integerForKey:volume_key];
    return int(MIN(100, MAX(0, value)));
}

UIMenu *audio_menu() {
    NSMutableArray<UIMenuElement *> *levels = [NSMutableArray new];
    constexpr int volumes[] = {0, 25, 50, 75, 100};
    for (int level : volumes) {
        NSString *label = level == 0 ? @"Muted" : [NSString stringWithFormat:@"%d%%", level];
        UIAction *item = [UIAction actionWithTitle:label image:nil identifier:nil
            handler:^(__kindof UIAction *) {
                [NSUserDefaults.standardUserDefaults setInteger:level forKey:volume_key];
                host_audio_set_master_volume(level);
                refresh_menu();
            }];
        item.state = master_volume() == level ? UIMenuElementStateOn : UIMenuElementStateOff;
        [levels addObject:item];
    }
    return group(@"Audio", @"speaker.wave.2", @[
        [UIMenu menuWithTitle:@"Master Volume" image:nil identifier:nil
            options:UIMenuOptionsDisplayInline | UIMenuOptionsSingleSelection children:levels]]);
}

void show_message(NSString *title, NSString *message,
                  MonteMenuAction confirmation = MonteMenuAction::None) {
    if (!current_window)
        return;
    SDL_Window *owner = current_window;
    sheet_open = true;
    reconcile();
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 150 * NSEC_PER_MSEC),
        dispatch_get_main_queue(), ^{
            if (owner != current_window)
                return;
            UIViewController *presenter = controller(owner);
            if (!presenter || presenter.presentedViewController) {
                sheet_open = false;
                reconcile();
                return;
            }
            UIAlertController *alert = [UIAlertController alertControllerWithTitle:title
                message:message preferredStyle:UIAlertControllerStyleAlert];
            alert.overrideUserInterfaceStyle = UIUserInterfaceStyleDark;
            alert.view.tintColor = [UIColor colorWithRed:.98 green:.76 blue:.41 alpha:1];
            const bool confirm = confirmation != MonteMenuAction::None;
            [alert addAction:[UIAlertAction actionWithTitle:confirm ? @"Cancel" : @"Done"
                style:UIAlertActionStyleCancel handler:^(__kindof UIAlertAction *) {
                    sheet_open = false;
                    reconcile();
                }]];
            if (confirm)
                [alert addAction:[UIAlertAction actionWithTitle:@"Stop Game"
                    style:UIAlertActionStyleDestructive handler:^(__kindof UIAlertAction *) {
                        sheet_open = false;
                        reconcile();
                        send_action(confirmation);
                    }]];
            [presenter presentViewController:alert animated:YES completion:nil];
        });
}

UIAction *info(NSString *title, NSString *symbol, NSString *message,
               MonteMenuAction confirmation = MonteMenuAction::None) {
    UIAction *item = [UIAction actionWithTitle:title image:[UIImage systemImageNamed:symbol]
        identifier:nil handler:^(__kindof UIAction *) {
            show_message(title, message, confirmation);
        }];
    if (confirmation != MonteMenuAction::None)
        item.attributes = UIMenuElementAttributesDestructive;
    return item;
}

// The original renderer's own sizes. The game reads the choice when it starts,
// so a change made while playing offers to stop and restart.
UIMenu *detail_menu(NSString *title) {
    NSString *const names[] = {@"Original", @"Sharp", @"Sharpest"};
    NSString *const notes[] = {@"The 1998 look", @"Four times the pixels", @"The game’s largest mode"};
    NSMutableArray<UIMenuElement *> *choices = [NSMutableArray new];
    for (int i = 0; i < montezuma_detail::level_count; ++i) {
        const auto level = montezuma_detail::levels[i];
        NSString *name = names[i];
        UIAction *item = [UIAction actionWithTitle:name image:nil identifier:nil
            handler:^(__kindof UIAction *) {
                if (montezuma_detail::level() == i)
                    return;
                montezuma_detail::set_level(i);
                refresh_menu();
                if (game)
                    show_message([NSString stringWithFormat:@"%@ resolution next time", name],
                                 @"The game switches when it starts again. Stop now to switch? "
                                  "You keep your saves; progress since the last save in this level is lost.",
                                 MonteMenuAction::StopGame);
            }];
        item.subtitle = [NSString stringWithFormat:@"%d × %d · %@", level.width, level.height, notes[i]];
        item.state = montezuma_detail::level() == i ? UIMenuElementStateOn : UIMenuElementStateOff;
        [choices addObject:item];
    }
    return [UIMenu menuWithTitle:title image:[UIImage systemImageNamed:@"display"] identifier:nil
        options:UIMenuOptionsSingleSelection children:choices];
}

UIMenu *section(NSString *title, NSArray<UIMenuElement *> *children) {
    return [UIMenu menuWithTitle:title image:nil identifier:nil
        options:UIMenuOptionsDisplayInline children:children];
}

UIAction *frame_choice(NSString *title, NSString *symbol, NSString *subtitle, View view) {
    UIAction *item = [UIAction actionWithTitle:title image:[UIImage systemImageNamed:symbol]
        identifier:nil handler:^(__kindof UIAction *) {
            [NSUserDefaults.standardUserDefaults setInteger:int(view) forKey:view_key];
            game_view.store(view);
            refresh_menu();
        }];
    item.subtitle = subtitle;
    item.state = game_view.load() == view ? UIMenuElementStateOn : UIMenuElementStateOff;
    return item;
}

// The saved Game View, read when the menu first appears and at each start.
View saved_view() {
    NSUserDefaults *settings = NSUserDefaults.standardUserDefaults;
    const NSInteger saved = [settings objectForKey:view_key] ? [settings integerForKey:view_key]
        : ([settings boolForKey:@"MontezumaOriginalFrame"] ? int(View::Original) : int(View::Balanced));
    return saved == int(View::Original) ? View::Original :
        saved == int(View::Fill) ? View::Fill : View::Balanced;
}

// Full Width only differs from Balanced on a wide landscape screen.
bool wide_screen(UIView *view) {
    const int w = int(CGRectGetWidth(view.bounds)), h = int(CGRectGetHeight(view.bounds));
    const auto balanced = montezuma_mobile::compose(w, h, false, View::Balanced, 640, 480).destination;
    const auto fill = montezuma_mobile::compose(w, h, false, View::Fill, 640, 480).destination;
    return w > h && std::fabs(balanced.w - fill.w) + std::fabs(balanced.h - fill.h) > 8;
}

UIMenu *view_menu() {
    NSMutableArray<UIMenuElement *> *views = [NSMutableArray arrayWithObject:
        frame_choice(@"Balanced", @"rectangle.inset.filled",
                     @"Bigger scene, original HUD panels", View::Balanced)];
    if (state & kWide || game_view.load() == View::Fill)
        [views addObject:frame_choice(@"Full Width", @"arrow.up.left.and.arrow.down.right",
                                      @"Fill the screen, closer crop", View::Fill)];
    [views addObject:frame_choice(@"Original Frame", @"viewfinder",
                                  @"The whole 1998 screen with its border", View::Original)];
    return [UIMenu menuWithTitle:@"Game View · during play" image:nil identifier:nil
        options:UIMenuOptionsDisplayInline | UIMenuOptionsSingleSelection children:views];
}

UIMenu *make_menu() {
    UIAction *guide = info(@"Touch Control Guide…", @"questionmark.circle",
        @"The controls follow the Nintendo 64 layout. The stick walks and turns. "
         "The yellow C buttons strafe left or right, level the view (▲), and glance down (▼).\n\n"
         "A jumps, B kicks, and Z punches. "
         "The D-pad sends the original arrow keys. Hold an action while moving.\n\n"
         "Underwater: move the left stick up to dive or down to aim up. Hold A to swim.\n\n"
         "The red ▶ (Start) opens the original Pause menu. ••• opens settings, including "
         "Edit Layout. Tap a menu item to choose it.");
    UIAction *keyboard = info(@"Keyboard & Mouse…", @"keyboard",
        @"WASD moves and strafes. J jumps, K kicks, and L punches. The original keys still work.\n\n"
         "Click the game to capture the mouse, then move it to look. Left click punches, "
         "right click kicks, and middle click jumps. Esc opens Pause and releases the pointer.");
    UIAction *about = info(@"About Montezuma’s Return!", @"info.circle",
        @"The original U.S. V1.29W game, running natively on Apple Silicon.");
    UIAction *saving = info(@"Saving", @"checkmark.circle",
        @"The game saves by itself when you create a player, finish a level, reach a Boss "
         "Start checkpoint, or change its Options. A Saved notice appears each time.\n\n"
         "Stopping in the middle of a level keeps your last save.");
    if (!game) {
        const bool ready = state & kReady;
        UIAction *primary = ready ? action(@"Start Game", @"play.fill", MonteMenuAction::StartGame) :
            action(@"Choose ISO in Files…", @"folder", MonteMenuAction::ImportDisc);
        UIMenu *data = group(@"Game Data & Saves", @"internaldrive", @[
            group(@"Game Data", @"opticaldisc", @[
                action(ready ? @"Change Game Disc…" : @"Browse for a Game Disc…",
                    @"opticaldisc", MonteMenuAction::ImportDisc),
                info(@"About Game Discs", @"info.circle",
                     @"Choose the original U.S. retail V1.29W ISO in Files. You can browse Downloads, iCloud Drive, or external storage. Your ISO stays where you picked it, and changing discs keeps your saves.")]),
            group(@"Saves", @"tray.full", @[
                action(@"Share Saves…", @"square.and.arrow.up", MonteMenuAction::ExportSaves),
                action(@"Import Saves…", @"square.and.arrow.down", MonteMenuAction::ImportSaves)])]);
        return [UIMenu menuWithTitle:@"Montezuma’s Return!" children:@[
            primary,
            group(@"Display", @"display", @[detail_menu(@"Resolution"), view_menu()]),
            audio_menu(),
            data, group(@"Help & Feedback", @"questionmark.circle", @[guide, keyboard, saving, about])]];
    }
    UIAction *always = action(@"Always Show", @"hand.tap", MonteMenuAction::AlwaysShow);
    always.state = state & kAlways ? UIMenuElementStateOn : UIMenuElementStateOff;
    UIAction *hide = action(@"Auto-Hide", @"gamecontroller", MonteMenuAction::AutoHide,
        state & kAlways ? UIMenuElementAttributesDisabled : UIMenuElementAttributes(0));
    hide.subtitle = @"With your controller";
    hide.state = state & kAutoHide ? UIMenuElementStateOn : UIMenuElementStateOff;
    UIAction *feedback = action(@"Touch Feedback", @"waveform", MonteMenuAction::Rumble);
    feedback.state = state & kRumble ? UIMenuElementStateOn : UIMenuElementStateOff;
    UIMenu *controls = group(@"Controls", @"gamecontroller", @[
        section(@"Touch", @[
            action(@"Edit Layout…", @"hand.draw", MonteMenuAction::EditLayout), always, hide, feedback]),
        section(@"Controller", @[
            action(state & kController ? @"Controller connected" : @"No controller connected",
                @"gamecontroller", MonteMenuAction::None, UIMenuElementAttributesDisabled),
            info(@"Controller Buttons…", @"gamecontroller",
                 @"Left stick moves and strafes. Right stick looks around, and the view stays "
                  "where you leave it. Tap Y to level it; hold Left Trigger to glance down.\n\n"
                  "A or Right Bumper jumps. B or Right Trigger kicks. X punches. "
                  "Menu / Start opens Pause.\n\n"
                  "In menus, the left stick moves the cursor and the D-pad steps through items. "
                  "A chooses and B goes back.")])]);
    UIAction *smooth = action(@"Smooth Scaling", @"viewfinder", MonteMenuAction::Display);
    smooth.subtitle = @"Blend the pixels; off keeps them sharp";
    smooth.state = state & kSmooth ? UIMenuElementStateOn : UIMenuElementStateOff;
    UIMenu *display = group(@"Display", @"display", @[
        detail_menu(@"Resolution · next start"),
        view_menu(),
        section(@"", @[smooth])]);
    UIMenu *help = group(@"Help", @"questionmark.circle", @[guide, keyboard, saving,
        info(@"Saves & Disc", @"internaldrive",
             @"To share or import saves or change the game disc, stop the game and open "
              "Game Data & Saves from the launcher’s ••• menu."), about]);
    return [UIMenu menuWithTitle:@"Game" children:@[
        section(@"", @[action(@"Resume", @"play.fill", MonteMenuAction::None)]),
        section(@"Settings", @[display, controls, audio_menu()]),
        help,
        info(@"Stop Game…", @"stop.circle",
             @"Close the app and end the current session? Your existing saves are kept.",
             MonteMenuAction::StopGame)]];
}

void update(SDL_Window *window, bool running, int settings, CGRect frame) {
    UIView *parent = controller(window).view;
    if (!parent)
        return;
    if (current_window != window)
        montezuma_menu_remove(current_window);
    if (running && launcher_view) {
        [launcher_view removeFromSuperview];
        launcher_view = nil;
    }
    const bool phase_changed = game != running;
    game = running;
    if (phase_changed || !button)
        game_view.store(saved_view());
    if (phase_changed && game)
        host_audio_set_master_volume(master_volume());
    current_window = window;
    if (!button) {
        button = [MonteMenuButton buttonWithType:UIButtonTypeCustom];
        button.accessibilityIdentifier = @"montezuma.menu";
        button.accessibilityLabel = @"Menu";
        button.accessibilityHint = @"Opens display, controls and audio settings.";
        button.overrideUserInterfaceStyle = UIUserInterfaceStyleDark;
        button.showsMenuAsPrimaryAction = YES;
        button.changesSelectionAsPrimaryAction = NO;
        button.menuVisibility = ^(BOOL visible) {
            menu_open = visible;
            reconcile();
            if (!visible && refresh_pending) {
                refresh_pending = false;
                dispatch_async(dispatch_get_main_queue(), ^{ button.menu = make_menu(); });
            }
        };
        UIImageSymbolConfiguration *symbol = [UIImageSymbolConfiguration
            configurationWithPointSize:19.0 weight:UIImageSymbolWeightBold];
        UIButtonConfiguration *configuration = [UIButtonConfiguration plainButtonConfiguration];
        configuration.image = [UIImage systemImageNamed:@"ellipsis" withConfiguration:symbol];
        configuration.baseForegroundColor = UIColor.whiteColor;
        configuration.contentInsets = NSDirectionalEdgeInsetsZero;
        configuration.cornerStyle = UIButtonConfigurationCornerStyleCapsule;
        UIBackgroundConfiguration *background = [UIBackgroundConfiguration clearConfiguration];
        // Harkinian Pad's menu control, in the launcher and in play: the same
        // translucent dark circle and two-point light rim as the touch buttons.
        background.backgroundColor = [UIColor colorWithWhite:.04 alpha:.42];
        background.cornerRadius = 22.0;
        background.strokeColor = [UIColor colorWithWhite:1 alpha:.58];
        background.strokeWidth = 2.0;
        configuration.background = background;
        button.automaticallyUpdatesConfiguration = NO;
        button.configuration = configuration;
        button.tintColor = UIColor.whiteColor;
        [parent addSubview:button];
    }
    if (button.superview != parent)
        [parent addSubview:button];
    if (!CGRectEqualToRect(button.frame, frame)) {
        button.frame = frame;
        UIButtonConfiguration *configuration = button.configuration;
        configuration.background.cornerRadius = CGRectGetHeight(frame) / 2;
        button.configuration = configuration;
    }
    if (state != settings || phase_changed || !button.menu) {
        state = settings;
        if (menu_open)
            refresh_pending = true;
        else
            button.menu = make_menu();
    }
}

void update_start(UIView *parent, CGRect frame, bool can_start) {
    if (!parent)
        return;
    start_allowed = can_start;
    if (!start_button) {
        start_button = [UIButton buttonWithType:UIButtonTypeCustom];
        start_button.accessibilityIdentifier = @"montezuma.pause";
        start_button.accessibilityLabel = @"Start";
        start_button.accessibilityHint = @"Opens or closes the original pause menu.";
        // Harkinian Pad's Start: a red translucent circle marked ▶.
        UIButtonConfiguration *configuration = [UIButtonConfiguration plainButtonConfiguration];
        configuration.attributedTitle = [[NSAttributedString alloc] initWithString:@"▶"
            attributes:@{NSFontAttributeName: [UIFont systemFontOfSize:17 weight:UIFontWeightBold]}];
        configuration.baseForegroundColor = [UIColor colorWithWhite:1 alpha:.92];
        configuration.contentInsets = NSDirectionalEdgeInsetsZero;
        configuration.cornerStyle = UIButtonConfigurationCornerStyleCapsule;
        UIBackgroundConfiguration *background = [UIBackgroundConfiguration clearConfiguration];
        background.backgroundColor = [UIColor colorWithRed:.68 green:.12 blue:.16 alpha:.52];
        background.strokeColor = [UIColor colorWithWhite:1 alpha:.58];
        background.strokeWidth = 2.0;
        configuration.background = background;
        start_button.configuration = configuration;
        start_button.configurationUpdateHandler = ^(UIButton *b) {
            UIButtonConfiguration *c = b.configuration;
            c.background.backgroundColor = b.highlighted
                ? [UIColor colorWithRed:.94 green:.22 blue:.26 alpha:.88]
                : [UIColor colorWithRed:.68 green:.12 blue:.16 alpha:.52];
            b.configuration = c;
        };
        [start_button addAction:[UIAction actionWithHandler:^(__kindof UIAction *) {
            send_action(MonteMenuAction::PauseGame);
        }] forControlEvents:UIControlEventPrimaryActionTriggered];
    }
    if (start_button.superview != parent)
        [parent insertSubview:start_button belowSubview:button];
    if (!CGRectEqualToRect(start_button.frame, frame)) {
        start_button.frame = frame;
        UIButtonConfiguration *configuration = start_button.configuration;
        configuration.background.cornerRadius = CGRectGetHeight(frame) / 2;
        start_button.configuration = configuration;
    }
    start_button.hidden = !start_allowed || layout_editing.load();
}
} // namespace

void montezuma_menu_launcher(SDL_Window *window, const MonteLauncherPresentation &presentation) {
    UIView *view = controller(window).view;
    if (!view)
        return;
    const UIEdgeInsets safe = view.safeAreaInsets;
    update(window, false,
        (presentation.stage == MonteLauncherStage::Ready ? kReady : 0) | (wide_screen(view) ? kWide : 0),
        CGRectMake(CGRectGetWidth(view.bounds) - safe.right - 56, safe.top + 12, 44, 44));
    if (!launcher_view) {
        launcher_view = [[MonteLauncherView alloc] initWithAction:^(MonteMenuAction selected) {
            send_action(selected);
        }];
        launcher_view.frame = view.bounds;
        launcher_view.autoresizingMask = UIViewAutoresizingFlexibleWidth | UIViewAutoresizingFlexibleHeight;
        [view insertSubview:launcher_view belowSubview:button];
    }
    button.hidden = presentation.stage == MonteLauncherStage::Importing ||
                    presentation.stage == MonteLauncherStage::Message;
    [launcher_view presentState:presentation];
}

void montezuma_menu_game(SDL_Window *window, int x, int y, bool always_show,
                         bool auto_hide, bool touch_feedback, bool controller_connected,
                         bool smooth, bool can_start) {
    UIView *view = controller(window).view;
    const int w = int(CGRectGetWidth(view.bounds)), h = int(CGRectGetHeight(view.bounds));
    const UIEdgeInsets safe = view.safeAreaInsets;
    CGRect menu_frame = CGRectMake(x, y, 44, 44);
    CGRect start_frame = CGRectMake(x, y + 52, 44, 44);
    if (h > w && w > 0) {
        // Keep Start in the same place while the original pause screen
        // replaces the expanded view above it.
        const int top = int(view.safeAreaInsets.top);
        y = std::max(y, top + montezuma_mobile::portrait_height(w, h - top) + 12);
        menu_frame = CGRectMake(x, y, 44, 44);
        start_frame = CGRectMake(x, y + 52, 44, 44);
    } else if (w > 0) {
        // Harkinian Pad's landscape rules (harkinianpad docs/touch-controls-design.md):
        // a 44-point ••• at top centre on iPhone, a 38-point one in the upper-right
        // safe area on iPad, and Start beside the right rail at the accepted
        // layout's position within the safe area.
        const CGFloat sx = safe.left, sy = safe.top;
        const CGFloat sw = w - safe.left - safe.right, sh = h - safe.top - safe.bottom;
        if (h < 560) {
            menu_frame = CGRectMake(w * .5 - 22, sy + 8, 44, 44);
            start_frame = CGRectMake(sx + sw * .8453 - 22, sy + sh * .1522 - 22, 44, 44);
        } else {
            menu_frame = CGRectMake(w - safe.right - 38 - 8, sy + 8, 38, 38);
            start_frame = CGRectMake(sx + sw * .8664 - 27, sy + sh * .4663 - 27, 54, 54);
        }
    }
    int settings = (always_show ? kAlways : 0) | (auto_hide ? kAutoHide : 0) | (wide_screen(view) ? kWide : 0)
        | (touch_feedback ? kRumble : 0) | (controller_connected ? kController : 0)
        | (smooth ? kSmooth : 0);
    update(window, true, settings, menu_frame);
    button.hidden = layout_editing.load();
    update_start(button.superview, start_frame, can_start);
}

void montezuma_menu_remove(SDL_Window *window) {
    if (window != current_window)
        return;
    [button removeFromSuperview];
    button = nil;
    [start_button removeFromSuperview];
    start_button = nil;
    start_allowed = false;
    [launcher_view removeFromSuperview];
    launcher_view = nil;
    menu_open = sheet_open = refresh_pending = false;
    if (layout_editing.exchange(false))
        boot_pause_guest_clock(BootGuestPause::LayoutEditor, false);
    reconcile();
    current_window = nullptr;
    state = -1;
    game = false;
}

bool montezuma_menu_visible() {
    return menu_visible.load();
}

montezuma_mobile::View montezuma_menu_view() {
    return game_view.load();
}

void montezuma_menu_set_layout_editing(bool editing) {
    if (layout_editing.exchange(editing) == editing)
        return;
    boot_pause_guest_clock(BootGuestPause::LayoutEditor, editing);
    if (editing)
        focus_reset.store(true);
    button.hidden = editing;
    start_button.hidden = editing || !start_allowed;
    reconcile();
}

bool montezuma_game_ui_holds_game() {
    return montezuma_menu_visible() || layout_editing.load();
}

bool montezuma_menu_take_focus_reset() {
    return focus_reset.exchange(false);
}

void montezuma_note_save() {
    UIView *parent = current_window ? controller(current_window).view : nil;
    if (!parent)
        return;
    static UILabel *note;
    if (!note) {
        note = [UILabel new];
        note.text = @"✓  Saved";
        note.font = [UIFont systemFontOfSize:15 weight:UIFontWeightSemibold];
        note.textColor = [UIColor colorWithRed:1 green:.85 blue:.59 alpha:1];
        note.textAlignment = NSTextAlignmentCenter;
        note.backgroundColor = [UIColor colorWithWhite:.06 alpha:.86];
        note.layer.cornerRadius = 17;
        note.layer.masksToBounds = YES;
        note.layer.borderColor = [UIColor colorWithRed:1 green:.76 blue:.39 alpha:.55].CGColor;
        note.layer.borderWidth = 1;
        note.userInteractionEnabled = NO;
        note.accessibilityIdentifier = @"montezuma.saved";
    }
    if (note.superview != parent)
        [parent addSubview:note];
    // Bottom centre stays clear of the HUD panels and, on iPad, of both sticks.
    const CGFloat w = 112, h = 34;
    note.frame = CGRectMake((CGRectGetWidth(parent.bounds) - w) / 2,
                            CGRectGetHeight(parent.bounds) - parent.safeAreaInsets.bottom - h - 20, w, h);
    [note.layer removeAllAnimations];
    note.alpha = 0;
    [UIView animateWithDuration:.2 animations:^{ note.alpha = 1; } completion:^(BOOL) {
        [UIView animateWithDuration:.4 delay:1.4 options:0 animations:^{ note.alpha = 0; }
                         completion:nil];
    }];
}
