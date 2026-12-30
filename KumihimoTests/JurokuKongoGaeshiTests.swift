import Foundation
import Testing
@testable import Kumihimo

/// Task 137: **十六金剛返し組**, the textbook's p.46–47 — six dan of S, a hand-over of eight
/// threads, six dan of Z, a hand-over back. Its solved shape and its card are read with the other
/// braids' (`BraidSilkSectionTests`, `BraidSilkMeshTests`), and that it is braided a hand a tap in
/// twelve dans with 八つ金剛返し組 (`BraidingModeTests`); here are its hands and its numbers.
@MainActor
struct JurokuKongoGaeshiTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.jurokuKongoGaeshi16Recipe }

    private func stage() throws -> BraidStepStage {
        try #require(BraidStepStage(recipe: recipe, stand: BraidMethodCatalog.stand16))
    }

    /// The book's moves, worked slit by slit: who is in each slit before each step.
    private func worked(_ steps: [BraidBookStep]) throws -> [[Int: Int]] {
        var slits = try home()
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

    private func home() throws -> [Int: Int] {
        let starts = try #require(recipe.startingSlits).placeOneOnward
        return Dictionary(uniqueKeysWithValues: starts.enumerated().map { ($0.element, $0.offset + 1) })
    }

    // MARK: One 工程

    /// **After one 工程 every thread is on the slit it began at, and not before**, worked on the
    /// book's own disk; its slits after six dan of S and after six of Z are the red ones of the book's
    /// figures [5] and [11]; and the solved section's every thread is home after one section.
    @Test func oneKouteiBringsEveryThreadHome() throws {
        let steps = recipe.rounds.flatMap(\.bookSteps)
        #expect(steps.count == 12 * 4 + 2 * 8)
        let states = try worked(steps)
        let home = try home()
        for (done, slits) in states.enumerated() {
            #expect((slits == home) == (done == 0 || done == steps.count), "after \(done)")
        }
        let afterSixOfS = [3, 4, 7, 8, 11, 12, 15, 16, 19, 20, 23, 24, 27, 28, 31, 32]
        let afterSixOfZ = [1, 4, 5, 8, 9, 12, 13, 16, 17, 20, 21, 24, 25, 28, 29, 32]
        #expect(states[24].keys.sorted() == afterSixOfS)
        #expect(states[56].keys.sorted() == afterSixOfZ)
        #expect(try #require(recipe.worked(on: BraidMethodCatalog.stand16)).derivation.repeatCycleCount == 6)
        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 1 && section.turn == 0)
    }

    /// **Each run is 十六金剛組's own dan**: the S of p.45 and the Z of p.44, hand by hand but for the
    /// slits the pairs have come to.
    @Test func theRunsAreTheTwoSpirals() throws {
        let steps = recipe.rounds.flatMap(\.bookSteps)
        func dan(_ steps: ArraySlice<BraidBookStep>) -> Set<BraidMove> { Set(steps.flatMap(\.moves)) }
        func turned(_ moves: Set<BraidMove>, by notches: Int) -> Set<BraidMove> {
            Set(moves.map { BraidMove(from: ($0.from - 1 + notches) % 32 + 1, to: ($0.to - 1 + notches) % 32 + 1) })
        }
        let s = dan(BraidMethodCatalog.jurokuKongoSDisk.bookSteps.prefix(4))
        let z = dan(BraidMethodCatalog.jurokuKongoZDisk.bookSteps.prefix(4))
        #expect(dan(steps[0..<4]) == s)
        #expect((0..<32).contains { turned(z, by: $0) == dan(steps[32..<36]) })
        #expect(!(0..<32).contains { turned(s, by: $0) == dan(steps[32..<36]) })
    }

    // MARK: The turn

    /// How far on, in slits clockwise, the pair the run after a hand-over begins with stands from the pair
    /// laid last before it: the pair next to it is four away. The two of a hand are over against each
    /// other, so of the two distances the short one.
    private func firstPair(after handOver: Range<Int>, in steps: [BraidBookStep]) throws -> Int {
        let states = try worked(steps)
        func pair(of thread: Int, in slits: [Int: Int]) throws -> Double {
            let slit = try #require(slits.first { $0.value == thread }?.key)
            let on = slits[slit % 32 + 1] != nil
            return Double(slit) + (on ? 0.5 : -0.5)
        }
        let slits = states[handOver.upperBound]
        let laid = try #require(steps[handOver.lowerBound - 1].moves.first)
        let last = try pair(of: try #require(states[handOver.lowerBound][laid.to]), in: slits)
        let lifted = try #require(steps[handOver.upperBound].moves.first)
        let first = try pair(of: try #require(slits[lifted.from]), in: slits)
        let away = Int((first - last).rounded())
        return ((away + 8) % 16 + 16) % 16 - 8
    }

    /// **The first pair after the hand-over is the textbook's [7]**: 7→21 and 23→5, the pair next
    /// anticlockwise from the one laid last, which S would have taken next; and after [12] the mirror
    /// of it, [1] again. **The recipe book's p.64 begins on the other side**, and its order put in this
    /// one's place is told from it.
    @Test func afterTheHandOverThePairIsTheTextbooks() throws {
        let steps = recipe.rounds.flatMap(\.bookSteps)
        #expect(steps[24..<32].allSatisfy(\.isHandOver) && !steps[23].isHandOver && !steps[32].isHandOver)
        #expect(steps[32].moves == [BraidMove(from: 7, to: 21), BraidMove(from: 23, to: 5)])
        #expect(steps[0].moves == [BraidMove(from: 17, to: 3), BraidMove(from: 1, to: 19)])
        #expect(try firstPair(after: 24..<32, in: steps) == -4)
        #expect(try firstPair(after: 56..<64, in: steps + steps) == 4)

        var recipeBooks = steps
        for dan in stride(from: 32, to: 56, by: 4) {
            recipeBooks.replaceSubrange(dan..<(dan + 4), with: steps[(dan + 2)..<(dan + 4)] + steps[dan..<(dan + 2)])
        }
        #expect(try firstPair(after: 24..<32, in: recipeBooks) == 4)
        #expect(recipeBooks[32].moves != steps[32].moves)
    }

    // MARK: The steps

    /// **The S dan, the hand-over, the Z dan and the hand-over back, each told once and by name**, the
    /// two hand-overs eight hands each of one thread over the thread beside it, set back once at their end.
    @Test func theHandOversAreEightHands() throws {
        let stage = try stage()
        let round = stage.working.round
        #expect(round.map(\.hands.count) == [4, 8, 4, 8])
        #expect(round.map(\.repeats) == [6, 1, 6, 1])
        #expect(round.map { $0.hands.first?.name } == ["Sの組み", "持ち替え", "Zの組み", "持ち替え"])
        let ways: [BraidStepWay] = [.anticlockwise, .anticlockwise, .clockwise, .clockwise]
        for (dan, way) in zip(round, ways) {
            #expect(dan.hands.flatMap(\.carries).allSatisfy { $0.way == way })
            #expect(dan.hands.dropLast().allSatisfy { $0.setting == nil })
        }
        for dan in [round[0], round[2]] {
            #expect(dan.hands.allSatisfy { !$0.isHandOver && $0.carries.count == 2 && $0.carries.allSatisfy { $0.over.count == 6 } })
        }
        for dan in [round[1], round[3]] {
            #expect(dan.hands.allSatisfy { $0.isHandOver && $0.carries.count == 1 && $0.carries[0].over.count == 1 })
            #expect(Set(dan.hands.flatMap(\.carries).map(\.thread)).count == 8)
        }
        let said = (0..<stage.handCount).map { stage.stations(ofHand: $0).sentence }
        #expect(said[0..<4].allSatisfy { $0.hasPrefix("Sの組み（この4手を6回くり返す）：") })
        #expect(said[12..<16].allSatisfy { $0.hasPrefix("Zの組み（この4手を6回くり返す）：") })
        #expect((said[4..<12] + said[16..<24]).allSatisfy { $0.hasPrefix("持ち替え：") && $0.contains("隣の糸を越えて") })
        #expect(stage.fastForwardSteps.count == 2)
    }

    // MARK: The preset

    /// **The steps are the textbook's alone** (Task 137 追補1): the recipe book turns another way, and is
    /// cited for its photographs only (Task 139).
    @Test func theNoticeCitesTheTextbook() {
        let preset = BraidPresetCatalog.jurokuKongoGaeshi
        #expect(preset.prototypeNotice == "手順は『かわいい組ひもの教科書』p.46–47（16S&Z-スパイラル）から。"
                + "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。"
                + "1段の長さとねじれの角は、『うつくしい組ひもと小物のレシピ』の写真に合わせています。")
        #expect(preset.displayName == "十六金剛返し" && preset.savedName == "十六金剛返し" && recipe.name == "十六金剛返し組")
    }

    /// **The recipe book's four colours where its figure has them**, a pair and the pair opposite one
    /// colour: peach, yellow-green, light blue and mustard, clockwise from places 1 and 2.
    @Test func itsColouringIsTheRecipeBooksFigure() {
        let codes = recipe.colouring.sorted { $0.position < $1.position }.map(\.colorID.rawValue)
        let pairs = ["504", "530", "512", "503", "504", "530", "512", "503"]
        #expect(codes == pairs.flatMap { [String](repeating: "amerry-f-\($0)", count: 2) })
    }
}
