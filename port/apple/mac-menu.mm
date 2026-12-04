#import <AppKit/AppKit.h>

#include "mac-menu.h"
#include "audio.h"
#include "boot.h"
#include "mac-disc.h"
#include "montezuma-detail.h"
#include <atomic>

namespace {
std::atomic<MacMenuAction> pending{MacMenuAction::None};
std::atomic<bool> balanced_view{true};
NSString *const original_frame_key = @"MontezumaOriginalFrame";
MacMenuState state;
SDL_Window *owner;
NSButton *button;
NSTitlebarAccessoryViewController *compact_menu;
NSMenu *popup;

// AppKit tracks menus and runs alerts inside the host event pump. Their
// lifetimes can overlap when a menu command opens a modal dialog.
unsigned modal_depth = 0;
void begin_modal() {
    if (modal_depth++ == 0) {
        boot_pause_guest_clock(BootGuestPause::NativeMenu, true);
        host_audio_pause(true);
    }
}
void end_modal() {
    if (--modal_depth == 0) {
        boot_pause_guest_clock(BootGuestPause::NativeMenu, false);
        host_audio_pause(false);
    }
}
NSModalResponse run_alert(NSAlert *alert) {
    NSWindow *previous = NSApp.keyWindow ?: NSApp.mainWindow;
    begin_modal();
    const NSModalResponse response = [alert runModal];
    // AppKit can close the alert leaving no key window. Return keyboard
    // and controller focus to the game if the player stayed in this app.
    if (NSApp.active && previous.visible && !previous.miniaturized &&
        (!NSApp.keyWindow || NSApp.keyWindow == alert.window))
        [previous makeKeyWindow];
    end_modal();
    return response;
}

NSString *const controller_help =
    @"Left stick moves and strafes. Right stick looks around, and the view stays where you "
     "leave it. Tap Y to level it; hold Left Trigger to glance down.\n\n"
     "A or Right Bumper jumps. B or Right Trigger kicks. X punches. Menu / Start opens Pause.\n\n"
     "In menus, the left stick moves the cursor and the D-pad steps through items. "
     "A chooses and B goes back.";
NSString *const keyboard_help =
    @"W and S move forward and back. A and D strafe. Space jumps, Left Shift punches, and C kicks.\n\n"
     "Click the game to capture the mouse, then move it to look. Left click punches and right click kicks. "
     "Esc opens Pause and releases the pointer.\n\n"
     "To change keys, open Pause and choose Controls.";
NSString *const detail_names[] = {@"Original", @"Sharp", @"Sharpest"};
NSString *const saving_help =
    @"The game saves by itself when you create a player, finish a level, reach a Boss Start "
     "checkpoint, or change its Options. A Saved notice appears each time.\n\n"
     "Quitting in the middle of a level keeps your last save.";
NSTextField *saved_note;

int master_volume() {
    NSNumber *stored = [NSUserDefaults.standardUserDefaults objectForKey:@"MontezumaMasterVolume"];
    return stored ? int(MAX(0, MIN(100, stored.integerValue))) : 100;
}

NSWindow *native_window(SDL_Window *window) {
    return (__bridge NSWindow *)SDL_GetPointerProperty(
        SDL_GetWindowProperties(window), SDL_PROP_WINDOW_COCOA_WINDOW_POINTER, nullptr);
}
} // namespace

// The overlay draws its own circular bezel. Native push-button alignment
// insets would shrink and offset its visible frame inside the safe area.
@interface MonteMacMenuButton : NSButton
@end
@implementation MonteMacMenuButton
- (NSEdgeInsets)alignmentRectInsets { return NSEdgeInsetsZero; }
@end

@interface MonteMacMenu : NSObject <NSMenuDelegate>
@end

@implementation MonteMacMenu
- (void)menuWillOpen:(NSMenu *)menu { begin_modal(); }
- (void)menuDidClose:(NSMenu *)menu { end_modal(); }
- (void)send:(NSMenuItem *)item {
    pending.store(static_cast<MacMenuAction>(item.tag));
}
- (void)explain:(NSMenuItem *)item {
    NSAlert *alert = [NSAlert new];
    alert.messageText = item.title;
    alert.informativeText = item.representedObject;
    run_alert(alert);
}
- (void)volume:(NSMenuItem *)item {
    [NSUserDefaults.standardUserDefaults setInteger:item.tag forKey:@"MontezumaMasterVolume"];
    host_audio_set_master_volume(int(item.tag));
}
- (void)gameView:(NSMenuItem *)item {
    const bool original = item.tag == 1;
    [NSUserDefaults.standardUserDefaults setBool:original forKey:original_frame_key];
    balanced_view.store(!original);
}
- (void)detail:(NSMenuItem *)item {
    if (int(item.tag) == montezuma_detail::level())
        return;
    montezuma_detail::set_level(int(item.tag));
    NSAlert *alert = [NSAlert new];
    alert.messageText = [NSString stringWithFormat:@"%@ resolution next time", detail_names[item.tag]];
    alert.informativeText = @"The game switches the next time you open Montezuma’s Return!. "
                             "Your saves are kept.";
    run_alert(alert);
}
- (void)quit:(NSMenuItem *)item {
    NSAlert *alert = [NSAlert new];
    alert.messageText = @"Quit Montezuma’s Return!?";
    alert.informativeText = @"Progress since your last save in the game is lost.";
    [alert addButtonWithTitle:@"Quit"];
    [alert addButtonWithTitle:@"Cancel"];
    if (run_alert(alert) == NSAlertFirstButtonReturn)
        pending.store(MacMenuAction::Quit);
}
- (void)changeDisc:(NSMenuItem *)item {
    montezuma_mac_disc_forget();
    NSAlert *alert = [NSAlert new];
    alert.messageText = @"Choose a disc next time";
    alert.informativeText = @"The next time you open Montezuma’s Return!, it asks for your disc image. "
                             "Your saves are kept.";
    run_alert(alert);
}
- (NSMenuItem *)item:(NSString *)title symbol:(NSString *)symbol action:(SEL)action tag:(NSInteger)tag {
    NSMenuItem *item = [[NSMenuItem alloc] initWithTitle:title action:action keyEquivalent:@""];
    item.target = self;
    item.tag = tag;
    if (symbol)
        item.image = [NSImage imageWithSystemSymbolName:symbol accessibilityDescription:nil];
    return item;
}
- (NSMenuItem *)info:(NSString *)title symbol:(NSString *)symbol text:(NSString *)text {
    NSMenuItem *item = [self item:title symbol:symbol action:@selector(explain:) tag:0];
    item.representedObject = text;
    return item;
}
- (NSMenuItem *)group:(NSString *)title symbol:(NSString *)symbol items:(NSArray<NSMenuItem *> *)items {
    NSMenuItem *item = [self item:title symbol:symbol action:nil tag:0];
    item.submenu = [[NSMenu alloc] initWithTitle:title];
    for (NSMenuItem *child in items)
        [item.submenu addItem:child];
    return item;
}
- (void)menuNeedsUpdate:(NSMenu *)menu {
    [menu removeAllItems];
    if (state.live) {
        [menu addItem:[self item:@"Pause Game" symbol:@"pause.fill" action:@selector(send:)
                             tag:NSInteger(MacMenuAction::Pause)]];
        [menu addItem:NSMenuItem.separatorItem];
    }
    NSMutableArray<NSMenuItem *> *display = [NSMutableArray new];
    NSMenuItem *balanced = [self item:@"Balanced" symbol:nil action:@selector(gameView:) tag:0];
    NSMenuItem *original = [self item:@"Original Frame" symbol:nil action:@selector(gameView:) tag:1];
    (balanced_view.load() ? balanced : original).state = NSControlStateValueOn;
    [display addObject:[self group:@"Game View" symbol:@"rectangle.expand.vertical"
                            items:@[balanced, original]]];
    NSMutableArray<NSMenuItem *> *resolutions = [NSMutableArray new];
    for (int i = 0; i < montezuma_detail::level_count; ++i) {
        const auto level = montezuma_detail::levels[i];
        NSMenuItem *choice = [self item:[NSString stringWithFormat:@"%@ — %d × %d", detail_names[i],
                                         level.width, level.height]
                                 symbol:nil action:@selector(detail:) tag:i];
        choice.state = montezuma_detail::level() == i ? NSControlStateValueOn : NSControlStateValueOff;
        [resolutions addObject:choice];
    }
    [display addObject:[self group:@"Resolution · next start" symbol:@"display" items:resolutions]];
    [display addObject:NSMenuItem.separatorItem];
    NSMenuItem *smooth = [self item:@"Smooth Scaling" symbol:@"viewfinder" action:@selector(send:)
                                tag:NSInteger(MacMenuAction::Smooth)];
    smooth.state = state.smooth ? NSControlStateValueOn : NSControlStateValueOff;
    NSMenuItem *fullscreen = [self item:@"Full Screen" symbol:@"arrow.up.left.and.arrow.down.right"
                                 action:@selector(send:) tag:NSInteger(MacMenuAction::FullScreen)];
    fullscreen.state = state.fullscreen ? NSControlStateValueOn : NSControlStateValueOff;
    [display addObjectsFromArray:@[smooth, fullscreen]];
    NSMenuItem *connected = [self item:state.controller ? @"Controller connected" : @"No controller connected"
                                symbol:@"gamecontroller" action:nil tag:0];
    connected.enabled = NO;
    [menu addItem:[self group:@"Display" symbol:@"display" items:display]];
    [menu addItem:[self group:@"Controls" symbol:@"gamecontroller" items:@[
        connected,
        [self info:@"Controller Buttons…" symbol:@"gamecontroller" text:controller_help],
        [self info:@"Keyboard & Mouse…" symbol:@"keyboard" text:keyboard_help]]]];
    NSMutableArray<NSMenuItem *> *audio = [NSMutableArray new];
    if (@available(macOS 14.0, *)) {
        [audio addObject:[NSMenuItem sectionHeaderWithTitle:@"Master Volume"]];
    } else {
        [audio addObject:[self item:@"Master Volume" symbol:nil action:nil tag:0]];
    }
    const int volume = master_volume();
    for (int level = 0; level <= 100; level += 25) {
        NSString *label = level ? [NSString stringWithFormat:@"%d%%", level] : @"Muted";
        NSMenuItem *item = [self item:label symbol:nil action:@selector(volume:) tag:level];
        item.state = volume == level ? NSControlStateValueOn : NSControlStateValueOff;
        [audio addObject:item];
    }
    [menu addItem:[self group:@"Audio" symbol:@"speaker.wave.2" items:audio]];
    [menu addItem:[self group:@"Help" symbol:@"questionmark.circle" items:@[
        [self item:@"Choose Another Disc…" symbol:@"opticaldisc" action:@selector(changeDisc:) tag:0],
        [self info:@"Saving" symbol:@"checkmark.circle" text:saving_help],
        [self info:@"About Montezuma’s Return!" symbol:@"info.circle"
              text:@"The original U.S. V1.29W game, running natively on Apple Silicon."]]]];
    [menu addItem:NSMenuItem.separatorItem];
    [menu addItem:[self item:@"Quit Montezuma’s Return!" symbol:@"stop.circle" action:@selector(quit:) tag:0]];
}
- (void)open:(NSButton *)sender {
    [self menuNeedsUpdate:popup];
    const NSRect rect = [sender.window convertRectToScreen:
        [sender convertRect:sender.bounds toView:nil]];
    const NSPoint below = NSMakePoint(NSMaxX(rect) - popup.size.width, NSMinY(rect) - 4);
    [popup popUpMenuPositioningItem:nil atLocation:below inView:nil];
}
@end

namespace {
MonteMacMenu *menu_target;

void install_menu_bar() {
    NSMenu *bar = NSApp.mainMenu;
    if (!bar || [bar itemWithTitle:@"Game"])
        return;
    NSMenuItem *game = [[NSMenuItem alloc] initWithTitle:@"Game" action:nil keyEquivalent:@""];
    game.submenu = [[NSMenu alloc] initWithTitle:@"Game"];
    game.submenu.delegate = menu_target;
    [bar insertItem:game atIndex:MIN(NSInteger(1), bar.numberOfItems)];
}

NSButton *make_button() {
    NSImageSymbolConfiguration *weight =
        [NSImageSymbolConfiguration configurationWithPointSize:15 weight:NSFontWeightBold];
    NSImage *image = [[NSImage imageWithSystemSymbolName:@"ellipsis" accessibilityDescription:@"Menu"]
        imageWithSymbolConfiguration:weight];
    NSButton *view = [MonteMacMenuButton buttonWithImage:image target:menu_target action:@selector(open:)];
    view.accessibilityIdentifier = @"montezuma.menu";
    view.accessibilityLabel = @"Menu";
    view.bordered = NO;
    view.contentTintColor = NSColor.whiteColor;
    view.toolTip = @"Display, controls, audio and help";
    view.wantsLayer = YES;
    view.layer.cornerRadius = 19;
    view.layer.backgroundColor = [NSColor colorWithWhite:.06 alpha:.72].CGColor;
    view.layer.borderColor = [NSColor colorWithWhite:1 alpha:.30].CGColor;
    view.layer.borderWidth = 1;
    view.translatesAutoresizingMaskIntoConstraints = NO;
    return view;
}
} // namespace

bool montezuma_mac_balanced_view() {
    return balanced_view.load();
}

void montezuma_mac_menu_update(SDL_Window *window, const MacMenuState &next) {
    state = next;
    NSWindow *native = window ? native_window(window) : nil;
    NSView *content = native.contentView;
    if (!content)
        return;
    if (!menu_target) {
        balanced_view.store(![NSUserDefaults.standardUserDefaults boolForKey:original_frame_key]);
        menu_target = [MonteMacMenu new];
        popup = [[NSMenu alloc] initWithTitle:@"Game"];
        popup.delegate = menu_target;
        button = make_button();
        host_audio_set_master_volume(master_volume());
    }
    install_menu_bar();
    // SDL's Metal view can be added after the button; keep the button on top.
    if (button.superview != content) {
        [content addSubview:button positioned:NSWindowAbove relativeTo:nil];
        [NSLayoutConstraint activateConstraints:@[
            [button.topAnchor constraintEqualToAnchor:content.safeAreaLayoutGuide.topAnchor constant:8],
            [button.trailingAnchor constraintEqualToAnchor:content.safeAreaLayoutGuide.trailingAnchor constant:-8],
            [button.widthAnchor constraintEqualToConstant:38],
            [button.heightAnchor constraintEqualToConstant:38]
        ]];
    } else if (content.subviews.lastObject != button) {
        [content addSubview:button positioned:NSWindowAbove relativeTo:nil];
    }
    // The rightmost score digits can sit within 46 points of the edge in
    // compact windows. Use the title bar there so both game views stay legible.
    const bool compact = !state.fullscreen && NSWidth(content.bounds) < 768;
    if (compact && !compact_menu) {
        NSButton *title_button = [NSButton buttonWithImage:button.image target:menu_target
                                                    action:@selector(open:)];
        title_button.accessibilityIdentifier = @"montezuma.menu";
        title_button.accessibilityLabel = button.accessibilityLabel;
        title_button.toolTip = button.toolTip;
        title_button.bezelStyle = NSBezelStyleTexturedRounded;
        title_button.frame = NSMakeRect(0, 0, 38, 24);
        compact_menu = [NSTitlebarAccessoryViewController new];
        compact_menu.layoutAttribute = NSLayoutAttributeRight;
        compact_menu.view = title_button;
        [native addTitlebarAccessoryViewController:compact_menu];
    }
    compact_menu.hidden = !compact || state.captured;
    owner = window;
    button.hidden = compact || state.captured;
}

MacMenuAction montezuma_mac_menu_take_action() {
    return pending.exchange(MacMenuAction::None);
}

void montezuma_note_save() {
    NSView *content = owner ? native_window(owner).contentView : nil;
    if (!content)
        return;
    if (!saved_note) {
        saved_note = [NSTextField labelWithString:@"✓  Saved"];
        saved_note.font = [NSFont systemFontOfSize:14 weight:NSFontWeightSemibold];
        saved_note.textColor = [NSColor colorWithRed:1 green:.85 blue:.59 alpha:1];
        saved_note.alignment = NSTextAlignmentCenter;
        saved_note.wantsLayer = YES;
        saved_note.layer.backgroundColor = [NSColor colorWithWhite:.06 alpha:.86].CGColor;
        saved_note.layer.cornerRadius = 15;
        saved_note.layer.borderColor = [NSColor colorWithRed:1 green:.76 blue:.39 alpha:.55].CGColor;
        saved_note.layer.borderWidth = 1;
    }
    if (saved_note.superview != content)
        [content addSubview:saved_note positioned:NSWindowAbove relativeTo:nil];
    const CGFloat w = 104, h = 30;
    saved_note.frame = NSMakeRect((NSWidth(content.bounds) - w) / 2, 18, w, h);
    saved_note.alphaValue = 1;
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 1600 * NSEC_PER_MSEC), dispatch_get_main_queue(), ^{
        [NSAnimationContext runAnimationGroup:^(NSAnimationContext *context) {
            context.duration = .4;
            saved_note.animator.alphaValue = 0;
        }];
    });
}
