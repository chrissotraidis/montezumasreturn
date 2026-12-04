import XCTest

private struct TouchPlan: Decodable {
    let bundleID: String
    let orientation: String?
    let relaunch: Bool?
    let launchEnvironment: [String: String]?
    let actions: [TouchAction]

    enum CodingKeys: String, CodingKey {
        case bundleID = "bundle_id"
        case launchEnvironment = "launch_environment"
        case orientation, relaunch, actions
    }
}

private struct TouchAction: Decodable {
    let kind: String
    let x: Double?
    let y: Double?
    let toX: Double?
    let toY: Double?
    let secondX: Double?
    let secondY: Double?
    let secondOffset: Double?
    let secondSeconds: Double?
    let seconds: Double?
    let label: String?
    let selected: Bool?
    let name: String?
    let orientation: String?

    enum CodingKeys: String, CodingKey {
        case kind, x, y, seconds, label, name, orientation, selected
        case toX = "to_x"
        case toY = "to_y"
        case secondX = "second_x"
        case secondY = "second_y"
        case secondOffset = "second_offset"
        case secondSeconds = "second_seconds"
    }
}

private enum TouchPlanError: Error {
    case invalid(String)
}

final class TouchDriver: XCTestCase {
    @MainActor
    func testInstalledApplication() throws {
        continueAfterFailure = false
        let encoded = try XCTUnwrap(ProcessInfo.processInfo.environment["MONTE_UI_PLAN"])
        let plan = try JSONDecoder().decode(TouchPlan.self, from: Data(encoded.utf8))

        func rotate(_ orientation: String) throws {
            switch orientation {
            case "landscapeLeft": XCUIDevice.shared.orientation = .landscapeLeft
            case "landscapeRight": XCUIDevice.shared.orientation = .landscapeRight
            case "portrait": XCUIDevice.shared.orientation = .portrait
            default: throw TouchPlanError.invalid("unknown orientation")
            }
        }
        if let orientation = plan.orientation { try rotate(orientation) }

        let app = XCUIApplication(bundleIdentifier: plan.bundleID)
        if plan.relaunch ?? true {
            if let environment = plan.launchEnvironment {
                app.launchEnvironment.merge(environment) { _, explicit in explicit }
            }
            app.launch()
        } else {
            guard plan.launchEnvironment == nil else {
                throw TouchPlanError.invalid("launch_environment requires a fresh app launch")
            }
            app.activate()
        }
        XCTAssertTrue(app.wait(for: .runningForeground, timeout: 20))
        print("Touch coordinate frame: \(app.frame)")

        func point(_ x: Double?, _ y: Double?) throws -> XCUICoordinate {
            guard let x, let y, (0...1).contains(x), (0...1).contains(y) else {
                throw TouchPlanError.invalid("touch coordinates must be in 0...1")
            }
            return app.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y))
        }

        for (index, action) in plan.actions.enumerated() {
            try XCTContext.runActivity(named: "\(index + 1): \(action.name ?? action.kind)") { _ in
                let seconds = action.seconds ?? 1
                guard seconds.isFinite, (0...30).contains(seconds) else {
                    throw TouchPlanError.invalid("duration must be in 0...30 seconds")
                }
                switch action.kind {
                case "tap":
                    if let label = action.label {
                        let element = app.descendants(matching: .any).matching(identifier: label).firstMatch
                        XCTAssertTrue(element.waitForExistence(timeout: 10))
                        element.tap()
                    } else {
                        try point(action.x, action.y).tap()
                    }
                case "hold":
                    try point(action.x, action.y).press(forDuration: seconds)
                case "hold_pair":
                    let first = try point(action.x, action.y).screenPoint
                    let second = try point(action.secondX, action.secondY).screenPoint
                    let offset = try XCTUnwrap(action.secondOffset)
                    let duration = try XCTUnwrap(action.secondSeconds)
                    guard offset.isFinite, duration.isFinite, offset >= 0, offset < seconds,
                          duration > 0, offset + duration <= 30 else {
                        throw TouchPlanError.invalid("touch durations must overlap and end by 30 seconds")
                    }
                    let orientation: UIInterfaceOrientation
                    switch XCUIDevice.shared.orientation {
                    case .portrait: orientation = .portrait
                    case .landscapeLeft: orientation = .landscapeRight
                    case .landscapeRight: orientation = .landscapeLeft
                    default: throw TouchPlanError.invalid("set a supported orientation for paired touches")
                    }
                    if let message = MonteHoldTwoTouches(first, seconds, second, offset, duration, orientation) {
                        throw TouchPlanError.invalid(message)
                    }
                case "drag":
                    let origin = try point(action.x, action.y)
                    let destination = try point(action.toX, action.toY)
                    origin.press(forDuration: seconds, thenDragTo: destination)
                case "wait":
                    if let label = action.label {
                        let element = app.descendants(matching: .any).matching(identifier: label).firstMatch
                        XCTAssertTrue(element.waitForExistence(timeout: seconds))
                    } else {
                        Thread.sleep(forTimeInterval: seconds)
                    }
                case "assert_visible", "assert_upper_right":
                    let label = try XCTUnwrap(action.label)
                    let element = app.descendants(matching: .any).matching(identifier: label).firstMatch
                    XCTAssertTrue(element.waitForExistence(timeout: seconds))
                    XCTAssertTrue(element.isHittable, "\(label) is offscreen or covered")
                    if action.kind == "assert_upper_right" {
                        XCTAssertGreaterThan(element.frame.midX, app.frame.minX + app.frame.width * 0.80)
                        XCTAssertLessThan(element.frame.midY, app.frame.minY + app.frame.height * 0.17)
                    }
                    if let selected = action.selected {
                        XCTAssertEqual(element.isSelected, selected, "\(label) selection")
                    }
                    XCTAssertTrue(app.frame.contains(element.frame), "\(label) does not fit in the viewport")
                case "home":
                    XCUIDevice.shared.press(.home)
                    let background = XCTNSPredicateExpectation(
                        predicate: NSPredicate { _, _ in
                            app.state == .runningBackground || app.state == .runningBackgroundSuspended
                        }, object: nil)
                    XCTAssertEqual(XCTWaiter.wait(for: [background], timeout: 10), .completed)
                case "activate":
                    XCTAssertNotEqual(app.state, .notRunning, "Expected the existing game process")
                    app.activate()
                    XCTAssertTrue(app.wait(for: .runningForeground, timeout: 20))
                case "rotate":
                    try rotate(XCTUnwrap(action.orientation))
                    let isPortrait = action.orientation == "portrait"
                    let resized = XCTNSPredicateExpectation(
                        predicate: NSPredicate { _, _ in
                            let frame = app.frame
                            return isPortrait ? frame.height > frame.width : frame.width > frame.height
                        }, object: nil)
                    XCTAssertEqual(XCTWaiter.wait(for: [resized], timeout: 12), .completed)
                    print("Touch coordinate frame after rotation: \(app.frame)")
                case "screenshot":
                    let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
                    attachment.name = action.name ?? "screenshot-\(index + 1)"
                    attachment.lifetime = .keepAlways
                    add(attachment)
                default:
                    throw TouchPlanError.invalid("unknown action \(action.kind)")
                }
            }
        }
    }
}
