import Foundation
import Testing
@testable import Kumihimo

/// Task 131: **内記組**, the recipe book's p.68–69 — eight figures of two threads each. Its solved
/// shape and its card are read with the other braids' (`BraidSilkSectionTests`,
/// `BraidSilkMeshTests`); here are its hands, its numbers, that the textbook's hands are the same
/// braid, and what its notice says.
@MainActor
struct NaikiTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.naiki16Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand16 }

    private func working() throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    // MARK: The eight figures

    /// **The book's eight figures as the step animation says them**: 【1】〜【4】 clockwise, 【5】〜【8】
    /// anticlockwise, the two threads over against each other, named in the book's order.
    @Test func theHandsAreSaidByTheirPlaces() throws {
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        #expect((0..<stage.handCount).map { stage.stations(ofHand: $0).sentence } == [
            "場所1の糸を右回りに場所3の隣へ、場所9の糸を右回りに場所11の隣へ",
            "場所3の糸を右回りに場所5の隣へ、場所11の糸を右回りに場所13の隣へ",
            "場所5の糸を右回りに場所7の隣へ、場所13の糸を右回りに場所15の隣へ",
            "場所15の糸を右回りに場所1へ、場所7の糸を右回りに場所9へ",
            "場所2の糸を左回りに場所16の隣へ、場所10の糸を左回りに場所8の隣へ",
            "場所16の糸を左回りに場所14の隣へ、場所8の糸を左回りに場所6の隣へ",
            "場所14の糸を左回りに場所12の隣へ、場所6の糸を左回りに場所4の隣へ",
            "場所4の糸を左回りに場所2へ、場所12の糸を左回りに場所10へ",
        ])
        // The dan ends in the starting form: nothing to line up after it.
        #expect(stage.stepCount == 8 && stage.fastForwardSteps.isEmpty)
    }

    /// **Each thread goes over the one beside it and lands beside the next pair**, and every hand
    /// but the first begins with its pairs even, as the book's figures do: the pair a hand lifts
    /// from closes up as it settles.
    @Test func everyThreadGoesOverItsPartnerAndThePairsCloseUp() throws {
        let working = try working()
        #expect(working.handsADan == 8 && working.hands.count == 8)
        let carries = working.hands.map { $0.carries.map(\.thread) }
        #expect(carries == [[1, 9], [3, 11], [5, 13], [15, 7], [2, 10], [16, 8], [14, 6], [4, 12]])
        let over = working.hands.map { $0.carries.map(\.over) }
        // The first four over the partners they began beside, the others over those that came.
        #expect(over == [[[2], [10]], [[4], [12]], [[6], [14]], [[16], [8]], [[15], [7]], [[13], [5]], [[11], [3]], [[1], [9]]])
        for (index, hand) in working.hands.enumerated() {
            #expect(hand.carries.allSatisfy { $0.way == (index < 4 ? .clockwise : .anticlockwise) })
            #expect(hand.adjustments.count == ([0, 4].contains(index) ? 0 : 2), "hand \(index + 1)")
            #expect(hand.setting == nil)
        }
        #expect(working.islandsAtStart.map(\.count) == Array(repeating: 2, count: 8))
        #expect(working.hands[3].islands.map(\.count) == Array(repeating: 2, count: 8))
        #expect(working.hands[7].islands.map(\.count) == Array(repeating: 2, count: 8))
    }

    /// **Only the two threads a hand carries are lit**, not the two that close up after it, which
    /// would hide which they are.
    @Test func onlyTheThreadsAHandCarriesAreLit() throws {
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        for hand in 0..<stage.handCount {
            let stations = stage.stations(ofHand: hand)
            #expect(stations.arrows.count == 2)
            for time in stride(from: 0.0, through: BraidStepTiming.normal.hand, by: 0.05) {
                let frame = BraidStepFrame.at(time, of: stations, carried: stations.carried, reduceMotion: false)
                let lit = Set(frame.balls.filter(\.isCarried).map(\.thread))
                #expect(lit.isEmpty || lit == stations.carried, "hand \(hand + 1) at \(time)")
            }
        }
    }

    /// **The stand is drawn the way the book's figure is**: the pair 1・2 at the top, eight pairs
    /// evenly apart.
    @Test func theStandIsDrawnWithAPairAtTheTop() throws {
        let homes = try working().homes
        for pair in 0..<8 {
            let one = try #require(homes[2 * pair + 1]).turn, two = try #require(homes[2 * pair + 2]).turn
            let middle = one + BraidBookWorking.between(one, two) / 2
            #expect(abs(BraidBookWorking.between(middle, Double(pair) / 8)) < 1e-9, "pair \(pair + 1)")
            #expect(BraidBookWorking.between(one, two) > 0)
        }
    }

    // MARK: The numbers

    /// **Every thread is home after eight dan and none before**, two places on a dan for the odd
    /// and two back for the even; and **a dan takes the thread at a place where the next solved
    /// section has it begin** — the app's places are the section's numbers.
    @Test func everyThreadIsHomeAfterEightDanAndADanIsASection() throws {
        let round = try working().round
        #expect(round.count == 1)
        let dan = try #require(round.first).ends
        #expect(dan == Dictionary(uniqueKeysWithValues: (1...16).map { place in
            (place, (place - 1 + (place % 2 == 1 ? 2 : 14)) % 16 + 1)
        }))
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.repeatCycleCount == 8)

        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 8 && section.turn == 0 && section.front == nil)
        let next = section.threadsOfSectionZero(inSection: 1)
        for (from, to) in dan { #expect(next[to] == from, "place \(from)") }
    }

    /// **The textbook's eighteen figures are the same braid** (p.102–103, one thread each on the
    /// disk): a dan of them carries every thread the same way over the same one thread to the same
    /// place.
    @Test func theTextbooksHandsAreTheSameBraid() throws {
        let printed = [
            (1, 4), (29, 1), (25, 29), (21, 25), (17, 21), (13, 17), (9, 13), (5, 9), (4, 5),
            (2, 31), (6, 2), (10, 6), (14, 10), (18, 14), (22, 18), (26, 22), (30, 26), (31, 30),
        ]
        let slits = try #require(recipe.startingSlits)
        let disk = try #require(BookDiskKongo.rounds(
            source: "the textbook p.102-103", placeOneOnward: slits.placeOneOnward,
            rounds: [[Array(printed.prefix(9)), Array(printed.suffix(9))]], everyNumberAHand: true
        )?.first)
        let theirs = try #require(BraidBookWorking(recipe: BraidRecipe(
            id: "the-textbooks", name: "", notation: disk, colouring: recipe.colouring, shape: BraidShapeValues(),
            startingSlits: slits, handsADan: 18
        ), stand: stand))
        func carried(_ working: BraidBookWorking) -> [Int: BraidBookWorking.Move] {
            Dictionary(working.hands.flatMap(\.carries).filter { !$0.over.isEmpty }.map { ($0.thread, $0) }) { one, _ in one }
        }
        let ours = try working()
        #expect(carried(ours).count == 16 && carried(ours) == carried(theirs))
        #expect(ours.round.map(\.ends) == theirs.round.map(\.ends))
    }

    // MARK: The preset

    /// **The notice says three things** (Task 131 追補2): whose hands they are, that the cord comes
    /// up a tube and is drawn pressed flat, and that the shape is worked out. The hands say nothing
    /// of the tube.
    @Test func theNoticeSaysItIsATubePressedFlat() throws {
        #expect(BraidPresetCatalog.naiki.prototypeNotice
            == "手順は『うつくしい組ひもと小物のレシピ』p.68–69から。筒の形に組み上がる紐で、立体はそれを平らにつぶしたときの形です。"
            + "平らにつぶした中で、絹糸の長さが最も短くなる形を計算で解いたものです。締め具合は実物と違うことがあります。")
        #expect(BraidPresetCatalog.naiki.displayName == "内記" && recipe.name == "内記組")
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        #expect((0..<stage.stepCount).allSatisfy { !stage.stations(ofStep: $0).sentence.contains("筒") })
    }

    /// **The kind of cut is as wide as the solved outline is.**
    @Test func theCutIsAsFlatAsTheSolvedOne() throws {
        guard case .flat(let ratio) = BraidPresetCatalog.naiki.crossSectionProfile else {
            Issue.record("not flat")
            return
        }
        let outline = try SharedMeshes.section(recipe.id).outline
        #expect(abs(Double(ratio) - outline.widest / outline.narrowest) < 0.01)
    }

    /// **Coloured as p.68 has it**: red at 3・11, white at 7・15, navy at the other twelve.
    @Test func itIsColouredAsTheBookHasIt() {
        let codes = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID.rawValue) })
        #expect(codes.count == 16)
        for place in 1...16 {
            let code = [3: "508", 11: "508", 7: "501", 15: "501"][place] ?? "514"
            #expect(codes[place] == "amerry-f-\(code)", "place \(place)")
        }
    }
}
