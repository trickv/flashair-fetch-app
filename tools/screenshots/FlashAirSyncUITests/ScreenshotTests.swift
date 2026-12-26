import XCTest

final class ScreenshotTests: XCTestCase {
    private let app = XCUIApplication()

    private func shot(_ name: String) throws {
        let png = XCUIScreen.main.screenshot().pngRepresentation
        try png.write(to: URL(fileURLWithPath: "/tmp/shots/\(name).png"))
    }

    private func allowSystemAlerts() {
        let springboard = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        for label in ["Allow", "Allow Full Access", "OK"] {
            let button = springboard.alerts.buttons[label]
            if button.waitForExistence(timeout: 1) { button.tap() }
        }
    }

    func testScreenshots() throws {
        continueAfterFailure = true
        app.launch()

        let sync = app.buttons["Sync from FlashAir"]
        XCTAssertTrue(sync.waitForExistence(timeout: 30))
        sleep(1)
        try shot("1-ready")

        sync.tap()
        allowSystemAlerts()
        sleep(6)
        try shot("2-syncing")

        let done = app.alerts["Import Complete"]
        XCTAssertTrue(done.waitForExistence(timeout: 120))
        sleep(1)
        try shot("3-complete")
        done.buttons["OK"].tap()

        app.navigationBars.buttons.element(boundBy: 0).tap()
        XCTAssertTrue(app.navigationBars["Settings"].waitForExistence(timeout: 10))
        sleep(1)
        try shot("4-settings")
        app.swipeUp(velocity: .slow)
        sleep(1)
        try shot("5-privacy")
    }
}
