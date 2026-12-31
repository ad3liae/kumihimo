import Foundation
import Testing
@testable import Kumihimo

/// Task 134: **変わり唐八つ組**, the textbook's p.62–63 — 唐八つ組's seven figures with the
/// fifth and the sixth the other way about. Its solved shape and its card are read with the
/// other braids' (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are its hands and its
/// numbers, beside 唐八つ組's.
@MainActor
struct KawariKaraYatsuTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.kawariKaraYatsu8Recipe }
    private var kara: BraidRecipe { BraidMethodCatalog.karaYatsu8Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand8 }

    private func working(_ recipe: BraidRecipe) throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    private func passes(_ moves: [BraidMove], from resting: [Int: Int], around count: Int) throws -> [String] {
        var at = resting
        return try moves.map { move in
            let lifted = at.removeValue(forKey: move.from)
            let thread = try #require(lifted)
            #expect(at[move.to] == nil)
            let forward = (move.to - move.from + count) % count
            let (way, far) = forward * 2 < count ? (1, forward) : (-1, count - forward)
            let over = (1..<max(far, 1)).compactMap { at[(move.from - 1 + way * $0 + count) % count + 1] }
            at[move.to] = thread
            return "\(thread) \(way) \(over)"
        }
    }

    // MARK: The seven figures

    /// **The book's twelve moves in seven figures, slit to slit, and after them every slit
    /// of the start holds a thread again**, each thread where 唐八つ組's dan takes it.
    @Test func oneDanOfTheSevenFiguresComesBackToTheStartingSlits() throws {
        let starts = try #require(recipe.startingSlits).placeOneOnward
        #expect(starts == [4, 5, 12, 13, 20, 21, 28, 29])
        let steps = recipe.notation.bookSteps
        let figures: [[(Int, Int)]] = [
            [(4, 14)], [(5, 27)], [(20, 30)], [(21, 11)],
            [(13, 5), (28, 4)], [(12, 20), (29, 21)], [(11, 12), (14, 13), (30, 29), (27, 28)],
        ]
        #expect(steps.map(\.moves) == figures.map { $0.map { BraidMove(from: $0.0, to: $0.1) } })
        #expect(steps.allSatisfy { $0.isAHand && !$0.isHandOver })
        var slits = Dictionary(uniqueKeysWithValues: starts.enumerated().map { ($0.element, $0.offset + 1) })
        for move in steps.flatMap(\.moves) {
            #expect(slits[move.to] == nil)
            slits[move.to] = slits.removeValue(forKey: move.from)
        }
        let placeOf = Dictionary(uniqueKeysWithValues: starts.enumerated().map { ($0.element, $0.offset + 1) })
        var goes = [Int: Int]()
        for (slit, thread) in slits { goes[thread] = placeOf[slit] }
        #expect(goes == [1: 4, 2: 7, 3: 5, 4: 2, 5: 8, 6: 3, 7: 1, 8: 6])
    }

    /// **The fifth and the sixth are 唐八つ組's the other way about, and nothing else is
    /// changed**: the same starting slits, the other five figures the same and in the same
    /// order.
    @Test func onlyTheFifthAndTheSixthAreTheOtherWayAbout() {
        let these = recipe.notation.bookSteps, others = kara.notation.bookSteps
        #expect(these.count == 7 && others.count == 7)
        #expect(these[4] == others[5] && these[5] == others[4] && these[4] != these[5])
        for figure in [0, 1, 2, 3, 6] { #expect(these[figure] == others[figure], "figure \(figure + 1)") }
        #expect(recipe.startingSlits?.placeOneOnward == kara.startingSlits?.placeOneOnward)
        #expect(recipe.notation.moves != kara.notation.moves)
    }

    /// **What that changes: of two neighbours, which passes over the other.** Here 4 goes
    /// over 3 and 7 over 8; in 唐八つ組 3 goes over 4 and 8 over 7. Every thread goes the same
    /// way round to the same place in both.
    @Test func theOtherOfTwoNeighboursGoesOver() throws {
        let these = try working(recipe).hands.flatMap(\.carries), others = try working(kara).hands.flatMap(\.carries)
        for thread in 1...8 {
            #expect(these.filter { $0.thread == thread }.map(\.way) == others.filter { $0.thread == thread }.map(\.way))
        }
        func over(_ carries: [BraidBookWorking.Move]) -> Set<[Int]> {
            Set(carries.flatMap { carry in carry.over.map { [carry.thread, $0] } })
        }
        #expect(over(these).subtracting(over(others)) == [[4, 3], [7, 8]])
        #expect(over(others).subtracting(over(these)) == [[3, 4], [8, 7]])
    }

    /// **Seven hands a dan, a figure a hand**: each thread is carried once, 1, 3, 5 and 7
    /// clockwise and the others anticlockwise, and 【7】 slides the four that were crossed
    /// back a slit, over none.
    @Test func sevenHandsADanAndTheLastSlidesFour() throws {
        let working = try working(recipe)
        #expect(working.handsADan == 7)
        #expect(working.round.map(\.hands.count) == [7] && working.round.map(\.repeats) == [1])
        let hands = working.hands
        #expect(hands.count == 7 && hands.allSatisfy { $0.adjustments.isEmpty })
        #expect(hands.map { $0.carries.map(\.thread) } == [[1], [2], [5], [6], [4, 7], [3, 8], [6, 1, 5, 2]])
        #expect(hands.map { $0.carries.map { Set($0.over) } } == [
            [[2, 3, 4]], [[8, 7]], [[6, 2, 7, 8]], [[1, 4, 3]],
            [[3, 6], [8, 5]], [[1], [2]], [[], [], [], []],
        ])
        for carry in hands.prefix(6).flatMap(\.carries) {
            #expect(carry.way == (carry.thread % 2 == 1 ? .clockwise : .anticlockwise), "thread \(carry.thread)")
        }
        #expect(hands[6].carries.map(\.way) == [.clockwise, .anticlockwise, .anticlockwise, .clockwise])
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        // The last goes over none: it lines up, and is not counted (Task 142).
        #expect(stage.handCount == 6 && stage.stepCount == 7 && stage.fastForwardSteps.isEmpty)
    }

    /// **The table is the book's figures on the stand's notches**: every move between the
    /// same threads, going over the same ones.
    @Test func theTableGoesOverWhatTheBooksMovesDo() throws {
        let notation = recipe.notation
        let starts = try #require(recipe.startingSlits).placeOneOnward
        let slits = Dictionary(uniqueKeysWithValues: starts.enumerated().map { ($0.element, $0.offset + 1) })
        let book = try passes(notation.bookSteps.flatMap(\.moves), from: slits, around: 32)
        let table = try passes(notation.moves, from: notation.standPositionByRestingNotch, around: notation.notchCount)
        #expect(notation.moves.count == 12 && table == book)
    }

    // MARK: The words

    /// 唐八つ組's seven sentences, the fifth and the sixth the other way about.
    @Test func theHandsAreSaidByTheirPlaces() throws {
        func sentences(_ recipe: BraidRecipe) throws -> [String] {
            let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
            return (0..<7).map { stage.stations(ofStep: $0).sentence }
        }
        let these = try sentences(recipe), others = try sentences(kara)
        #expect(these == [
            "場所1の糸を、右回りに場所4の隣へ",
            "場所2の糸を、左回りに場所7の隣へ",
            "場所5の糸を、右回りに場所8の隣へ",
            "場所6の糸を、左回りに場所3の隣へ",
            "場所4の糸を左回りに場所2へ、場所7の糸を右回りに場所1へ",
            "場所3の糸を右回りに場所5へ、場所8の糸を左回りに場所6へ",
            "位置をそろえる",
        ])
        #expect(these == [0, 1, 2, 3, 5, 4, 6].map { others[$0] })
    }

    // MARK: The numbers

    /// **Every thread is home after four dan and none before**, by the book's hands and by
    /// the table alike; and **a dan takes the thread at a place where the next solved
    /// section has it begin** — the app's places are the section's numbers.
    @Test func everyThreadIsHomeAfterFourDanAndADanIsASection() throws {
        let dan = try #require(try working(recipe).round.first).ends
        var at = Dictionary(uniqueKeysWithValues: (1...8).map { ($0, $0) })
        for done in 1...4 {
            for thread in 1...8 { at[thread] = dan[try #require(at[thread])] }
            #expect((1...8).filter { at[$0] == $0 } == (done == 4 ? Array(1...8) : []), "after \(done)")
        }
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.repeatCycleCount == 4)
        let table = (worked.method.steps + [worked.method.closing]).flatMap(\.moves)
        #expect(Dictionary(uniqueKeysWithValues: table.map { ($0.from, $0.to) }) == dan)

        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 4 && section.turn == 0)
        let next = section.threadsOfSectionZero(inSection: 1)
        for (from, to) in dan { #expect(next[to] == from, "place \(from)") }
    }

    // MARK: The colours and the preset

    /// **The starting figure's two** (p.62), 唐八つ組's in the same places: the north and the
    /// south pairs peach, the east and the west ones violet.
    @Test func itsColouringIsTheStartingFigures() {
        let byPosition = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID.rawValue) })
        #expect((1...8).map { byPosition[$0] } == [
            "amerry-f-504", "amerry-f-504", "amerry-f-511", "amerry-f-511",
            "amerry-f-504", "amerry-f-504", "amerry-f-511", "amerry-f-511",
        ])
    }

    /// **Right after 唐八つ in the list**, and its notice cites the pages.
    @Test func itComesRightAfterKaraYatsu() throws {
        let names = BraidPresetCatalog.availablePresets(threadCount: 8).map(\.displayName)
        let at = try #require(names.firstIndex(of: "唐八つ"))
        #expect(names[at + 1] == "変わり唐八つ")
        #expect(BraidMethodCatalog.recipe(for: .kawariKaraYatsu8) == recipe)
        #expect(BraidPresetCatalog.kawariKaraYatsu.savedName == "変わり唐八つ")
        #expect(BraidPresetCatalog.kawariKaraYatsu.prototypeNotice
                == "手順は『かわいい組ひもの教科書』p.62–63から。"
                + "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。")
    }
}
