import Foundation

enum ProjectEditorStrings {
    static let newProjectTitle = String(localized: "editor.newProject.title")
    static let save = String(localized: "editor.save")
    static let overwrite = String(localized: "editor.overwrite")
    static let saveAs = String(localized: "editor.saveAs")
    static let saveNewTitle = String(localized: "editor.saveNew.title")
    static let saveAsTitle = String(localized: "editor.saveAs.title")
    static let projectName = String(localized: "editor.projectName")
    static let cancel = String(localized: "common.cancel")
    static let stand = String(localized: "editor.stand")
    static let threadCount = String(localized: "editor.threadCount")
    static let colorPlacementSection = String(localized: "editor.colorPlacement.section")
    static let boardAccessibilityLabel = String(localized: "editor.board.accessibilityLabel")
    static let chooseColorTitle = String(localized: "editor.chooseColor.title")
    static let simulationSection = String(localized: "editor.simulation.section")
    /// The editor of a project with its braid: the other braids of its stand and thread
    /// count, under the stand (Task 116; until then 「この配色でほかの組み方と比べる」, shut,
    /// Task 107).
    static let otherBraidsSection = String(localized: "editor.otherBraids.section")
    static let otherBraidHint = String(localized: "editor.otherBraids.hint")
    /// Beside 「組みはじめる」 while the project has never been saved (Task 116).
    static let braidingNotKeptNote = String(localized: "editor.braidingNotKept")
    static let simulationCalculating = String(localized: "editor.simulation.calculating")
    static let simulationFailedTitle = String(localized: "editor.simulation.failed.title")
    static let simulationFailedMessage = String(localized: "editor.simulation.failed.message")
    static let noCompatiblePresetTitle = String(localized: "editor.noCompatible.title")
    /// **What to try instead depends on the stand.** On a round stand another
    /// thread count has braids; a square stand has none yet at any count, so
    /// pointing it at sixteen would send the reader nowhere.
    static func noCompatiblePresetMessage(standKind: BraidStandKind) -> String {
        switch standKind {
        case .round:
            String(localized: "editor.noCompatible.round")
        case .square:
            String(localized: "editor.noCompatible.square")
        }
    }
    /// The card for choosing no braid (Task 058 追補1). What a project saved this
    /// way is called on the home screen is `KumihimoProject.undecidedBraidDisplayName`.
    static let noBraidTitle = String(localized: "editor.noBraid.title")
    static let noBraidMessage = String(localized: "editor.noBraid.message")
    /// A braid a project was saved with and the app has since let go of (Task 098).
    static let unhandledBraidMessage = String(localized: "editor.unhandledBraid.message")
    static let selectionSelected = String(localized: "editor.selection.selected")
    static let selectionNotSelected = String(localized: "editor.selection.notSelected")
    /// A braid the app cannot draw in three dimensions yet. **Short**, because it
    /// sits in the space where the braid would be.
    static let nothingDrawsThisBraid = String(localized: "editor.nothingDraws")

    static let solidGestureHelp = String(localized: "editor.solid.gestureHelp")
    static let solidAccessibilityHint = String(localized: "editor.solid.accessibilityHint")
    /// The ⓘ beside the braid's name: how far the braid has been checked, and how
    /// to turn the solid (Task 106).
    static let braidNotes = String(localized: "editor.braidNotes")
    static let selectThreadHint = String(localized: "editor.selectThread.hint")
    static let solidRenderComplete = String(localized: "editor.solid.renderComplete")
    static let solidRenderPending = String(localized: "editor.solid.renderPending")
    /// Built from the name the recipe carries, so a new braid needs no new wording.
    static func surfaceAccessibilityLabel(_ name: String) -> String {
        String(localized: "editor.surface.accessibilityLabel \(name)")
    }

    /// The canvas's custom actions for VoiceOver (Task 060). There are no
    /// buttons with these names any more.
    static let rotateLeft = String(localized: "editor.rotateLeft")
    static let rotateRight = String(localized: "editor.rotateRight")
    static let resetView = String(localized: "editor.resetView")
    static let reduceThreadCountTitle = String(localized: "editor.reduceThreads.title")
    static let reduceThreadCountMessage = String(localized: "editor.reduceThreads.message")
    static let reduce = String(localized: "editor.reduceThreads.confirm")
    static let saveErrorTitle = String(localized: "editor.saveError.title")
    static let saveErrorMessage = String(localized: "editor.saveError.message")
    static let retry = String(localized: "common.retry")
    static let dismiss = String(localized: "common.close")
    static let loadErrorTitle = String(localized: "editor.loadError.title")
    static let loadErrorMessage = String(localized: "editor.loadError.message")
    static let loading = String(localized: "common.loading")

    /// **The one place a stand's name is written.** The home screen's rows read it
    /// from here too.
    static func standName(_ kind: BraidStandKind) -> String {
        switch kind {
        case .round: String(localized: "stand.round")
        case .square: String(localized: "stand.square")
        }
    }

    /// The same name **standing alone on a button**, where English begins it with a capital
    /// ("Marudai"); inside a sentence it does not.
    static func standLabel(_ kind: BraidStandKind) -> String { standName(kind).localizedCapitalized }

    static func threadCountValue(_ count: Int) -> String { String(localized: "editor.threadCount.value \(count)") }
    static func copyName(from name: String) -> String { String(localized: "editor.copyName \(name)") }
    /// 「糸3、501、オフホワイト」: the colour read as the sheet reads it.
    static func threadAccessibilityLabel(position: Int, colorName: String) -> String {
        String(localized: "editor.thread.accessibilityLabel \(position) \(colorName)")
    }
    static func threadColorTitle(position: Int) -> String { String(localized: "editor.threadColor.title \(position)") }
    /// 「501、オフホワイト」: the maker's number, then what it is called here.
    static func threadColorAccessibilityLabel(_ color: ThreadColor) -> String {
        String(localized: "color.accessibilityLabel \(color.code) \(color.name)")
    }
    /// The colours' maker and yarn, at the head of the sheet (Task 065).
    static let threadColorCatalogueName = String(localized: "color.catalogueName")
    /// **The names are ours, not the maker's**, which gives numbers only; the
    /// foot of the sheet says so.
    static let threadColorNamesNote = String(localized: "color.namesNote")
    static let threadAccessibilityHint = String(localized: "editor.thread.hint")

    // MARK: The colours used (Task 119)

    static let colorsUsedSection = String(localized: "editor.colorsUsed.section")
    static let colorUseHint = String(localized: "editor.colorsUsed.hint")
    /// 「505 ローズ」: the same two in every language.
    static func colorUseName(_ color: ThreadColor) -> String { "\(color.code) \(color.name)" }
    /// 「場所 1・2・5〜8」; in English the numbers alone.
    static func colorUsePlaces(_ use: ThreadColorUse) -> String {
        let places = use.runs.map { run in
            run.count == 1
                ? "\(run.lowerBound)"
                : String(localized: "editor.colorsUsed.run \(run.lowerBound) \(run.upperBound)")
        }
        return String(
            localized: "editor.colorsUsed.places \(places.joined(separator: String(localized: "editor.colorsUsed.separator")))"
        )
    }
    /// 「505 ローズ、4本、場所 1、2、5から8」: the row as one sentence, with no mark whose
    /// reading is the voice's to guess.
    static func colorUseAccessibilityLabel(_ use: ThreadColorUse) -> String {
        let places = use.runs.map { run in
            run.count == 1
                ? "\(run.lowerBound)"
                : String(localized: "editor.colorsUsed.spokenRun \(run.lowerBound) \(run.upperBound)")
        }
        .joined(separator: String(localized: "editor.colorsUsed.spokenSeparator"))
        return String(
            localized: "editor.colorsUsed.accessibilityLabel \(colorUseName(use.color)) \(threadCountValue(use.places.count)) \(places)"
        )
    }
}
