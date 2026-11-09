// Optional capture driver for the original CrossOver reference window.
import AppKit
import ApplicationServices
import CoreGraphics
import Foundation

func fail(_ message: String) -> Never {
    fputs("reference_input: \(message)\n", stderr)
    exit(1)
}

func onScreen() -> [[String: Any]] {
    CGWindowListCopyWindowInfo(.optionOnScreenOnly, kCGNullWindowID) as? [[String: Any]] ?? []
}

func bounds(_ window: [String: Any]) -> CGRect? {
    guard let dictionary = window[kCGWindowBounds as String] as? NSDictionary else { return nil }
    return CGRect(dictionaryRepresentation: dictionary as CFDictionary)
}

func referenceWindow() -> [String: Any]? {
    onScreen().first {
        ($0[kCGWindowOwnerName as String] as? String) == "wmonte.exe" &&
        ($0[kCGWindowName as String] as? String)?.contains("Montezuma's Return") == true
    }
}

let actions = Array(CommandLine.arguments.dropFirst())
if actions.contains("--help") || actions.isEmpty {
    print("""
    Usage: swift scripts/reference_input.swift --window-id
           swift scripts/reference_input.swift --focus [ACTION ...]

    Actions: space, enter, esc, up, down, left, right, ctrl, shift, tab.
    Append :seconds to hold a key. Use click:x:y for a normalized window point.
    Requires macOS Accessibility access for the launching terminal.
    """)
    exit(0)
}

guard let window = referenceWindow(),
      let pid = window[kCGWindowOwnerPID as String] as? Int32,
      let windowID = window[kCGWindowNumber as String] as? Int,
      let app = NSRunningApplication(processIdentifier: pid) else {
    fail("Original CrossOver game window is not visible")
}
if actions == ["--window-id"] {
    print(windowID)
    exit(0)
}
guard AXIsProcessTrusted() && CGPreflightPostEventAccess() else {
    fail("Input control requires Accessibility access")
}

let ax = AXUIElementCreateApplication(pid)
AXUIElementSetAttributeValue(ax, kAXFrontmostAttribute as CFString, kCFBooleanTrue)
var children: CFTypeRef?
if AXUIElementCopyAttributeValue(ax, kAXWindowsAttribute as CFString, &children) == .success,
   let windows = children as? [AXUIElement] {
    for item in windows {
        AXUIElementPerformAction(item, kAXRaiseAction as CFString)
    }
}
app.activate()
usleep(250_000)

let keys: [String: CGKeyCode] = [
    "enter": 36, "space": 49, "esc": 53, "up": 126, "down": 125, "left": 123,
    "right": 124, "ctrl": 59, "shift": 56, "tab": 48
]
let source = CGEventSource(stateID: .hidSystemState)

for spec in actions where spec != "--focus" {
    let parts = spec.split(separator: ":", omittingEmptySubsequences: false)
    if parts.first == "click" {
        guard parts.count == 3, let x = Double(parts[1]), let y = Double(parts[2]),
              (0...1).contains(x), (0...1).contains(y),
              let current = referenceWindow(), let rect = bounds(current) else {
            fail("Invalid click: \(spec)")
        }
        let point = CGPoint(x: rect.minX + x * rect.width, y: rect.minY + y * rect.height)
        guard let top = onScreen().first(where: {
            ($0[kCGWindowLayer as String] as? Int) == 0 &&
            bounds($0)?.contains(point) == true
        }), (top[kCGWindowNumber as String] as? Int) == windowID else {
            fail("Reference game is obscured at \(spec)")
        }
        func mouse(_ kind: CGEventType) {
            let event = CGEvent(mouseEventSource: source, mouseType: kind,
                                mouseCursorPosition: point, mouseButton: .left)
            if kind != .mouseMoved {
                event?.setIntegerValueField(.mouseEventClickState, value: 1)
            }
            event?.post(tap: .cghidEventTap)
        }
        mouse(.mouseMoved)
        usleep(180_000)
        mouse(.leftMouseDown)
        usleep(100_000)
        mouse(.leftMouseUp)
        usleep(180_000)
        continue
    }
    guard let name = parts.first, let code = keys[String(name)], parts.count <= 2 else {
        fail("Unknown action: \(spec)")
    }
    let seconds = parts.count == 2 ? Double(parts[1]) : 0.09
    guard let hold = seconds, (0.01...5).contains(hold) else {
        fail("Hold time must be between 0.01 and 5 seconds: \(spec)")
    }
    CGEvent(keyboardEventSource: source, virtualKey: code, keyDown: true)?.postToPid(pid)
    usleep(useconds_t(hold * 1_000_000))
    CGEvent(keyboardEventSource: source, virtualKey: code, keyDown: false)?.postToPid(pid)
    usleep(120_000)
}
