import Foundation
import Testing
@testable import Kumihimo

/// Task 133: **鎖つなぎ組 and 八つ土筆組**, the textbook's p.54–55 and p.56–57 — eight threads, one in
/// the middle of each face and one on each border between two, and hands that change two threads
/// over against each other at once. Their solved shapes and their cards are read with the other
/// braids' (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are the stand, the hands, the
/// numbers and the lines of stitches.
@MainActor
struct KusariTsukushiTests {
    private nonisolated static let both = [BraidMethodCatalog.kusariTsunagi8Recipe, BraidMethodCatalog.yatsuTsukushi8Recipe]
    private var stand: BraidStand { BraidMethodCatalog.stand8 }

    private func stage(_ recipe: BraidRecipe) throws -> BraidStepStage {
        try #require(BraidStepStage(recipe: recipe, stand: stand))
    }

    private func sentences(_ recipe: BraidRecipe) throws -> [String] {
        let stage = try stage(recipe)
        return (0..<stage.handCount).map { stage.stations(ofHand: $0).sentence }
    }

    // MARK: The stand

    /// **Eight threads one by one, an eighth of a turn apart**, place 1 at the top and on
    /// clockwise — not in twos as the braids of the disk stand (`BraidStartingSlits`). They stand
    /// so after every hand, and no two are ever nearer.
    @Test(arguments: both)
    func theThreadsStandOneByOneEvenlyRound(recipe: BraidRecipe) throws {
        #expect(BraidMethodCatalog.stand(for: recipe) == stand)
        let working = try #require(BraidBookWorking(recipe: recipe, stand: stand))
        for place in 1...8 {
            let seat = try #require(working.homes[place])
            #expect(abs(BraidBookWorking.between(Double(place - 1) / 8, seat.turn)) < 1e-9 && seat.radius == 1, "place \(place)")
        }
        #expect(working.islandsAtStart.map(\.count) == Array(repeating: 1, count: 8))
        let homes = Set(working.homes.values.map(\.turn))
        for hand in working.hands {
            #expect(Set(hand.after.values.map(\.turn)) == homes)
            #expect(hand.adjustments.isEmpty && hand.setting == nil, "nothing to line up")
        }
    }

    /// **Only the four faces are marked on the stand**, as in the book's figures; a border between
    /// two has a thread and no sign.
    @Test(arguments: both)
    func onlyTheFacesAreMarked(recipe: BraidRecipe) throws {
        let labels = try stage(recipe).labels
        #expect(labels.map(\.text) == ["1面", "4面", "3面", "2面"])
        #expect(labels.map(\.turn) == [0, 0.25, 0.5, 0.75])
    }

    // MARK: The hands

    private static let upright = "1面の糸を3面へ、3面の糸を1面へ（時計回り、同時に）"
    private static let flat = "2面の糸を4面へ、4面の糸を2面へ（反時計回り、同時に）"
    private static let leftSlant = unbroken("1・2面の境の糸を3・4面の境へ、3・4面の境の糸を1・2面の境へ（時計回り、同時に）")
    private static let rightSlant = unbroken("2・3面の境の糸を4・1面の境へ、4・1面の境の糸を2・3面の境へ（反時計回り、同時に）")

    /// The sentence with the mark that keeps a line from breaking between the letters of 「1・2面の境」.
    private static func unbroken(_ sentence: String) -> String {
        ["1・2面の境", "2・3面の境", "3・4面の境", "4・1面の境"].reduce(sentence) {
            $0.replacingOccurrences(of: $1, with: $1.map(String.init).joined(separator: BraidStepsStrings.wordJoiner))
        }
    }

    /// **丸四つ組's words for 縦 and 横, and the book's names for the borders on the slant**: which
    /// thread is meant is plain from the sentence alone.
    @Test func theHandsSayTheBooksFigures() throws {
        #expect(try sentences(Self.both[0]) == [Self.upright, Self.flat, Self.leftSlant, Self.rightSlant])
        #expect(try sentences(Self.both[1])
                == [Self.upright, Self.flat, Self.upright, Self.flat, Self.leftSlant, Self.rightSlant])
        #expect(try Array(sentences(Self.both[0]).prefix(2))
                == { let four = try #require(BraidStepStage(recipe: BraidMethodCatalog.maruYotsu4Recipe, stand: BraidMethodCatalog.stand4))
                    return (0..<2).map { four.stations(ofHand: $0).sentence } }())
    }

    /// **A border's name is never broken over two lines, and VoiceOver reads it plain.**
    @Test func theNameOfABorderStaysWhole() throws {
        for sentence in try sentences(Self.both[0]).suffix(2) {
            #expect(sentence.components(separatedBy: BraidStepsStrings.wordJoiner).count == 4 * 5 + 1, "four names, five joins each")
        }
        #expect(BraidStepsStrings.accessibilityValue(count: nil, sentence: Self.leftSlant)
                == "1・2面の境の糸を3・4面の境へ、3・4面の境の糸を1・2面の境へ（時計回り、同時に）")
    }

    /// **八つ土筆組's 【1】【2】 and 【3】【4】 are the same two hands, told apart by their number**: the
    /// second time the threads of 1面 and 3面 are the other way about, back where they began.
    @Test func theHandsWorkedTwiceAreToldApartByTheirNumber() throws {
        let stage = try stage(Self.both[1])
        #expect(stage.handCount == 6 && stage.stepCount == 6)
        #expect(BraidStepsStrings.count(3, of: stage.handCount) != BraidStepsStrings.count(1, of: stage.handCount))
        let working = try #require(BraidBookWorking(recipe: Self.both[1], stand: stand))
        #expect(working.hands[2].before[1] == working.homes[5] && working.hands[2].after[1] == working.homes[1])
        #expect(working.hands[3].after == working.homes)
    }

    /// The threads each hand takes, the book's hand for each, and the way they go; each goes
    /// half a turn, the two of them at once.
    @Test(arguments: both)
    func eachHandChangesTwoOverAgainstEachOther(recipe: BraidRecipe) throws {
        let stage = try stage(recipe)
        let of: [String: (Set<Int>, BraidStepWay)] = [
            Self.upright: ([1, 5], .clockwise), Self.flat: ([3, 7], .anticlockwise),
            Self.leftSlant: ([4, 8], .clockwise), Self.rightSlant: ([2, 6], .anticlockwise),
        ]
        for index in 0..<stage.handCount {
            let hand = stage.stations(ofHand: index)
            let (threads, way) = try #require(of[hand.sentence])
            #expect(hand.carried == threads, "hand \(index + 1)")
            #expect(hand.arrows.count == 2 && hand.arrows.allSatisfy { $0.way == way && abs($0.turnsRound - 0.5) < 1e-9 })
            #expect(hand.inTurn.isEmpty)
        }
        #expect(try #require(recipe.standHands).hands.allSatisfy { $0.carries.map(\.hand) == [.right, .left] })
    }

    // MARK: The numbers

    /// **The dan the hands work is the dan the solved section is**: 鎖つなぎ組's changes every pair,
    /// 八つ土筆組's the slanting pairs alone, whose upright and flat threads are home already. Every
    /// thread is home after two, and the colours of the starting figure after one, as the book's
    /// 「1段目終了」 shows.
    @Test(arguments: zip(both, [Set(1...8), [2, 4, 6, 8]]))
    func aDanIsASectionAndTheColoursComeBack(recipe: BraidRecipe, changed: Set<Int>) throws {
        let round = try #require(BraidBookWorking(recipe: recipe, stand: stand)).round
        #expect(round.count == 1)
        let dan = try #require(round.first).ends
        #expect(dan == Dictionary(uniqueKeysWithValues: (1...8).map { ($0, changed.contains($0) ? ($0 + 3) % 8 + 1 : $0) }))
        let colours = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID) })
        #expect(dan.allSatisfy { colours[$0.key] == colours[$0.value] })

        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 2 && section.turn == 0)
        let next = section.threadsOfSectionZero(inSection: 1)
        for (from, to) in dan { #expect(next[to] == from, "place \(from)") }
    }

    /// **The tables are cycles of the stand**: 鎖つなぎ組's is one, and 八つ土筆組 is worked as two in
    /// turn, 縦 and 横 alone and then all four, since a table carries a thread once.
    @Test func theTablesCarryTheThreadsTheHandsDo() throws {
        func carried(_ recipe: BraidRecipe) throws -> [[Int]] {
            try #require(recipe.methods(on: stand)).flatMap { $0.steps.map { $0.moves.map(\.from) } }
        }
        let four = [[1, 5], [7, 3], [8, 4], [6, 2]]
        #expect(try carried(Self.both[0]) == four)
        #expect(try carried(Self.both[1]) == Array(four.prefix(2)) + four)
        for recipe in Self.both {
            let hands = try #require(BraidBookWorking(recipe: recipe, stand: stand)).round.flatMap(\.hands)
            #expect(try carried(recipe).map(Set.init) == hands.map { Set($0.carries.map(\.thread)) })
        }
    }

    // MARK: The lines

    /// What is seen of a solid from the direction `front`, the thread nearest the eye in each small
    /// patch: patches along the cord by columns across it.
    private func seen(_ section: BraidSilkSection, front: Double, along: Int = 24, across: Int = 20) -> [[Int?]] {
        let points = section.silks.flatMap { silk in
            silk.points.map { point in
                let (y, z) = (Double(point.y), Double(point.z))
                return (x: Double(point.x) / section.length, across: y * sin(front) - z * cos(front),
                        height: y * cos(front) + z * sin(front), thread: silk.thread)
            }
        }
        let low = points.map(\.across).min() ?? 0, high = points.map(\.across).max() ?? 1
        var nearest = Array(repeating: Array(repeating: (height: -Double.infinity, thread: Int?.none), count: across), count: along)
        for point in points {
            let row = min(along - 1, Int((point.x - point.x.rounded(.down)) * Double(along)))
            let column = min(across - 1, Int((point.across - low) / (high - low) * Double(across)))
            if point.height > nearest[row][column].height { nearest[row][column] = (point.height, point.thread) }
        }
        return nearest.map { $0.map(\.thread) }
    }

    /// **「各方向で組んだ糸が、それぞれ1本の鎖のような線になります」** (p.55): each pair stands in a line of
    /// its own along the cord, over the place it is worked at and over against it, and from there
    /// the middle of the cord shows hardly any other.
    @Test(arguments: both)
    func eachPairMakesALineAlongTheCord(recipe: BraidRecipe) throws {
        let section = try SharedMeshes.section(recipe.id)
        // 1面 is north, a quarter turn on from the angles' y, and the places go clockwise.
        for (place, pair) in [(1, [1, 5]), (3, [3, 7]), (8, [4, 8]), (2, [2, 6])] {
            for side in [0.0, .pi] {
                let front = Double.pi / 2 - Double(place - 1) * .pi / 4 + side
                let middle = seen(section, front: front).flatMap { $0[9...10] }.compactMap { $0 }
                let own = Double(middle.filter(pair.contains).count) / Double(max(middle.count, 1))
                #expect(own > 0.8, "place \(place): \(own)")
            }
        }
    }

    // MARK: The colours and the presets

    /// **The starting figures' two colours**: 縦 pink in 鎖つなぎ組 (p.54), 右斜め in 八つ土筆組 (p.56).
    @Test(arguments: zip(both, [[1, 5], [2, 6]]))
    func itsColouringIsTheStartingFigures(recipe: BraidRecipe, pink: [Int]) {
        let byPosition = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID.rawValue) })
        #expect((1...8).allSatisfy { byPosition[$0] == (pink.contains($0) ? "amerry-f-505" : "amerry-f-528") })
    }

    @Test func theyComeAfterTheOtherBraidsOfEight() {
        #expect(BraidPresetCatalog.availablePresets(threadCount: 8).suffix(3).map(\.displayName) == ["唐八つ", "鎖つなぎ", "八つ土筆"])
        for (preset, id, pages) in [
            (BraidPresetCatalog.kusariTsunagi, BraidPresetID.kusariTsunagi8, "54–55"),
            (BraidPresetCatalog.yatsuTsukushi, .yatsuTsukushi8, "56–57"),
        ] {
            #expect(BraidMethodCatalog.recipe(for: id)?.id == preset.id.rawValue)
            #expect(preset.prototypeNotice
                    == "手順は『かわいい組ひもの教科書』p.\(pages)から。"
                    + "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。")
        }
    }
}
