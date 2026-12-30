import Foundation
import Testing
@testable import Kumihimo

/// Task 140: **十二金剛返し組**, the textbook's p.42–43 — six dan of S, a hand-over of six threads,
/// six dan of Z, a hand-over back. Its solved shape and its card are read with the other braids'
/// (`BraidSilkSectionTests`, `BraidSilkMeshTests`), and that it is braided a hand a tap in twelve
/// dans with the other two 返し組 (`BraidingModeTests`); here are its hands and its numbers.
@MainActor
struct JuniKongoGaeshiTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.juniKongoGaeshi12Recipe }
    private var steps: [BraidBookStep] { recipe.rounds.flatMap(\.bookSteps) }

    /// The book's moves, worked slit by slit: who is in each slit before each step.
    private func worked(_ steps: [BraidBookStep]) throws -> [[Int: Int]] {
        let starts = try #require(recipe.startingSlits).placeOneOnward
        var slits = Dictionary(uniqueKeysWithValues: starts.enumerated().map { ($0.element, $0.offset + 1) })
        var states = [slits]
        for step in steps {
            let lifted = try step.moves.map { try #require(slits[$0.from]) }
            for move in step.moves { slits[move.from] = nil }
            for (move, thread) in zip(step.moves, lifted) {
                #expect(slits[move.to] == nil)
                slits[move.to] = thread
            }
            states.append(slits)
        }
        return states
    }

    // MARK: One 工程

    /// **After one 工程 every thread is on the slit it began at, and not before**, worked on the book's
    /// own disk; its slits after six dan of S and after six of Z are the red ones of the book's figures
    /// [4] and [9]; and the solved section's every thread is home after one section.
    @Test func oneKouteiBringsEveryThreadHome() throws {
        #expect(steps.count == 12 * 3 + 2 * 6)
        #expect(steps.flatMap(\.moves).count == 84)
        let states = try worked(steps)
        for (done, slits) in states.enumerated() {
            #expect((slits == states[0]) == (done == 0 || done == steps.count), "after \(done)")
        }
        #expect(states[18].keys.sorted() == [2, 3, 7, 8, 12, 13, 18, 19, 23, 24, 28, 29])
        #expect(states[42].keys.sorted() == [1, 5, 6, 11, 12, 16, 17, 21, 22, 27, 28, 32])
        #expect(try #require(recipe.worked(on: BraidMethodCatalog.stand12)).derivation.repeatCycleCount == 6)
        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 1 && section.turn == 0)
    }

    /// **Each run is 十二金剛組's own dan**: the S of p.41 and the Z of p.40, hand by hand but for the
    /// slits the pairs have come to. The six pairs are not evenly apart, so Z's fits in two of the
    /// thirty-two ways and S's in none.
    @Test func theRunsAreTheTwoSpirals() throws {
        func dan(_ steps: ArraySlice<BraidBookStep>) -> Set<BraidMove> { Set(steps.flatMap(\.moves)) }
        func turned(_ moves: Set<BraidMove>, by notches: Int) -> Set<BraidMove> {
            Set(moves.map { BraidMove(from: ($0.from - 1 + notches) % 32 + 1, to: ($0.to - 1 + notches) % 32 + 1) })
        }
        let s = dan(BraidMethodCatalog.juniKongoSDisk.bookSteps.prefix(3))
        let z = dan(BraidMethodCatalog.juniKongoZDisk.bookSteps.prefix(3))
        #expect(dan(steps[0..<3]) == s)
        #expect((0..<32).filter { turned(z, by: $0) == dan(steps[24..<27]) } == [5, 21])
        #expect(!(0..<32).contains { turned(s, by: $0) == dan(steps[24..<27]) })
    }

    /// **Half a round on, the braid is itself in the mirror**, slit n at 24 − n, figure by figure of the
    /// book's and in order: what the shape was solved by (`Scripts/task140/`). (A hand-over is one figure of
    /// six threads there.) Z begun with the pair p.40 begins with is not, though its every dan has the same hands.
    @Test func halfARoundOnItIsItsOwnMirror() {
        func over(_ slit: Int) -> Int { ((23 - slit) % 32 + 32) % 32 + 1 }
        func figures(_ steps: ArraySlice<BraidBookStep>) -> [Set<BraidMove>] {
            steps.filter { !$0.isHandOver }.map { Set($0.moves) } + [Set(steps.filter(\.isHandOver).flatMap(\.moves))]
        }
        func isItsOwnMirror(_ steps: [BraidBookStep]) -> Bool {
            figures(steps[0..<24]).map { Set($0.map { BraidMove(from: over($0.from), to: over($0.to)) }) }
                == figures(steps[24..<48])
        }
        #expect(isItsOwnMirror(steps))
        var other = steps
        for dan in stride(from: 24, to: 42, by: 3) {
            other.replaceSubrange(dan..<(dan + 3), with: [steps[dan + 2], steps[dan], steps[dan + 1]])
        }
        #expect(!isItsOwnMirror(other))
    }

    // MARK: The turn

    /// **The first pair after the hand-over is the textbook's [6]**, and after [10] it is [1] again; and
    /// a hand-over moves the six threads the dan before it laid, every one over its partner alone.
    @Test func theHandOversAreTheBooks() throws {
        #expect(steps.indices.filter { steps[$0].isHandOver } == Array(18..<24) + Array(42..<48))
        #expect(steps[24].moves == [BraidMove(from: 7, to: 21), BraidMove(from: 23, to: 5)])
        #expect(steps[0].moves == [BraidMove(from: 17, to: 3), BraidMove(from: 1, to: 19)])
        let states = try worked(steps)
        for start in [18, 42] {
            let laid = Set((start - 3..<start).flatMap { step in steps[step].moves.compactMap { states[step][$0.from] } })
            let handed = (start..<start + 6).flatMap { step in steps[step].moves.compactMap { states[step][$0.from] } }
            #expect(handed.count == 6 && Set(handed) == laid)
            for step in start..<start + 6 {
                let move = try #require(steps[step].moves.first)
                let way = (move.to - move.from + 48) % 32 - 16
                #expect(steps[step].moves.count == 1 && abs(way) == 2)
                #expect(states[step][(move.from - 1 + way / 2 + 32) % 32 + 1] != nil)
            }
        }
    }

    // MARK: The steps

    /// **The S dan, the hand-over, the Z dan and the hand-over back, each told once and by name**: a dan
    /// is three hands and not four, and the two hand-overs are six hands each of one thread over the
    /// thread beside it, set back once at their end.
    @Test func theDansAreThreeHandsAndTheHandOversSix() throws {
        let stage = try #require(BraidStepStage(recipe: recipe, stand: BraidMethodCatalog.stand12))
        let round = stage.working.round
        #expect(round.map(\.hands.count) == [3, 6, 3, 6])
        #expect(round.map(\.repeats) == [6, 1, 6, 1])
        #expect(round.map { $0.hands.first?.name } == ["Sの組み", "持ち替え", "Zの組み", "持ち替え"])
        let ways: [BraidStepWay] = [.anticlockwise, .anticlockwise, .clockwise, .clockwise]
        for (dan, way) in zip(round, ways) {
            #expect(dan.hands.flatMap(\.carries).allSatisfy { $0.way == way })
            #expect(dan.hands.dropLast().allSatisfy { $0.setting == nil })
        }
        for dan in [round[0], round[2]] {
            #expect(dan.hands.allSatisfy { !$0.isHandOver && $0.carries.count == 2 && $0.carries.allSatisfy { $0.over.count == 4 } })
        }
        for dan in [round[1], round[3]] {
            #expect(dan.hands.allSatisfy { $0.isHandOver && $0.carries.count == 1 && $0.carries[0].over.count == 1 })
            #expect(Set(dan.hands.flatMap(\.carries).map(\.thread)).count == 6)
        }
        let said = (0..<stage.handCount).map { stage.stations(ofHand: $0).sentence }
        #expect(said.count == 18)
        #expect(said[0..<3].allSatisfy { $0.hasPrefix("Sの組み（この3手を6回くり返す）：") })
        #expect(said[9..<12].allSatisfy { $0.hasPrefix("Zの組み（この3手を6回くり返す）：") })
        #expect((said[3..<9] + said[12..<18]).allSatisfy { $0.hasPrefix("持ち替え：") && $0.contains("隣の糸を越えて") })
        #expect(stage.fastForwardSteps.count == 2)
    }

    // MARK: The preset

    /// The textbook is cited, and **nothing is said to be fitted to a photograph**, as 十六金剛's three say.
    @Test func theNoticeCitesTheTextbook() {
        let preset = BraidPresetCatalog.juniKongoGaeshi
        #expect(preset.prototypeNotice == "手順は『かわいい組ひもの教科書』p.42–43（12S&Z-スパイラル）から。"
                + "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。")
        #expect(preset.displayName == "十二金剛返し" && preset.savedName == "十二金剛返し" && recipe.name == "十二金剛返し組")
    }

    /// **十二金剛組's places and colours**: p.42's starting figure is p.41's and p.40's.
    @Test func itsPlacesAndColoursAreTheSpirals() {
        for spiral in [BraidMethodCatalog.juniKongoS12Recipe, BraidMethodCatalog.juniKongoZ12Recipe] {
            #expect(recipe.startingSlits == spiral.startingSlits && recipe.colouring == spiral.colouring)
        }
    }
}
