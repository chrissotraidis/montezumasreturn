// Emit real Cocoa input to the disposable native test session.
import AppKit
import ApplicationServices
import CoreGraphics
import Foundation

let args = CommandLine.arguments
func fail(_ message: String) -> Never {
    fputs("Apple pointer fixture: \(message)\n", stderr)
    exit(1)
}
guard args.count >= 3, let pid = Int32(args[1]) else { fail("expected the test game PID") }
guard AXIsProcessTrusted(), CGPreflightPostEventAccess() else { fail("requires Accessibility access") }
var running: NSRunningApplication?
for _ in 0..<20 {
    if let candidate = NSRunningApplication(processIdentifier: pid),
       candidate.bundleIdentifier == "local.montezumas-return.native" {
        running = candidate
        break
    }
    usleep(100_000)
}
guard let app = running else { fail("expected the native test app") }
// A newly registered process can precede its game window. Let Launch
// Services and AppKit finish the activation before posting input.
for _ in 0..<20 {
    if NSWorkspace.shared.frontmostApplication?.processIdentifier == pid { break }
    AXUIElementSetAttributeValue(AXUIElementCreateApplication(pid), kAXFrontmostAttribute as CFString,
                                 kCFBooleanTrue)
    app.activate()
    RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.1))
}
guard NSWorkspace.shared.frontmostApplication?.processIdentifier == pid else {
    fail("game does not own the foreground")
}

if args[2] == "focus" { exit(0) }

let source = CGEventSource(stateID: .hidSystemState)
var event: CGEvent?
switch args[2] {
case "key":
    let codes: [String: CGKeyCode] = ["26": 13, "225": 56]
    guard args.count == 5, let code = codes[args[3]] else { fail("unknown test key") }
    let down = args[4] == "true"
    event = CGEvent(keyboardEventSource: source, virtualKey: code, keyDown: down)
    if code == 56 {
        event?.type = .flagsChanged
        event?.flags = down ? .maskShift : []
    }
case "button", "center":
    let types: [String: (CGMouseButton, CGEventType, CGEventType)] = [
        "1": (.left, .leftMouseDown, .leftMouseUp),
        "3": (.right, .rightMouseDown, .rightMouseUp),
        "2": (.center, .otherMouseDown, .otherMouseUp)
    ]
    guard let windows = CGWindowListCopyWindowInfo(.optionOnScreenOnly, kCGNullWindowID)
              as? [[String: Any]],
          let window = windows.first(where: {
              ($0[kCGWindowOwnerPID as String] as? Int32) == pid &&
              ($0[kCGWindowLayer as String] as? Int) == 0
          }),
          let bounds = window[kCGWindowBounds as String] as? NSDictionary,
          let rect = CGRect(dictionaryRepresentation: bounds as CFDictionary) else {
        fail("expected a visible game window")
    }
    let point = CGPoint(x: rect.midX, y: rect.midY)
    if args[2] == "center" {
        guard CGWarpMouseCursorPosition(point) == .success else { fail("could not center mouse") }
        event = CGEvent(mouseEventSource: source, mouseType: .mouseMoved,
                        mouseCursorPosition: point, mouseButton: .left)
        break
    }
    guard args.count == 5, let (button, press, release) = types[args[3]] else {
        fail("unknown test button")
    }
    event = CGEvent(mouseEventSource: source, mouseType: args[4] == "true" ? press : release,
                    mouseCursorPosition: point, mouseButton: button)
    event?.setIntegerValueField(.mouseEventClickState, value: 1)
case "motion":
    guard args.count == 5, let dx = Int64(args[3]), let dy = Int64(args[4]),
          let point = CGEvent(source: source)?.location else { fail("expected relative mouse motion") }
    event = CGEvent(mouseEventSource: source, mouseType: .mouseMoved,
                    mouseCursorPosition: CGPoint(x: point.x + CGFloat(dx), y: point.y + CGFloat(dy)),
                    mouseButton: .left)
    event?.setIntegerValueField(.mouseEventDeltaX, value: dx)
    event?.setIntegerValueField(.mouseEventDeltaY, value: dy)
default:
    fail("unknown event")
}
guard let event else { fail("could not create input event") }
if args[2] == "key" {
    event.postToPid(pid)
} else {
    // Relative mouse motion goes through Cocoa's captured HID pointer.
    event.post(tap: .cghidEventTap)
}
RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.1))
