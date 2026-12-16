import XCTest

@MainActor
final class HomeFlowUITests: XCTestCase {
    private let firstProjectIdentifier = "home.project.00000000-0000-0000-0000-000000000001"

    override func setUpWithError() throws {
        continueAfterFailure = false
    }

    /// Task 107: a new project starts from the list of braids, or from its end with none.
    func testEmptyStateOpensBraidListAndThenNewProjectScreen() {
        let app = launch(arguments: ["--ui-testing-empty-projects"])

        element(in: app, identifier: "home.create-project").tap()
        XCTAssertTrue(app.navigationBars["組み方を選ぶ"].waitForExistence(timeout: 2))
        element(in: app, identifier: "braid-chooser.colours-only", scrollingIfNeeded: true).tap()

        XCTAssertTrue(app.navigationBars["新しい組ひも"].waitForExistence(timeout: 2))
        XCTAssertTrue(element(in: app, identifier: "project-editor.thread-count-picker").exists)
    }

    func testNewProjectCanBeNamedAndSaved() {
        let app = launch(arguments: ["--ui-testing-empty-projects"])

        element(in: app, identifier: "home.create-project").tap()
        element(in: app, identifier: "braid-chooser.maru-yotsu-4").tap()
        XCTAssertTrue(element(in: app, identifier: "project-editor.show-steps").exists)
        app.navigationBars["新しい組ひも"].buttons["保存"].tap()

        let nameField = app.textFields["作品名"]
        XCTAssertTrue(nameField.waitForExistence(timeout: 2))
        nameField.typeText("夏の配色")
        app.navigationBars["作品を保存"].buttons["保存"].tap()

        XCTAssertTrue(app.navigationBars["夏の配色"].waitForExistence(timeout: 2))
        XCTAssertTrue(app.navigationBars["夏の配色"].buttons["保存"].exists)
    }

    func testSavedProjectOpensEditorScreen() {
        let app = launch(arguments: ["--ui-testing-sample-projects"])

        element(in: app, identifier: firstProjectIdentifier).tap()

        XCTAssertTrue(app.navigationBars["丸源氏・青と白"].waitForExistence(timeout: 2))
        XCTAssertTrue(app.navigationBars["丸源氏・青と白"].buttons["保存"].exists)
        XCTAssertTrue(element(in: app, identifier: "project-editor.show-steps").exists)
    }

    func testThreadCountReductionDismissesConfirmation() {
        let app = launch(arguments: ["--ui-testing-new-editor"])
        let pickerIdentifier = "project-editor.thread-count-picker"

        selectThreadCount(8, in: app, pickerIdentifier: pickerIdentifier)
        selectThreadCount(4, in: app, pickerIdentifier: pickerIdentifier)

        let alert = app.alerts["糸の本数を減らしますか？"]
        XCTAssertTrue(alert.waitForExistence(timeout: 2))
        alert.buttons["減らす"].tap()

        let dismissed = expectation(
            for: NSPredicate(format: "exists == false"),
            evaluatedWith: alert
        )
        wait(for: [dismissed], timeout: 2)
        XCTAssertFalse(alert.waitForExistence(timeout: 1), "Reduction alert appeared again")
        XCTAssertEqual(
            element(in: app, identifier: pickerIdentifier).value as? String,
            "4本"
        )
    }

    func testCancellingThreadCountReductionDismissesConfirmation() {
        let app = launch(arguments: ["--ui-testing-new-editor"])
        let pickerIdentifier = "project-editor.thread-count-picker"

        selectThreadCount(8, in: app, pickerIdentifier: pickerIdentifier)
        selectThreadCount(4, in: app, pickerIdentifier: pickerIdentifier)

        let alert = app.alerts["糸の本数を減らしますか？"]
        XCTAssertTrue(alert.waitForExistence(timeout: 2))
        alert.buttons["キャンセル"].tap()

        let dismissed = expectation(
            for: NSPredicate(format: "exists == false"),
            evaluatedWith: alert
        )
        wait(for: [dismissed], timeout: 2)
        XCTAssertFalse(alert.waitForExistence(timeout: 1), "Reduction alert appeared again")
        XCTAssertEqual(
            element(in: app, identifier: pickerIdentifier).value as? String,
            "8本"
        )
    }

    func testSelectingThreadColorDismissesSheet() {
        let app = launch(arguments: ["--ui-testing-new-editor"])

        app.buttons["糸1、501、オフホワイト"].tap()
        let colorSheet = app.navigationBars["糸1の色"]
        XCTAssertTrue(colorSheet.waitForExistence(timeout: 2))
        app.buttons["529、ベージュ"].tap()

        let dismissed = expectation(
            for: NSPredicate(format: "exists == false"),
            evaluatedWith: colorSheet
        )
        wait(for: [dismissed], timeout: 2)
    }

    func testSixteenThreadProjectOpensMaruGenji3DPreview() {
        let app = launch(arguments: ["--ui-testing-colorful-editor"])
        let thumbnailIdentifier = "project-editor.preset-maru-genji-16-thumbnail-3d"
        let thumbnailButton = app.descendants(matching: .any)[thumbnailIdentifier].firstMatch

        XCTAssertTrue(thumbnailButton.waitForExistence(timeout: 3))
        for _ in 0..<5 where !thumbnailButton.isHittable {
            app.swipeUp()
        }
        XCTAssertTrue(thumbnailButton.isHittable)
        XCTAssertEqual(thumbnailButton.label, "丸源氏を3Dで見る")
        XCTAssertFalse(app.buttons["3Dで見る"].exists)
        thumbnailButton.tap()

        // Task 058: a sheet at every width, titled with the recipe's name.
        XCTAssertTrue(app.navigationBars["丸源氏組"].waitForExistence(timeout: 10))
        XCTAssertTrue(app.navigationBars["丸源氏組"].buttons["閉じる"].exists)
        // Task 060: no buttons under the solid. VoiceOver turns it with the
        // canvas's custom actions, which XCUITest cannot list (see the task's
        // result for how they were checked).
        assertNoViewButtons(in: app)
        openNotes(in: app)
        XCTAssertTrue(app.staticTexts[Self.notice(pages: "p.94–95")].waitForExistence(timeout: 3))

        let screenshot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        screenshot.name = "maru-genji-3d-preview"
        screenshot.lifetime = .keepAlways
        add(screenshot)
    }

    func testSixteenThreadProjectSelectsAndOpensHiraGenji3DPreview() {
        let app = launch(arguments: ["--ui-testing-colorful-editor"])
        let preset = element(
            in: app,
            identifier: "project-editor.preset-hira-genji-16",
            scrollingIfNeeded: true
        )
        XCTAssertEqual(preset.value as? String, "未選択")
        preset.tap()

        // Task 107: the editor is now the braid's, and its steps are a button away.
        element(in: app, identifier: "project-editor.show-steps").tap()

        XCTAssertTrue(app.navigationBars["平源氏組"].waitForExistence(timeout: 10))
        let surface = app.descendants(matching: .any)["hira-genji-16-3d-surface"].firstMatch
        XCTAssertTrue(surface.waitForExistence(timeout: 10))
        let rendered = expectation(
            for: NSPredicate(format: "value == %@", "表示完了"),
            evaluatedWith: surface
        )
        wait(for: [rendered], timeout: 15)
        openNotes(in: app)
        XCTAssertTrue(app.staticTexts[Self.notice(pages: "p.96–97")].waitForExistence(timeout: 3))
        addScreenshot(named: "hira-genji-3d-preview")
    }

    func testHiraGenjiReferenceFixtureRenders() {
        let app = launch(arguments: ["--ui-testing-hira-surface-fixture-a"])

        XCTAssertTrue(app.navigationBars["平源氏組"].waitForExistence(timeout: 10))
        let surface = app.descendants(matching: .any)["hira-genji-16-3d-surface"].firstMatch
        XCTAssertTrue(surface.waitForExistence(timeout: 10))
        let rendered = expectation(
            for: NSPredicate(format: "value == %@", "表示完了"),
            evaluatedWith: surface
        )
        wait(for: [rendered], timeout: 15)
        addScreenshot(named: "hira-genji-fixture-a")
    }

    func testVerifiedSurfaceFixturesRenderAtFrontLeftAndRightAngles() {
        let fixtures = [
            "--ui-testing-surface-fixture-1",
            "--ui-testing-surface-fixture-2",
            "--ui-testing-surface-fixture-3",
        ]

        for (index, fixture) in fixtures.enumerated() {
            let app = launch(arguments: [fixture])
            XCTAssertTrue(app.navigationBars["丸源氏組"].waitForExistence(timeout: 10))
            let surface = assertSurfaceRendered(in: app)
            XCTAssertFalse(app.staticTexts["完成イメージを生成できませんでした"].exists)
            addScreenshot(named: "fixture-\(index + 1)-front")

            // Task 060: turned by hand, as there are no buttons — the drag the
            // buttons' eighth of a half turn would be, and a double tap back.
            turn(surface, byPoints: -Self.eighthOfAHalfTurn)
            addScreenshot(named: "fixture-\(index + 1)-left")
            surface.doubleTap()
            turn(surface, byPoints: Self.eighthOfAHalfTurn)
            addScreenshot(named: "fixture-\(index + 1)-right")
            surface.doubleTap()
            surface.pinch(withScale: 1.6, velocity: 1)
            addScreenshot(named: "fixture-\(index + 1)-zoom")
            surface.pinch(withScale: 0.1, velocity: -1)
            addScreenshot(named: "fixture-\(index + 1)-minimum-scale")
            app.terminate()
        }
    }

    func testWideIPadEditorOpensDetailAsSheetThatSurvivesRotation() throws {
        XCUIDevice.shared.orientation = .landscapeLeft
        defer { XCUIDevice.shared.orientation = .portrait }
        let app = launch(arguments: ["--ui-testing-colorful-editor"])
        guard app.frame.width >= 900 else {
            throw XCTSkip("This check requires an iPad landscape-sized destination")
        }
        addScreenshot(named: "ipad-landscape-editor")

        let preset = element(
            in: app,
            identifier: "project-editor.preset-maru-genji-16",
            scrollingIfNeeded: true
        )
        XCTAssertEqual(preset.value as? String, "未選択")
        preset.tap()
        element(in: app, identifier: "project-editor.show-steps").tap()

        // Task 058: the detail is a sheet here too, and turning the iPad neither
        // closes it nor moves it.
        XCTAssertTrue(app.navigationBars["丸源氏組"].waitForExistence(timeout: 10))
        assertSurfaceRendered(in: app)
        addScreenshot(named: "ipad-landscape-detail-sheet")

        XCUIDevice.shared.orientation = .portrait
        XCTAssertTrue(app.navigationBars["丸源氏組"].waitForExistence(timeout: 10))
        assertSurfaceRendered(in: app)
        addScreenshot(named: "ipad-detail-sheet-after-turning-upright")
        app.navigationBars["丸源氏組"].buttons["閉じる"].tap()

        XCTAssertTrue(app.staticTexts["16本・丸台"].waitForExistence(timeout: 3))
        openComparison(in: app)
        let selectedPreset = element(
            in: app,
            identifier: "project-editor.preset-maru-genji-16",
            scrollingIfNeeded: true
        )
        XCTAssertEqual(selectedPreset.value as? String, "選択中")
    }

    func testIPadPortraitUsesSingleColumnAndOpensDetailSheet() throws {
        XCUIDevice.shared.orientation = .portrait
        let app = launch(arguments: ["--ui-testing-colorful-editor"])
        guard app.frame.width > 700, app.frame.width < 900 else {
            throw XCTSkip("This check requires an iPad portrait-sized destination")
        }

        let thumbnail = element(
            in: app,
            identifier: "project-editor.preset-maru-genji-16-thumbnail-3d",
            scrollingIfNeeded: true
        )
        thumbnail.tap()

        XCTAssertTrue(app.navigationBars["丸源氏組"].waitForExistence(timeout: 10))
        assertSurfaceRendered(in: app)
        addScreenshot(named: "ipad-portrait-detail-sheet")
    }

    func testVerifiedSurfaceNoticeRemainsVisibleInDarkAccessibilityText() {
        let app = launch(arguments: [
            "--ui-testing-surface-fixture-2",
            "--ui-testing-dark-mode",
            "-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityXXXL",
        ])

        XCTAssertTrue(app.navigationBars["丸源氏組"].waitForExistence(timeout: 20))
        assertSurfaceRendered(in: app)
        assertNoViewButtons(in: app)
        addScreenshot(named: "fixture-2-dark-surface")
        let notice = app.staticTexts[Self.notice(pages: "p.94–95")]
        XCTAssertTrue(notice.exists)
        app.swipeUp()
        XCTAssertTrue(notice.isHittable)
        addScreenshot(named: "fixture-2-dark-accessibility-text")
    }

    func testFailedSimulationStillAllowsClearingSelectedPreset() {
        let app = launch(arguments: ["--ui-testing-selected-failed-editor"])

        openComparison(in: app)
        XCTAssertTrue(app.staticTexts["完成イメージを生成できませんでした"].waitForExistence(timeout: 3))
        assertUndecidedPresetCanBeSelected(in: app)
    }

    func testCalculatingSimulationStillAllowsClearingSelectedPreset() {
        let app = launch(arguments: ["--ui-testing-selected-calculating-editor"])

        openComparison(in: app)
        XCTAssertTrue(app.staticTexts["完成イメージを計算中"].waitForExistence(timeout: 3))
        assertUndecidedPresetCanBeSelected(in: app)
    }

    func testNoCompatiblePresetStillShowsUndecidedSelection() {
        // Every count offered has a braid since Task 098; a project saved with twelve
        // threads is the one that has none, and its braid is not handled now.
        let app = launch(arguments: ["--ui-testing-unhandled-braid-editor"])
        XCTAssertTrue(element(in: app, identifier: "project-editor.unhandled-braid").exists)

        let undecided = element(
            in: app,
            identifier: "project-editor.preset-undecided",
            scrollingIfNeeded: true
        )
        XCTAssertEqual(undecided.value as? String, "未選択")
        undecided.tap()
        XCTAssertEqual(undecided.value as? String, "選択中")
        XCTAssertTrue(app.staticTexts["この台と本数の組み方はまだありません"].exists)
        XCTAssertFalse(
            app.descendants(matching: .any)["project-editor.unhandled-braid"].firstMatch.exists
        )
    }

    func testDeleteCanBeCancelledThenConfirmed() {
        let app = launch(arguments: ["--ui-testing-sample-projects"])
        var project = element(in: app, identifier: firstProjectIdentifier)

        project.swipeLeft()
        app.buttons["削除"].tap()
        XCTAssertTrue(app.alerts.firstMatch.waitForExistence(timeout: 2))
        app.alerts.firstMatch.buttons["キャンセル"].tap()
        XCTAssertTrue(project.exists)

        project = element(in: app, identifier: firstProjectIdentifier)
        project.swipeLeft()
        app.buttons["削除"].tap()
        XCTAssertTrue(app.alerts.firstMatch.waitForExistence(timeout: 2))
        app.alerts.firstMatch.buttons["削除"].tap()

        let removed = expectation(
            for: NSPredicate(format: "exists == false"),
            evaluatedWith: project
        )
        wait(for: [removed], timeout: 2)
    }

    private func launch(arguments: [String]) -> XCUIApplication {
        let app = XCUIApplication()
        app.launchArguments = arguments
        app.launch()
        return app
    }

    private func element(in app: XCUIApplication, identifier: String) -> XCUIElement {
        let element = app.descendants(matching: .any)[identifier].firstMatch
        XCTAssertTrue(element.waitForExistence(timeout: 3), "Missing element: \(identifier)")
        return element
    }

    private func element(
        in app: XCUIApplication,
        identifier: String,
        scrollingIfNeeded: Bool
    ) -> XCUIElement {
        let element = self.element(in: app, identifier: identifier)
        if scrollingIfNeeded {
            for _ in 0..<8 where !element.isHittable {
                app.swipeUp()
            }
        }
        XCTAssertTrue(element.isHittable, "Element is not hittable: \(identifier)")
        return element
    }

    /// The other braids are under a heading that is shut until it is tapped (Task 107).
    private func openComparison(in app: XCUIApplication) {
        let heading = app.buttons["この配色でほかの組み方と比べる"].firstMatch
        XCTAssertTrue(heading.waitForExistence(timeout: 3))
        for _ in 0..<8 where !heading.isHittable {
            app.swipeUp()
        }
        heading.tap()
    }

    private func assertUndecidedPresetCanBeSelected(in app: XCUIApplication) {
        let undecided = element(
            in: app,
            identifier: "project-editor.preset-undecided",
            scrollingIfNeeded: true
        )
        XCTAssertEqual(undecided.value as? String, "未選択")
        undecided.tap()
        XCTAssertEqual(undecided.value as? String, "選択中")
    }

    /// What the app says of a braid: where its steps are from, and what the solid is.
    private static func notice(pages: String) -> String {
        "手順は『かわいい組ひもの教科書』\(pages)から。"
            + "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。"
    }

    private func addScreenshot(named name: String) {
        let screenshot = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        screenshot.name = name
        screenshot.lifetime = .keepAlways
        add(screenshot)
    }

    @discardableResult
    private func assertSurfaceRendered(in app: XCUIApplication) -> XCUIElement {
        let surface = app.descendants(matching: .any)["maru-genji-16-3d-surface"].firstMatch
        XCTAssertTrue(surface.waitForExistence(timeout: 3))
        let rendered = expectation(
            for: NSPredicate(format: "value == %@", "表示完了"),
            evaluatedWith: surface
        )
        wait(for: [rendered], timeout: 10)
        return surface
    }

    /// Task 106: the braid's notes are behind the ⓘ beside its name.
    private func openNotes(in app: XCUIApplication) {
        let notes = app.buttons["braid-detail.notes"]
        XCTAssertTrue(notes.waitForExistence(timeout: 3))
        notes.tap()
    }

    /// The buttons under the solid that Task 060 took away.
    private func assertNoViewButtons(in app: XCUIApplication) {
        for name in ["左へ回転", "正面に戻す", "右へ回転"] {
            XCTAssertFalse(app.buttons[name].exists, name)
        }
    }

    /// A one-finger drag across the middle of the solid; the solid turns
    /// 0.008 radians a point.
    private func turn(_ surface: XCUIElement, byPoints points: CGFloat) {
        let middle = surface.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.5))
        middle.press(forDuration: 0.1, thenDragTo: middle.withOffset(CGVector(dx: points, dy: 0)))
    }

    /// π/8, the step the buttons turned by, as a drag.
    private static let eighthOfAHalfTurn: CGFloat = (.pi / 8) / 0.008

    private func selectThreadCount(
        _ count: Int,
        in app: XCUIApplication,
        pickerIdentifier: String
    ) {
        element(in: app, identifier: pickerIdentifier).tap()
        app.buttons["\(count)本"].tap()
    }
}
