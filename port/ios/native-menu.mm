#import <UIKit/UIKit.h>

#include "native-menu.h"
#include "native-launcher.h"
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
MonteMenuButton *button;
MonteLauncherView *launcher_view;
SDL_Window *current_window;
bool game;
bool menu_open, sheet_open;
int state = -1;
bool refresh_pending;
std::atomic<bool> menu_visible{false};
std::atomic<bool> layout_editing{false};
std::atomic<bool> focus_reset{false};

constexpr int kReady = 1 << 0;
constexpr int kAlways = 1 << 1;
constexpr int kAutoHide = 1 << 2;
constexpr int kRumble = 1 << 3;
constexpr int kController = 1 << 4;
constexpr int kSmooth = 1 << 5;
NSString *const volume_key = @"MontezumaMasterVolume";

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

UIMenu *make_menu();

UIMenu *audio_menu() {
    NSMutableArray<UIMenuElement *> *levels = [NSMutableArray new];
    constexpr int volumes[] = {0, 25, 50, 75, 100};
    for (int level : volumes) {
        NSString *label = level == 0 ? @"Muted" : [NSString stringWithFormat:@"%d%%", level];
        UIAction *item = [UIAction actionWithTitle:label image:nil identifier:nil
            handler:^(__kindof UIAction *) {
                [NSUserDefaults.standardUserDefaults setInteger:level forKey:volume_key];
                host_audio_set_master_volume(level);
                if (menu_open)
                    refresh_pending = true;
                else
                    dispatch_async(dispatch_get_main_queue(), ^{ button.menu = make_menu(); });
            }];
        item.state = master_volume() == level ? UIMenuElementStateOn : UIMenuElementStateOff;
        [levels addObject:item];
    }
    return group(@"Audio", @"speaker.wave.2", @[
        [UIMenu menuWithTitle:@"Master Volume" image:nil identifier:nil
            options:UIMenuOptionsDisplayInline | UIMenuOptionsSingleSelection children:levels]]);
}

UIAction *info(NSString *title, NSString *symbol, NSString *message) {
    return [UIAction actionWithTitle:title image:[UIImage systemImageNamed:symbol]
        identifier:nil handler:^(__kindof UIAction *) {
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
                    [alert addAction:[UIAlertAction actionWithTitle:@"Done"
                        style:UIAlertActionStyleCancel handler:^(__kindof UIAlertAction *) {
                            sheet_open = false;
                            reconcile();
                        }]];
                    [presenter presentViewController:alert animated:YES completion:nil];
                });
        }];
}

UIMenu *make_menu() {
    UIAction *guide = info(@"Control Guide", @"questionmark.circle",
        @"Move: walk forward, back, or strafe. Look: turn and tilt the camera.\n\n"
         "Jump, Punch, and Kick can be combined with movement.\n\n"
         "Underwater: the top of Move aims down and the bottom aims up. Hold Jump to swim.\n\n"
         "Pause opens the original game menu. "
         "Keys opens the name keypad and Enter confirms selections.");
    UIMenu *help = group(@"Help & Feedback", @"questionmark.circle", @[guide,
        info(@"About Montezuma’s Return!", @"info.circle",
             @"The original U.S. V1.29W game, running natively on Apple Silicon.")]);
    if (!game) {
        const bool ready = state & kReady;
        UIAction *primary = ready ? action(@"Start Game", @"play.fill", MonteMenuAction::StartGame) :
            action(@"Choose ISO in Files…", @"folder", MonteMenuAction::ImportDisc);
        UIMenu *data = group(@"Data & Saves", @"internaldrive", @[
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
            action(@"Configure…", @"gearshape", MonteMenuAction::ConfigureLauncher),
            data, help]];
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
        group(@"Touch Controls", @"hand.tap", @[
            action(@"Edit Layout…", @"hand.draw", MonteMenuAction::EditLayout), always, hide, feedback]),
        group(@"Controller", @"gamecontroller", @[
            action(state & kController ? @"Controller connected" : @"No controller connected",
                @"gamecontroller", MonteMenuAction::None, UIMenuElementAttributesDisabled)]),
        guide]);
    UIAction *smooth = action(@"Smooth Scaling", @"viewfinder", MonteMenuAction::Display);
    smooth.state = state & kSmooth ? UIMenuElementStateOn : UIMenuElementStateOff;
    return [UIMenu menuWithTitle:@"Montezuma’s Return!" children:@[
        action(@"Pause / Resume Game", @"pause.fill", MonteMenuAction::PauseGame),
        controls, group(@"Display", @"display", @[smooth]), audio_menu(), help,
        action(@"Stop Game", @"stop.fill", MonteMenuAction::StopGame, UIMenuElementAttributesDestructive)]];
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
    if (phase_changed && game)
        host_audio_set_master_volume(master_volume());
    current_window = window;
    if (!button) {
        button = [MonteMenuButton buttonWithType:UIButtonTypeCustom];
        button.accessibilityIdentifier = @"montezuma.menu";
        button.accessibilityLabel = @"Menu";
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
        UIColor *amber = [UIColor colorWithRed:.98 green:.76 blue:.41 alpha:1];
        configuration.baseForegroundColor = amber;
        configuration.contentInsets = NSDirectionalEdgeInsetsZero;
        configuration.cornerStyle = UIButtonConfigurationCornerStyleCapsule;
        UIBackgroundConfiguration *background = [UIBackgroundConfiguration clearConfiguration];
        background.backgroundColor = [UIColor colorWithRed:.12 green:.09 blue:.12 alpha:0.89];
        background.cornerRadius = 22.0;
        background.strokeColor = [amber colorWithAlphaComponent:.44];
        background.strokeWidth = 1.0;
        configuration.background = background;
        button.automaticallyUpdatesConfiguration = NO;
        button.configuration = configuration;
        button.tintColor = amber;
        [parent addSubview:button];
    }
    if (button.superview != parent)
        [parent addSubview:button];
    if (!CGRectEqualToRect(button.frame, frame))
        button.frame = frame;
    if (state != settings || phase_changed || !button.menu) {
        state = settings;
        if (menu_open)
            refresh_pending = true;
        else
            button.menu = make_menu();
    }
}
} // namespace

void montezuma_menu_launcher(SDL_Window *window, const MonteLauncherPresentation &presentation) {
    UIView *view = controller(window).view;
    if (!view)
        return;
    const UIEdgeInsets safe = view.safeAreaInsets;
    update(window, false, presentation.stage == MonteLauncherStage::Ready ? kReady : 0,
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
                         bool auto_hide, bool touch_feedback, bool controller_connected, bool smooth) {
    int settings = (always_show ? kAlways : 0) | (auto_hide ? kAutoHide : 0)
        | (touch_feedback ? kRumble : 0) | (controller_connected ? kController : 0)
        | (smooth ? kSmooth : 0);
    update(window, true, settings, CGRectMake(x, y, 44, 44));
    button.hidden = layout_editing.load();
}

void montezuma_menu_remove(SDL_Window *window) {
    if (window != current_window)
        return;
    [button removeFromSuperview];
    button = nil;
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

void montezuma_menu_set_layout_editing(bool editing) {
    if (layout_editing.exchange(editing) == editing)
        return;
    boot_pause_guest_clock(BootGuestPause::LayoutEditor, editing);
    if (editing)
        focus_reset.store(true);
    button.hidden = editing;
    reconcile();
}

bool montezuma_game_ui_holds_game() {
    return montezuma_menu_visible() || layout_editing.load();
}

bool montezuma_menu_take_focus_reset() {
    return focus_reset.exchange(false);
}
