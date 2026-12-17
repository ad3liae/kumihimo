import Foundation
import SwiftData
import Testing
@testable import Kumihimo

/// Task 113: **八つ金剛返し組**, the textbook's p.38–39 — six dan of S, a hand-over,
/// six dan of Z, a hand-over back. Its solved shape and its card are read with the
/// other braids' (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are its hands,
/// its numbers, and the steps that no other braid has: the hand-overs, and the dan
/// worked again fast-forwarded (Task 069).
@MainActor
struct YatsuKongoGaeshiTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.yatsuKongoGaeshi8Recipe }

    private func stage() throws -> BraidStepStage {
        try #require(BraidStepStage(recipe: recipe, stand: BraidMethodCatalog.stand8))
    }

    private func between(_ from: Double, _ to: Double) -> Double { BraidBookWorking.between(from, to) }

    // MARK: One 工程

    /// **After one 工程 every thread is on the slit it began at, and not before**
    /// (p.39: 「スリット番号は、必ず【組みはじめ】と同じ」), worked on the book's own
    /// disk, slit by slit; and so is the solved section's every thread, after one
    /// section.
    @Test func oneKouteiBringsEveryThreadHome() throws {
        let starts = BraidMethodCatalog.yatsuKongoGaeshiStartingSlits
        #expect(starts == [1, 2, 9, 10, 17, 18, 25, 26])
        let home = Dictionary(uniqueKeysWithValues: starts.enumerated().map { ($0.element, $0.offset + 1) })
        var slits = home
        let steps = recipe.rounds.flatMap(\.bookSteps)
        // Twelve dan of four hands, and the two hand-overs' four each.
        #expect(steps.count == 12 * 4 + 2 * 4)
        for (index, step) in steps.enumerated() {
            for move in step.moves {
                #expect(slits[move.to] == nil)
                slits[move.to] = slits.removeValue(forKey: move.from)
            }
            #expect((slits == home) == (index == steps.count - 1), "step \(index + 1)")
        }
        #expect(try #require(recipe.worked(on: BraidMethodCatalog.stand8)).derivation.repeatCycleCount == 6)
        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 1 && section.turn == 0)
    }

    // MARK: The steps

    /// **The S dan, the hand-over, the Z dan and the hand-over back, each told once
    /// and by name**, and the hand-overs go as the book's arrows do: [4] 8→6 and on,
    /// anticlockwise, [8] 32→2 and on, clockwise, each over the thread beside it.
    @Test func theHandOversAreNamedAndGoTheWayOfTheBooksArrows() throws {
        let stage = try stage()
        let round = stage.working.round
        #expect(round.map(\.hands.count) == [4, 4, 4, 4])
        #expect(round.map(\.repeats) == [6, 1, 6, 1])
        #expect(round.map { $0.hands.first?.name } == ["Sの組み", "持ち替え", "Zの組み", "持ち替え"])
        let ways: [BraidStepWay] = [.anticlockwise, .anticlockwise, .clockwise, .clockwise]
        for (dan, way) in zip(round, ways) {
            #expect(dan.hands.flatMap(\.carries).allSatisfy { $0.way == way })
        }
        for dan in [round[1], round[3]] {
            #expect(dan.hands.allSatisfy { $0.isHandOver && $0.carries.allSatisfy { $0.over.count == 1 } })
        }
        let said = (0..<stage.handCount).map { stage.stations(ofHand: $0).sentence }
        #expect(said[0..<4].allSatisfy { $0.hasPrefix("Sの組み（この4手を6回くり返す）：") })
        #expect(said[8..<12].allSatisfy { $0.hasPrefix("Zの組み（この4手を6回くり返す）：") })
        #expect((said[4..<8] + said[12..<16]).allSatisfy {
            $0.hasPrefix("持ち替え：") && $0.contains("隣の糸を越えて")
        })
        // The stand is turned as the book's figure is: 1・2 left of the top.
        let first = stage.labels.filter { ["1", "2"].contains($0.text) }.map { between(0, $0.turn) }
        #expect(first.count == 2 && first.allSatisfy { (-0.125..<0).contains($0) })
    }

    /// **The dan's second to sixth times are one step, every hand really worked**
    /// (Task 069): nothing lit, no arrow, counted as they go, and said to be done at
    /// once with 「視差効果を減らす」. In the detail's steps; braided at the stand, every
    /// time is played (Task 113 追補1, `BraidingModeTests`).
    @Test func theDanWorkedAgainIsFastForwarded() throws {
        let stage = try stage()
        let fast = stage.fastForwardSteps.sorted()
        #expect(fast.count == 2)
        for (step, name) in zip(fast, ["Sの組み", "Zの組み"]) {
            let moments = stage.moments(ofStep: step)
            #expect(moments.count == 5 * 5, "four hands and a setting, five times more")
            #expect(moments.allSatisfy { $0.stations.isFastForward && $0.stations.arrows.isEmpty })
            #expect(moments.first?.stations.sentence == "\(name)（この4手をくり返す 2 / 6）")
            #expect(moments.last?.stations.sentence == "\(name)（この4手をくり返す 6 / 6）")
            #expect(stage.moment(atStep: step, time: 0, reduceMotion: true).stations.sentence
                    == "\(name)（この4手を6回くり返した）")
        }
        for step in 0..<stage.stepCount where !stage.fastForwardSteps.contains(step) {
            #expect(stage.durations[step] == BraidStepTiming.normal.hand)
        }
    }

    /// **The colours are the braid's own**: as the first hand-over begins, every
    /// place holds the thread the book's twenty-four hands have brought there; and
    /// after a round every thread is back, so it goes on without a jump.
    @Test func theColoursAreTheBraidsOwn() throws {
        let stage = try stage()
        let working = stage.working
        func place(_ turn: Double) -> Int? {
            working.homes.first { abs(between($0.value.turn, turn)) < 1e-9 }?.key
        }
        let step = try #require((0..<stage.stepCount).first {
            stage.stations(ofStep: $0).sentence.hasPrefix("持ち替え：")
        })
        let before = stage.stations(ofStep: step).before
        var shown = [Int: Int]()
        for (ball, thread) in stage.threads(atStep: step) {
            shown[try #require(before[ball].flatMap { place($0.turn) })] = thread
        }
        let real = try #require(working.hands.firstIndex { $0.isHandOver })
        #expect(real == 24)
        var worked = [Int: Int]()
        for (thread, seat) in working.hands[real].before {
            worked[try #require(place(seat.turn))] = thread
        }
        #expect(shown == worked)
        #expect(stage.threads(atStep: stage.stepCount) == stage.threads(atStep: 0))
    }

    /// **Mustard and rose** (Task 113 追補1): the photograph's two threads, on the slits
    /// the starting figure has them on.
    @Test func itsColouringIsMustardAndRose() {
        let byPosition = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID.rawValue) })
        #expect([1, 2, 5, 6].map { byPosition[$0] } == Array(repeating: "amerry-f-503", count: 4))
        #expect([3, 4, 7, 8].map { byPosition[$0] } == Array(repeating: "amerry-f-505", count: 4))
    }

    // MARK: A project from before

    /// **A project saved with it before Task 098 opens with it again**, its colours
    /// on the places they were chosen for.
    @Test func aProjectOfTheFormerBraidOpensWithThisOne() throws {
        let container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        let colours = (1...8).map { ThreadAssignment(position: $0, colorID: ThreadColorCatalog.colors[$0].id) }
        let id = UUID()
        container.mainContext.insert(KumihimoProject(
            id: id, name: "前の版の作品", braidTypeName: "八つ金剛返し",
            selectedBraidRecipeID: "yatsu-kongo-gaeshi-8", threadCount: 8, threadAssignments: colours
        ))
        try container.mainContext.save()
        let store = ProjectEditorStore(
            persistence: ProjectEditorPersistenceService(context: container.mainContext), projectID: id
        )
        #expect(!store.hasLoadError && store.draft.unhandledBraid == nil)
        #expect(store.draft.selectedBraidPresetID == .yatsuKongoGaeshi8)
        #expect(store.draft.threadAssignments == colours && !store.hasUnsavedChanges)
    }
}
