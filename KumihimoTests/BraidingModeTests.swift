import Foundation
import SwiftData
import SwiftUI
import Testing
@testable import Kumihimo

/// Task 108: **braiding beside the stand** — where a tap goes, the dans counted, how far
/// it has come kept with the project, and the clock.
@MainActor
struct BraidingModeTests {
    private let container: ModelContainer
    private let start = Date(timeIntervalSince1970: 1_000)

    init() throws {
        container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
    }

    // MARK: Taps

    @Test func theLeftQuarterGoesBackAndTheRestGoesOn() {
        typealias Side = BraidingPlayback.Side
        #expect(Side(x: 0, width: 400) == .back && Side(x: 99, width: 400) == .back)
        #expect(Side(x: 100, width: 400) == .forward && Side(x: 399, width: 400) == .forward)
    }

    /// **One tap, one step**, a tap during a slide too; none before the first.
    @Test func everyTapIsOneStep() {
        var playback = BraidingPlayback(durations: [2, 2])
        playback.tap(.forward, at: start)
        #expect(playback.step == 1)
        #expect(playback.position(at: start + 0.5) == .init(hand: 0, time: 0.5))
        playback.tap(.forward, at: start + 0.5)
        #expect(playback.step == 2)
        #expect(playback.position(at: start + 1) == .init(hand: 1, time: 0.5))
        #expect(playback.position(at: start + 3) == .init(hand: 2, time: 0))
        for _ in 0..<3 { playback.tap(.back, at: start + 4) }
        #expect(playback.step == 0 && playback.position(at: start + 6) == .init(hand: 0, time: 0))
    }

    /// **A step taken back slides back over it** (追補1), and a tap on the way ends that and
    /// begins its own, so that taps never queue.
    @Test func aStepTakenBackSlidesBack() {
        let whole = 2 - BraidStepTiming.normal.rest
        var playback = BraidingPlayback(durations: [2, 2], step: 3)
        playback.back(at: start)
        #expect(playback.step == 2)
        #expect(playback.position(at: start + 0.5) == .init(hand: 2, time: whole - 0.5, isGoingBack: true))
        #expect(playback.position(at: start + 0.5).shown(reduceMotion: true) == .init(hand: 2, time: 0))
        playback.back(at: start + 0.5)
        #expect(playback.step == 1)
        #expect(playback.position(at: start + 0.5) == .init(hand: 1, time: whole, isGoingBack: true))
        playback.forward(at: start + 1)
        #expect(playback.step == 2 && playback.position(at: start + 1.5) == .init(hand: 1, time: 0.5))
        // Taken back while it slides on: from where it is.
        playback.back(at: start + 1.5)
        #expect(playback.step == 1)
        #expect(playback.position(at: start + 1.5) == .init(hand: 1, time: 0.5, isGoingBack: true))
        #expect(playback.hasSlid(at: start + 2) && playback.position(at: start + 2) == .init(hand: 1, time: 0))
    }

    // MARK: The clock

    /// **It steps once a hand's time, tapped still and on again**, and time away from it is
    /// one step and no more.
    @Test(arguments: BraidingPace.automatic)
    func theClockStepsAtThePaceChosen(pace: BraidingPace) throws {
        let seconds = try #require(pace.seconds)
        #expect((2...8).contains(seconds))
        var playback = BraidingPlayback(durations: [1.85])
        playback.open(at: pace)
        #expect(playback.isPaused && playback.due == nil)
        playback.tap(.forward, at: start)
        #expect(playback.step == 0 && playback.due == start + seconds)
        playback.stepIfDue(at: start + seconds - 0.1)
        #expect(playback.step == 0)
        playback.stepIfDue(at: start + seconds)
        #expect(playback.step == 1 && playback.due == start + 2 * seconds)
        playback.tap(.forward, at: start + seconds)
        #expect(playback.isPaused && playback.step == 1)
        playback.tap(.forward, at: start + seconds)
        playback.stepIfDue(at: start + 1_000)
        #expect(playback.step == 2 && playback.due == start + 1_000 + seconds)
    }

    // MARK: Dans

    /// **丸四つ組 has two hands a dan; 八つ金剛 four, and the setting back**, which is still
    /// of the dan. The dan goes up past its end, and down again going back.
    @Test(arguments: [(BraidPresetID.maruYotsu4, 2), (.yatsuKongoS8, 5)])
    func aDanIsCountedAtItsEnd(braid: BraidPresetID, steps: Int) throws {
        let session = try session(of: braid)
        for step in 1..<steps {
            session.forward()
            #expect(session.progress == BraidingProgress(dans: 0, hands: step))
        }
        session.forward()
        #expect(session.progress == BraidingProgress(dans: 1, hands: 0))
        #expect(session.dan(ofStep: session.playback.step) == 2)
        session.back()
        #expect(session.progress == BraidingProgress(dans: 0, hands: steps - 1))
        // Undoing the setting, the dan shown goes down once it is undone (追補1).
        let last = steps - 1, isSetting = session.stage.stations(ofStep: last).isSetting
        #expect(session.stepCounted(at: .init(hand: last, time: 0.5, isGoingBack: true)) == (isSetting ? steps : last))
        #expect(session.stepCounted(at: .init(hand: last, time: 0)) == last)
    }

    /// Every braid can be braided, and how far it has come says the step to go on from.
    @Test(arguments: BraidPresetCatalog.presets)
    func everyBraidGoesOnFromWhereItCameTo(preset: BraidPreset) throws {
        let first = try session(of: preset.id)
        for _ in 0..<40 {
            first.forward()
            let again = try session(of: preset.id, at: first.progress)
            #expect(again.playback.step == first.playback.step)
            #expect(again.dan(ofStep: again.playback.step) == first.progress.dans + 1)
        }
    }

    /// **返し組 is braided a hand a tap, every time, and counted as the book counts it**
    /// (Task 113 追補1): twelve dans a 工程, six of S and six of Z, and the hand-overs
    /// between them named and counted in none. Closed anywhere, it opens there again.
    @Test func theTurningBraidIsBraidedAHandATapInTwelveDans() throws {
        let session = try session(of: .yatsuKongoGaeshi8)
        let stage = session.stage
        #expect(stage.fastForwardSteps.isEmpty)
        #expect(stage.durations.allSatisfy { $0 == BraidStepTiming.normal.hand })
        let all = (0..<stage.stepCount).map { stage.stations(ofStep: $0) }
        #expect(all.filter { !$0.isSetting }.count == 12 * 4 + 2 * 4)
        #expect(all.allSatisfy { $0.handsInDan == 4 })
        #expect(all.filter { $0.handOver != nil && !$0.isSetting }.allSatisfy { $0.sentence.hasPrefix("持ち替え：") })
        var headings = [session.heading(ofStep: 0)]
        for _ in 0..<stage.stepCount {
            session.forward()
            let step = session.playback.step
            if headings.last != session.heading(ofStep: step) { headings.append(session.heading(ofStep: step)) }
            let again = try self.session(of: .yatsuKongoGaeshi8, at: session.progress)
            #expect(again.playback.step == step)
        }
        let dans = { (range: ClosedRange<Int>) in range.map { BraidingStrings.dan($0) } }
        #expect(headings == dans(1...6) + ["持ち替え"] + dans(7...12) + ["持ち替え", "13 段目"])
        #expect(session.progress == BraidingProgress(dans: 12, hands: 0))
        // Going back into a hand-over, it is named until its setting is undone.
        session.back()
        let last = session.playback.step
        #expect(session.heading(ofStep: session.stepCounted(at: .init(hand: last, time: 0.5, isGoingBack: true)))
                == "13 段目")
        #expect(session.heading(ofStep: last) == "持ち替え" && session.dan(ofStep: last) == 12)
    }

    /// **Every other braid is braided as it was** (Task 113 追補1): none has a dan worked
    /// again or a hand-over, so playing every time changes none of its steps.
    @Test(arguments: BraidPresetCatalog.presets.filter { $0.id != .yatsuKongoGaeshi8 })
    func everyOtherBraidIsBraidedAsItWas(preset: BraidPreset) throws {
        let recipe = try #require(BraidMethodCatalog.recipe(for: preset.id))
        let stand = try #require(BraidMethodCatalog.stand(for: recipe))
        let shown = try #require(BraidStepStage(recipe: recipe, stand: stand))
        let braided = try session(of: preset.id).stage
        #expect(braided.stepCount == shown.stepCount && braided.durations == shown.durations)
        for step in 0..<shown.stepCount {
            #expect(braided.stations(ofStep: step) == shown.stations(ofStep: step))
            #expect(braided.threads(atStep: step) == shown.threads(atStep: step))
            #expect(shown.stations(ofStep: step).handOver == nil)
        }
        #expect(shown.fastForwardSteps.isEmpty)
    }

    // MARK: Kept with the project

    @Test func howFarItHasComeIsKeptAndGoneOnFrom() throws {
        let store = store()
        try saveNew(.yatsuKongoS8, with: store)
        let id = try #require(store.currentProjectID)
        let saved = try #require(try service.load(id: id)?.updatedAt)
        store.requestBraiding()
        let braiding = try #require(store.braiding)
        for _ in 0..<7 { braiding.forward() }
        container.mainContext.rollback()

        let again = self.store(id)
        #expect(again.braidingProgress == BraidingProgress(dans: 1, hands: 2))
        #expect(!again.hasUnsavedChanges)
        #expect(try service.load(id: id)?.updatedAt == saved)
        again.requestBraiding()
        #expect(again.braiding?.playback.step == 7)
        again.braiding?.startAgain()
        #expect(self.store(id).braidingProgress == .none)
    }

    /// Other colours leave it; another braid begins again, and so does a copy.
    @Test func itStaysWithItsProjectAndItsBraid() throws {
        let store = store()
        try saveNew(.yatsuKongoS8, with: store)
        let id = try #require(store.currentProjectID)
        store.requestBraiding()
        store.braiding?.forward()
        let one = BraidingProgress(dans: 0, hands: 1)

        store.setColor(ThreadColorID(rawValue: "amerry-f-513"), at: 1)
        store.overwrite()
        #expect(store.braidingProgress == one)

        store.presentDuplicateSaveSheet()
        store.submitNameSheet()
        #expect(store.braidingProgress == .none)
        #expect(self.store(id).braidingProgress == one)

        let original = self.store(id)
        original.requestBraid(BraidPresetCatalog.kakuYatsu)
        original.overwrite()
        #expect(original.braidingProgress == .none)
    }

    /// **A project not saved as it stands is saved first**, and only then braided.
    @Test func aProjectIsSavedBeforeItIsBraided() throws {
        let store = store(startingWith: .maruYotsu4)
        store.requestBraiding()
        #expect(store.nameSheetPurpose == .newProject && store.braiding == nil)
        store.dismissNameSheet()
        store.nameSheetHasGone()
        #expect(store.braiding == nil)

        store.requestBraiding()
        store.proposedName = "丸四つ"
        store.submitNameSheet()
        store.nameSheetHasGone()
        #expect(store.isExistingProject && store.braiding != nil)

        store.braiding = nil
        store.setColor(ThreadColorID(rawValue: "amerry-f-513"), at: 1)
        store.requestBraiding()
        #expect(store.showsSaveBeforeBraiding && store.braiding == nil)
        store.overwriteAndBraid()
        #expect(!store.hasUnsavedChanges && store.braiding != nil)
    }

    @Test func aProjectWithNoBraidIsNotBraided() {
        let store = store()
        store.requestBraiding()
        #expect(store.braiding == nil && store.nameSheetPurpose == nil)
    }

    // MARK: The words

    @Test func aSentenceIsBrokenWhereItIsSaid() {
        #expect(BraidingWords.lines(of: "場所5の糸を、左回りに場所2の隣へ")
                == ["場所5の糸を、", "左回りに場所2の隣へ"])
        #expect(BraidingWords.lines(of: "1面の糸を3面へ、3面の糸を1面へ（時計回り、同時に）")
                == ["1面の糸を3面へ、", "3面の糸を1面へ", "（時計回り、同時に）"])
        #expect(BraidingWords.lines(of: "位置をそろえる") == ["位置をそろえる"])
    }

    /// **No braid's words are cut or small** on an iPhone 16 or an iPad (A16), either way
    /// up, at the standard and the largest text size.
    @Test(arguments: [
        CGSize(width: 369, height: 759), CGSize(width: 710, height: 372),
        CGSize(width: 796, height: 1_136), CGSize(width: 1_156, height: 776),
    ])
    func everyBraidsWordsFit(room: CGSize) throws {
        for (largeText, largest) in [(false, 54.0), (true, 95.0)] {
            let words = BraidingLayout(room: room, largeText: largeText).words
            for preset in BraidPresetCatalog.presets {
                let sentences = try session(of: preset.id).sentences
                let size = BraidingWords.size(of: sentences, in: words, largest: largest)
                #expect(size >= 22, "\(preset.id.rawValue) \(largeText) \(size)")
            }
        }
    }

    // MARK: -

    private var service: ProjectEditorPersistenceService {
        ProjectEditorPersistenceService(context: container.mainContext)
    }

    private func store(
        _ id: UUID? = nil, startingWith braid: BraidPresetID? = nil
    ) -> ProjectEditorStore {
        ProjectEditorStore(persistence: service, projectID: id, startingWith: braid)
    }

    private func saveNew(_ braid: BraidPresetID, with store: ProjectEditorStore) throws {
        store.requestBraid(try #require(BraidPresetCatalog.preset(for: braid)))
        store.confirmBraidChange()
        store.presentNewSaveSheet()
        store.proposedName = "組む作品"
        store.submitNameSheet()
        try #require(store.isExistingProject && !store.hasUnsavedChanges)
    }

    private func session(
        of braid: BraidPresetID, at progress: BraidingProgress = .none
    ) throws -> BraidingSession {
        let recipe = try #require(BraidMethodCatalog.recipe(for: braid))
        return try #require(BraidingSession(
            recipe: recipe, assignments: recipe.colouring, progress: progress, keep: { _ in }
        ))
    }
}
