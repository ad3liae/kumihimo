import Foundation
import Testing
@testable import Kumihimo

/// Task 102: 角八つ組, the textbook's p.58–59. Its solved shape, its card and its
/// turn to the camera are read with the other braids'
/// (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are its hands and its
/// numbers.
@MainActor
struct KakuYatsuTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.kakuYatsu8Recipe }

    private func stage() throws -> BraidStepStage {
        try #require(BraidStepStage(recipe: recipe, stand: BraidMethodCatalog.stand8))
    }

    /// Where a dan leaves the thread that stood at each place, off the book's hands.
    private func aDan() throws -> [Int: Int] {
        let round = try #require(BraidBookWorking(recipe: recipe, stand: BraidMethodCatalog.stand8)).round
        #expect(round.count == 1)
        return try #require(round.first).ends
    }

    // MARK: The hands

    /// **The four hands take the threads the book's figures circle, and go the way
    /// their arrows do**: 1 clockwise and 3 anticlockwise round the rim, 2 and 4
    /// over the mirror.
    @Test func theHandsAreTheBooksFigures() throws {
        let stage = try stage()
        #expect((0..<stage.handCount).map { stage.stations(ofHand: $0).sentence } == [
            "1面の右端の糸を4面の奥へ、3面の左端の糸を2面の手前へ（時計回り、同時に）",
            "2面の中央の糸を1面の右端へ、4面の中央の糸を3面の左端へ（左手・右手）",
            "1面の左端の糸を2面の奥へ、3面の右端の糸を4面の手前へ（反時計回り、同時に）",
            "2面の中央の糸を3面の右端へ、4面の中央の糸を1面の左端へ（左手・右手）",
        ])
        // The places the threads began at, and the way each hand goes.
        let hands = (0..<stage.handCount).map { stage.stations(ofHand: $0) }
        #expect(hands.map(\.carried) == [[2, 6], [7, 3], [1, 5], [8, 4]])
        #expect(hands.map { Set($0.ways.values) } == [[.clockwise], [.across], [.anticlockwise], [.across]])
        #expect(stage.labels.map(\.text) == ["1面", "4面", "3面", "2面"])
    }

    /// **A thread is laid where the figures draw its landing**: hand 1's at the outer
    /// ends of 4面 and 2面, so each is a face of three, and the thread hand 2 takes
    /// is the middle one.
    @Test func handOneMakesFacesOfThreeAndHandTwoTakesTheirMiddles() throws {
        let stage = try stage()
        let after = stage.stations(ofHand: 0).after
        // Clockwise round the stand from the thread left alone on 1面.
        let round = after.sorted { $0.value.turn < $1.value.turn }.map(\.key)
        let from = try #require(round.firstIndex(of: 1))
        #expect(Array(round[from...] + round[..<from]) == [1, 2, 3, 4, 5, 6, 7, 8])
        let islands = try #require(BraidBookWorking(recipe: recipe, stand: BraidMethodCatalog.stand8))
            .hands[0].islands
        #expect(islands == [[1], [2, 3, 4], [5], [6, 7, 8]])
    }

    // MARK: Back after four dan

    /// 「糸の色は4段ごとに戻ります」: **every thread is home after four dan, and none
    /// before.**
    @Test func everyThreadIsHomeAfterFourDan() throws {
        let dan = try aDan()
        var at = Dictionary(uniqueKeysWithValues: (1...8).map { ($0, $0) })
        for done in 1...4 {
            for thread in 1...8 { at[thread] = dan[try #require(at[thread])] }
            let home = (1...8).filter { at[$0] == $0 }
            #expect(home == (done == 4 ? Array(1...8) : []), "after \(done)")
        }
        #expect(try #require(recipe.worked(on: BraidMethodCatalog.stand8)).derivation.repeatCycleCount == 4)
    }

    // MARK: The numbers

    /// **The app's places are the solved section's thread numbers** (Task 101's
    /// `numbering`): one dan of the hands takes the thread at a place where the next
    /// section has that thread begin. Numbered another way round, the colours of the
    /// solid would not be the stand's.
    @Test func aDanGoesWhereTheNextSectionBegins() throws {
        let section = try SharedMeshes.section(recipe.id)
        // Place in the next section -> the thread of this one that stands there.
        let next = section.threadsOfSectionZero(inSection: 1)
        for (from, to) in try aDan() { #expect(next[to] == from, "place \(from)") }
    }

    // MARK: The preset

    @Test func eightThreadsOfferItBesideTheKongo() throws {
        #expect(BraidPresetCatalog.availablePresets(threadCount: 8).map(\.displayName)
                == ["八つ金剛S", "八つ金剛Z", "八つ金剛返し", "角八つ", "江戸八つ", "八つ瀬", "唐八つ",
                    "変わり唐八つ", "鎖つなぎ", "八つ土筆"])
        #expect(BraidPresetCatalog.kakuYatsu.crossSectionProfile == .square)
        #expect(BraidMethodCatalog.recipe(for: .kakuYatsu8) == recipe)
    }
}
