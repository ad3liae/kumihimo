import Foundation
import Testing
@testable import Kumihimo

/// Tasks 135 and 136: **丸唐組**, the recipe book's p.66 — sixteen threads, four to a face, four
/// hands a dan, two threads each over against each other, 「時計回りと反時計回りに2本飛ばして」. Its
/// solved shape and its card are read with the other braids' (`BraidSilkSectionTests`,
/// `BraidSilkMeshTests`); here are its hands, its numbers and its roundness.
@MainActor
struct MarukaraTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.marukara16Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand16 }

    private func working() throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    private func stage() throws -> BraidStepStage {
        try #require(BraidStepStage(recipe: recipe, stand: stand))
    }

    // MARK: The hands

    /// **The four hands take the threads the book's figures do**, from the places 平唐組's stand at.
    /// Its 【5】, 「組みやすい位置に置き直す」, is the setting after the dan.
    @Test func theHandsAreTheBooksFigures() throws {
        #expect(BraidMethodCatalog.stand(for: recipe) == stand)
        #expect(try working().homes
                == (try #require(BraidBookWorking(recipe: BraidMethodCatalog.hirakara16Recipe, stand: stand))).homes)
        let stage = try stage()
        #expect(stage.handCount == 4)
        let hands = (0..<stage.handCount).map { stage.stations(ofHand: $0) }
        #expect(hands.map(\.sentence) == [
            "1面の左から2番目の糸を4面の奥へ、3面の右から2番目の糸を2面の手前へ（時計回り、同時に）",
            "4面の中央の糸を3面の右端へ、2面の中央の糸を1面の左端へ（時計回り、同時に）",
            "1面の右から2番目の糸を2面の奥へ、3面の左から2番目の糸を4面の手前へ（反時計回り、同時に）",
            "4面の中央の糸を1面の右端へ、2面の中央の糸を3面の左端へ（反時計回り、同時に）",
        ])
        #expect(hands.map(\.carried) == [[16, 8], [4, 12], [1, 9], [5, 13]])
        #expect(stage.labels.map(\.text) == ["1面", "4面", "3面", "2面"])
        #expect(stage.stepCount == 5)
        #expect(stage.setting(afterHand: 3)?.sentence == "位置をそろえる")
        #expect(try working().hands.map { $0.islands.map(\.count) } == [[3, 5, 3, 5], [4, 4, 4, 4], [3, 5, 3, 5], [4, 4, 4, 4]])
    }

    /// **時計回り in 【1】 and 【2】, 反時計回り in 【3】 and 【4】**, and the two of a hand at once: they
    /// never meet, so neither arrow breaks the other.
    @Test func twoHandsGoClockwiseAndTwoTheOtherWay() throws {
        let stage = try stage()
        let hands = (0..<4).map { stage.stations(ofHand: $0) }
        #expect(hands.map { Set($0.ways.values) } == [[.clockwise], [.clockwise], [.anticlockwise], [.anticlockwise]])
        #expect(hands.allSatisfy { $0.inTurn.isEmpty && !$0.arrows.contains(where: \.isOver) })
        #expect(recipe.notation.stepReading == .oneStepAnInstant)
        let place = recipe.notation.standPositionByRestingNotch
        #expect(recipe.notation.braidingMoves.map { place[$0.from] } == [16, 8, 4, 12, 1, 9, 5, 13])
        #expect(recipe.notation.repositioningMoves.count == 16)
    }

    /// **The last two hands lay a thread at a face's end next to one laid at the next face's end**,
    /// as 平唐組's do (`HirakaraTests`): it stands halfway between that one and its face's own end
    /// thread, not in front of either; and no two bobbins stand on one spot after any hand.
    @Test func noBobbinStandsInFrontOfAnother() throws {
        let hands = try working().hands
        for (hand, laid, own, next) in [(2, 1, 14, 12), (2, 9, 6, 4), (3, 5, 2, 16), (3, 13, 10, 8)] {
            let after = hands[hand].after
            let at = try #require(after[laid]), end = try #require(after[own]), other = try #require(after[next])
            let toEnd = BraidBookWorking.between(at.turn, end.turn), toOther = BraidBookWorking.between(at.turn, other.turn)
            #expect(toEnd * toOther < 0, "thread \(laid) stands between")
            #expect(abs(abs(toEnd) - 0.025) < 1e-9 && abs(abs(toOther) - 0.025) < 1e-9, "thread \(laid), halfway")
        }
        for (hand, seats) in hands.map(\.after).enumerated() {
            #expect(seats.count == 16)
            for (a, first) in seats {
                for (b, second) in seats where a < b {
                    #expect(abs(BraidBookWorking.between(first.turn, second.turn)) > 0.02, "hand \(hand + 1): \(a) and \(b)")
                }
            }
        }
    }

    // MARK: The numbers

    /// **Every thread is home after eight dan, the sample's colours after two** (the book's b: on
    /// every face yellow, two blue, yellow); and a dan takes the thread at a place where the next
    /// solved section has it begin — the app's places are the section's numbers.
    @Test func theThreadsAreHomeAfterEightDanAndTheColoursAfterTwo() throws {
        let round = try working().round
        #expect(round.count == 1)
        let dan = try #require(round.first).ends
        #expect(dan == [
            1: 14, 2: 1, 3: 4, 4: 7, 5: 2, 6: 5, 7: 8, 8: 11, 9: 6, 10: 9, 11: 12, 12: 15, 13: 10, 14: 13, 15: 16, 16: 3,
        ])
        let colours = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID) })
        #expect(dan.allSatisfy { colours[$0.key] != colours[$0.value] })
        #expect(dan.allSatisfy { colours[$0.key] == dan[$0.value].flatMap { colours[$0] } })
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.repeatCycleCount == 8)

        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 8 && section.turn == 0)
        let next = section.threadsOfSectionZero(inSection: 1)
        for (from, to) in dan { #expect(next[to] == from, "place \(from)") }
    }

    // MARK: The solid

    /// **It is round, and none of its eight columns of stitches has sunk**: the outline's widest is
    /// at most a tenth more than its narrowest; seen from outside, the threads that go clockwise and
    /// those that go the other way take turns eight times round, in columns alike in width, and in
    /// every one of them some silk comes to within 0.25 D of the farthest.
    @Test func itIsRoundAndEveryColumnShows() throws {
        let section = try SharedMeshes.section(recipe.id)
        #expect(section.outline.widest / section.outline.narrowest < 1.10)
        let clockwise: Set = [3, 4, 7, 8, 11, 12, 15, 16]
        struct Outermost { var radius = 0.0, thread = 0 }
        // The outermost silk at every five degrees round and every eighth of the dan along.
        let (steps, pieces) = (72, 8)
        var seen = [[Outermost]](repeating: [Outermost](repeating: Outermost(), count: pieces), count: steps)
        for silk in section.silks {
            for point in silk.points {
                let (y, z) = (Double(point.y), Double(point.z))
                let round = atan2(z, y) / (2 * .pi), along = Double(point.x) / section.length
                let step = min(Int((round - round.rounded(.down)) * Double(steps)), steps - 1)
                let piece = min(Int((along - along.rounded(.down)) * Double(pieces)), pieces - 1)
                let radius = (y * y + z * z).squareRoot()
                if radius > seen[step][piece].radius { seen[step][piece] = Outermost(radius: radius, thread: silk.thread) }
            }
        }
        let leading = seen.map { step in step.filter { clockwise.contains($0.thread) }.count * 2 > pieces }
        let first = try #require((0..<steps).first { leading[$0] != leading[($0 + steps - 1) % steps] })
        var columns = [[Int]]()
        for step in (0..<steps).map({ (first + $0) % steps }) {
            if let last = columns.last?.last, leading[last] == leading[step] {
                columns[columns.count - 1].append(step)
            } else {
                columns.append([step])
            }
        }
        #expect(columns.count == 8 && columns.allSatisfy { (6...12).contains($0.count) }, "\(columns.map(\.count))")
        let reaches = columns.map { column in column.flatMap { seen[$0].map(\.radius) }.max() ?? 0 }
        let farthest = reaches.max() ?? 0
        #expect(reaches.allSatisfy { farthest - $0 < 0.25 }, "\(reaches)")
        #expect(abs(2 * farthest + section.silkDiameter - 5.4) < 0.001)
    }

    // MARK: The preset

    /// **It says that the solid is held round**: the threads' pull alone does not make it so.
    @Test func itsNoticeSaysItIsHeldRound() throws {
        #expect(BraidPresetCatalog.marukara.displayName == "丸唐" && recipe.name == "丸唐組")
        #expect(BraidMethodCatalog.recipe(for: .marukara16) == recipe)
        #expect(BraidPresetCatalog.marukara.prototypeNotice
                == "手順は『うつくしい組ひもと小物のレシピ』p.66から。"
                + "立体は、まわりから丸く押さえたときの形です。丸く押さえた中で、絹糸の長さが最も短くなる形を計算で解いたものです。"
                + "締め具合は実物と違うことがあります。")
        #expect(BraidPresetCatalog.marukara.crossSectionProfile == .round)
        let listed = BraidPresetCatalog.presets.map(\.id)
        #expect(listed.firstIndex(of: .marukara16).map { listed[$0 + 1] } == .hirakara16)
    }
}
