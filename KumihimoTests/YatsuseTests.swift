import Foundation
import Testing
@testable import Kumihimo

/// Task 124: **八つ瀬組**, the textbook's p.66–67 — ten figures, two of them of two threads
/// slid a slit aside, and 「1段目終了」. Its solved shape and its card are read with the
/// other braids' (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are its hands and
/// its numbers, beside 江戸八つ組's.
@MainActor
struct YatsuseTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.yatsuse8Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand8 }

    private func working(_ recipe: BraidRecipe? = nil) throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe ?? self.recipe, stand: stand))
    }

    // MARK: The ten figures

    /// **The book's twelve moves in ten figures, slit to slit, and after them every slit
    /// of the start holds a thread again**: worked on the book's own disk, the thread at
    /// place 1 is at place 3, and so on — where 江戸八つ組's dan takes them.
    @Test func oneDanOfTheTenFiguresComesBackToTheStartingSlits() throws {
        let starts = try #require(recipe.startingSlits).placeOneOnward
        #expect(starts == [4, 5, 12, 13, 20, 21, 28, 29])
        let steps = recipe.notation.bookSteps
        let figures: [[(Int, Int)]] = [
            [(12, 11), (28, 27)], [(4, 12)], [(20, 28)], [(11, 20)], [(27, 4)],
            [(13, 14), (29, 30)], [(5, 29)], [(21, 13)], [(14, 5)], [(30, 21)],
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
        #expect(goes == [1: 3, 2: 8, 3: 5, 4: 2, 5: 7, 6: 4, 7: 1, 8: 6])
    }

    /// **Ten hands a dan, a figure a hand**: 【1】 and 【6】 slide two threads a slit aside
    /// and go over none; each of the others carries one thread **over two**, 【2】〜【5】
    /// clockwise and 【7】〜【10】 anticlockwise (p.67 「2本の糸を飛びこしながら」).
    @Test func tenHandsADanAndEachCarryGoesOverTwo() throws {
        let working = try working()
        #expect(working.handsADan == 10)
        #expect(working.round.map(\.hands.count) == [10] && working.round.map(\.repeats) == [1])
        let hands = working.hands
        #expect(hands.count == 10 && hands.allSatisfy { $0.adjustments.isEmpty })
        #expect(hands.map { $0.carries.map(\.thread) } == [[3, 7], [1], [5], [3], [7], [4, 8], [2], [6], [4], [8]])
        #expect(hands.map { $0.carries.map { Set($0.over) } } == [
            [[], []], [[2, 3]], [[6, 7]], [[4, 1]], [[8, 5]],
            [[], []], [[8, 7]], [[4, 3]], [[1, 6]], [[5, 2]],
        ])
        // The slides go against the hands they make room for.
        #expect(hands.map { Set($0.carries.map(\.way)) } == [
            [.anticlockwise], [.clockwise], [.clockwise], [.clockwise], [.clockwise],
            [.clockwise], [.anticlockwise], [.anticlockwise], [.anticlockwise], [.anticlockwise],
        ])
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        // The two that go over none line up, and are not counted (Task 142).
        #expect(stage.handCount == 8 && stage.stepCount == 10 && stage.fastForwardSteps.isEmpty)
    }

    /// **江戸八つ組's dan and this one part only in what the threads go over**: the stand
    /// drawn alike, every thread carried the same way to the same place, over one thread
    /// there and over that one and another here.
    @Test func itPartsFromEdoYatsuOnlyInWhatItGoesOver() throws {
        let edo = try working(BraidMethodCatalog.edoYatsu8Recipe), ours = try working()
        #expect(ours.homes == edo.homes)
        #expect(try #require(ours.round.first).ends == (try #require(edo.round.first)).ends)
        func carried(_ working: BraidBookWorking) -> [Int: BraidBookWorking.Move] {
            Dictionary(uniqueKeysWithValues: working.hands.flatMap(\.carries).filter { !$0.over.isEmpty }
                .map { ($0.thread, $0) })
        }
        let (theirs, own) = (carried(edo), carried(ours))
        #expect(theirs.count == 8 && own.count == 8)
        for thread in 1...8 {
            let (one, two) = (try #require(theirs[thread]), try #require(own[thread]))
            #expect(one.way == two.way && one.over.count == 1 && two.over.count == 2, "thread \(thread)")
            #expect(Set(two.over).isSuperset(of: one.over), "thread \(thread)")
        }
    }

    /// **The table is the book's figures on the stand's notches**: every move between the
    /// same threads, going over the same ones.
    @Test func theTableGoesOverWhatTheBooksMovesDo() throws {
        func passes(_ moves: [BraidMove], from resting: [Int: Int], around count: Int) throws -> [String] {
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
        let notation = recipe.notation
        let starts = try #require(recipe.startingSlits).placeOneOnward
        let slits = Dictionary(uniqueKeysWithValues: starts.enumerated().map { ($0.element, $0.offset + 1) })
        let book = try passes(notation.bookSteps.flatMap(\.moves), from: slits, around: 32)
        let table = try passes(notation.moves, from: notation.standPositionByRestingNotch, around: notation.notchCount)
        #expect(notation.moves.count == 12 && table == book)
    }

    // MARK: The words

    /// 【1】 and 【6】 line the threads up (Task 142); 【4】, 【5】, 【9】 and 【10】: a thread
    /// carried on from beside its place.
    @Test func theHandsAreSaidByTheirPlaces() throws {
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        #expect((0..<10).map { stage.stations(ofStep: $0).sentence } == [
            "位置をそろえる",
            "場所1の糸を、右回りに場所3へ",
            "場所5の糸を、右回りに場所7へ",
            "場所3の隣の糸を、右回りに場所5へ",
            "場所7の隣の糸を、右回りに場所1へ",
            "位置をそろえる",
            "場所2の糸を、左回りに場所8へ",
            "場所6の糸を、左回りに場所4へ",
            "場所4の隣の糸を、左回りに場所2へ",
            "場所8の隣の糸を、左回りに場所6へ",
        ])
    }

    // MARK: The numbers

    /// **Every thread is home after four dan and none before**, by the book's hands and by
    /// the table alike; and **a dan takes the thread at a place where the next solved
    /// section has it begin** — the app's places are the section's numbers.
    @Test func everyThreadIsHomeAfterFourDanAndADanIsASection() throws {
        let dan = try #require(try working().round.first).ends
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

    // MARK: The colours

    /// **The starting figure's four** (p.66): 4・20 rose, 5・21 off-white, 12・28 turquoise,
    /// 13・29 pale yellow-green.
    @Test func itsColouringIsTheStartingFigures() {
        let byPosition = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID.rawValue) })
        #expect((1...8).map { byPosition[$0] } == [
            "amerry-f-505", "amerry-f-501", "amerry-f-528", "amerry-f-530",
            "amerry-f-505", "amerry-f-501", "amerry-f-528", "amerry-f-530",
        ])
    }
}
