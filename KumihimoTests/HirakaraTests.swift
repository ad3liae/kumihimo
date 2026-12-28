import Foundation
import Testing
@testable import Kumihimo

/// Task 135: **平唐組**, the recipe book's p.67 — sixteen threads, four to a face, four hands a dan,
/// the threads of the first two crossing as 十二平唐組's do. Its solved shape and its card are read
/// with the other braids' (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are its hands, its
/// crossings and its numbers.
@MainActor
struct HirakaraTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.hirakara16Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand16 }

    private func working() throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    private func stage() throws -> BraidStepStage {
        try #require(BraidStepStage(recipe: recipe, stand: stand))
    }

    // MARK: The stand

    /// **「糸の配色と配置」 stands four to a face**, on 十六丸源氏組's stand: 1面 at the top, the places
    /// clockwise. Seen from above.
    @Test func theThreadsStandFourToAFace() throws {
        #expect(BraidMethodCatalog.stand(for: recipe) == stand)
        let homes = try working().homes
        #expect(homes == (try #require(BraidBookWorking(recipe: BraidMethodCatalog.maruGenji16Recipe, stand: stand))).homes)
        func onFace(at middle: Double) -> [Int] {
            homes.filter { abs(($0.value.turn - middle).remainder(dividingBy: 1)) < 0.125 }
                .sorted {
                    ($0.value.turn - middle).remainder(dividingBy: 1) < ($1.value.turn - middle).remainder(dividingBy: 1)
                }
                .map(\.key)
        }
        #expect([0, 0.25, 0.5, 0.75].map(onFace) == [[15, 16, 1, 2], [3, 4, 5, 6], [7, 8, 9, 10], [11, 12, 13, 14]])
    }

    // MARK: The hands

    /// **The four hands take the threads the book's figures do**; of the two that cross, the hand
    /// that goes first and the one on top — 「左手の糸が上になる」 in 【1】, 「右手の糸が上になる」 in 【2】.
    /// Its 【5】, 「組みやすい位置に置き直す」, is the setting after the dan.
    @Test func theHandsAreTheBooksFigures() throws {
        let stage = try stage()
        #expect(stage.handCount == 4)
        let hands = (0..<stage.handCount).map { stage.stations(ofHand: $0) }
        #expect(hands.map(\.sentence) == [
            "1面の左から2番目の糸を4面の手前へ、1面の右から2番目の糸を2面の手前へ（右手・左手、左手が上）",
            "3面の右から2番目の糸を2面の奥へ、3面の左から2番目の糸を4面の奥へ（左手・右手、右手が上）",
            "2面の手前から3番目の糸を1面の左端へ、4面の手前から3番目の糸を1面の右端へ（左手・右手）",
            "2面の中央の糸を3面の左端へ、4面の中央の糸を3面の右端へ（左手・右手）",
        ])
        #expect(hands.map(\.carried) == [[16, 1], [8, 9], [12, 5], [13, 4]])
        #expect(hands.allSatisfy { $0.ways.values.allSatisfy { $0 == .across } })
        #expect(stage.labels.map(\.text) == ["1面", "4面", "3面", "2面"])
        #expect(stage.stepCount == 5)
        #expect(stage.setting(afterHand: 3)?.sentence == "位置をそろえる")
        #expect(try working().hands.map { $0.islands.map(\.count) } == [[2, 5, 4, 5], [2, 6, 2, 6], [4, 5, 2, 5], [4, 4, 4, 4]])
    }

    /// **The last two hands lay a thread at a face's end next to one the second hand or the first
    /// laid at the next face's end**: the book's 【4】 and 【5】 draw it on its own face's side, between
    /// that one and its face's own end thread, not in front of either. No other braid does this.
    @Test func aThreadLaidBesideTheNextFacesStandsOnItsOwnSide() throws {
        let hands = try working().hands
        // The thread laid, its face's own end thread, and the one the next face was given before.
        for (hand, laid, own, next) in [(2, 5, 2, 9), (2, 12, 15, 8), (3, 4, 7, 16), (3, 13, 10, 1)] {
            let after = hands[hand].after
            let at = try #require(after[laid]), end = try #require(after[own]), other = try #require(after[next])
            let toEnd = BraidBookWorking.between(at.turn, end.turn), toOther = BraidBookWorking.between(at.turn, other.turn)
            #expect(toEnd * toOther < 0, "thread \(laid) stands between")
            #expect(abs(abs(toEnd) - 0.025) < 1e-9 && abs(abs(toOther) - 0.025) < 1e-9, "thread \(laid), halfway")
            #expect(end.radius == 1 && other.radius == 1 && at.radius < 1 && at.radius >= 0.9, "thread \(laid)")
        }
    }

    /// **The two that cross go one after the other, the one on top last**, and its arrow breaks the
    /// lower's; the other hands carry theirs at once.
    @Test func theThreadsThatCrossGoInTurnTheUpperLast() throws {
        let stage = try stage()
        let hands = (0..<4).map { stage.stations(ofHand: $0) }
        #expect(hands.map(\.inTurn) == [[16, 1], [8, 9], [], []])
        #expect(hands.map { $0.arrows.map(\.isOver) } == [[false, true], [false, true], [false, false], [false, false]])
        let carries = try #require(recipe.standHands).hands
        #expect(carries.map(\.crosses) == [true, true, false, false])
        #expect(carries.prefix(2).map { $0.carries.last?.hand } == [.left, .right])
    }

    /// **In the table the lower thread of a crossing comes first**, each an instant of its own, and
    /// 【3】 comes before 【4】.
    @Test func theLowerThreadIsSetDownFirstInTheTable() {
        let place = recipe.notation.standPositionByRestingNotch
        #expect(recipe.notation.braidingMoves.map { place[$0.from] } == [16, 1, 8, 9, 12, 5, 13, 4])
        #expect(recipe.notation.stepReading == .oneThreadAnInstant)
        #expect(recipe.notation.repositioningMoves.count == 16)
    }

    // MARK: The numbers

    /// **Every thread is home after eight dan, and the colours of the sample are the same after
    /// every one**; and a dan takes the thread at a place where the next solved section has it begin
    /// — the app's places are the section's numbers.
    @Test func theThreadsAreHomeAfterEightDanAndTheColoursAfterEach() throws {
        let round = try working().round
        #expect(round.count == 1)
        let dan = try #require(round.first).ends
        #expect(dan == [
            1: 11, 2: 1, 3: 4, 4: 7, 5: 2, 6: 5, 7: 8, 8: 14, 9: 3, 10: 9, 11: 12, 12: 15, 13: 10, 14: 13, 15: 16, 16: 6,
        ])
        let colours = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID) })
        #expect(dan.allSatisfy { colours[$0.key] == colours[$0.value] })
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.repeatCycleCount == 8)

        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 8 && section.turn == 0)
        let next = section.threadsOfSectionZero(inSection: 1)
        for (from, to) in dan { #expect(next[to] == from, "place \(from)") }
    }

    /// **The face to the camera is the one the book photographs** (p.21): down its middle runs the
    /// loop of 3面, light blue in the sample, and the loop of 1面, yellow, at its two edges; the other
    /// broad face has them the other way about.
    @Test func theCardsFaceHasTheBlueDownTheMiddle() throws {
        let section = try SharedMeshes.section(recipe.id)
        let blue = Set(recipe.colouring.filter { $0.colorID.rawValue == "amerry-f-512" }.map(\.position))
        #expect(blue == [3, 4, 7, 8, 9, 10, 13, 14])

        /// The blue's share of what is seen from the direction `front`, down the middle of the width
        /// and at its two edges: in each small patch the thread nearest the eye.
        func shares(front: Double) -> (middle: Double, edges: Double) {
            struct Patch: Hashable { let along: Int, across: Int }
            var nearest = [Patch: (height: Double, thread: Int)]()
            let points = section.silks.flatMap { silk in
                silk.points.map { point in
                    let (y, z) = (Double(point.y), Double(point.z))
                    return (x: Double(point.x), across: y * sin(front) - z * cos(front),
                            height: y * cos(front) + z * sin(front), thread: silk.thread)
                }
            }
            let left = points.map(\.across).min() ?? 0, right = points.map(\.across).max() ?? 0
            for point in points {
                let along = point.x / section.length
                let patch = Patch(along: Int((along - along.rounded(.down)) * 8),
                                  across: Int((point.across - left) / (right - left) * 9.999))
                if point.height > nearest[patch]?.height ?? -.infinity {
                    nearest[patch] = (point.height, point.thread)
                }
            }
            func share(of columns: Set<Int>) -> Double {
                let seen = nearest.filter { columns.contains($0.key.across) }.map(\.value.thread)
                return Double(seen.filter(blue.contains).count) / Double(max(seen.count, 1))
            }
            return (share(of: [4, 5]), share(of: [1, 8]))
        }
        let front = try #require(section.front)
        let one = shares(front: front), other = shares(front: front + .pi)
        #expect(one.middle > 0.6 && one.edges < 0.4, "\(one)")
        #expect(other.middle < 0.4 && other.edges > 0.6, "\(other)")
    }

    // MARK: The preset

    /// **It says whose hands they are and no more**: other books name a cord of the 角台 so, and
    /// nothing here says this is that cord.
    @Test func itsNoticeNamesTheRecipeBookOnly() throws {
        #expect(BraidPresetCatalog.hirakara.displayName == "平唐" && recipe.name == "平唐組")
        #expect(BraidMethodCatalog.recipe(for: .hirakara16) == recipe)
        #expect(BraidPresetCatalog.hirakara.prototypeNotice
                == "手順は『うつくしい組ひもと小物のレシピ』p.67から。"
                + "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。")
    }

    /// **The kind of cut is as wide as the solved outline is.**
    @Test func theCutIsAsFlatAsTheSolvedOne() throws {
        guard case .flat(let ratio) = BraidPresetCatalog.hirakara.crossSectionProfile else {
            Issue.record("not flat")
            return
        }
        let outline = try SharedMeshes.section(recipe.id).outline
        #expect(abs(Double(ratio) - outline.widest / outline.narrowest) < 0.01)
    }
}
