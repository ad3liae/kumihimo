import Foundation
import Testing
@testable import Kumihimo

/// Task 128: **綾杉組**, the textbook's p.76–77 — twelve threads, six to 1面 and six to 3面 with
/// the middle of each kept open, six hands a dan, clockwise and anticlockwise by turns. Its
/// solved shape and its card are read with the other braids' (`BraidSilkSectionTests`,
/// `BraidSilkMeshTests`); here are its stand, its hands and its numbers.
@MainActor
struct AyasugiTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.ayasugi12Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand12 }
    /// 「左斜め」: 1面's left three and 3面's right three, which go clockwise.
    private static let clockwiseGroup: Set<Int> = [1, 2, 3, 7, 8, 9]

    private func working() throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    private func stage() throws -> BraidStepStage {
        try #require(BraidStepStage(recipe: recipe, stand: stand))
    }

    // MARK: The stand

    /// **組みはじめ stands three and three on 1面 and on 3面** (p.76), a thread's room left open
    /// between the threes, and none on 2面 or 4面; the places run clockwise from 1面's left.
    /// Seen from above.
    @Test func theThreadsStandInThreesOnTwoFaces() throws {
        #expect(BraidMethodCatalog.stand(for: recipe) == stand)
        let working = try working()
        let step = working.geometry.faceTurn
        for (face, places) in [(0.0, Array(1...6)), (0.5, Array(7...12))] {
            for (place, along) in zip(places, [-3.0, -2, -1, 1, 2, 3]) {
                let turn = try #require(working.homes[place]).turn
                #expect(abs(BraidBookWorking.between(face + along * step, turn)) < 1e-9, "place \(place)")
            }
        }
        #expect(working.islandsAtStart == [Array(1...6), Array(7...12)])
    }

    /// **A face with no thread is still named on the stand**, where the book has it.
    @Test func theEmptyFacesAreNamedToo() throws {
        let labels = try stage().labels
        #expect(labels.map(\.text) == ["1面", "4面", "3面", "2面"])
        #expect(labels.map(\.turn) == [0, 0.25, 0.5, 0.75])
        let balls = BraidStepFrame.at(0, of: try stage().stations(ofStep: 0), carried: [], reduceMotion: false).balls
        #expect(balls.count == 12)
        #expect(balls.allSatisfy { abs($0.point.y) > abs($0.point.x) * 0.7 }, "none at the sides")
    }

    // MARK: The hands

    /// **The six hands take the threads the book's figures circle, the way its words say**, 丸四つ組's
    /// words for a hand carried round: 【3】 and 【5】 as 【1】, 【4】 and 【6】 as 【2】.
    @Test func theHandsAreTheBooksFigures() throws {
        let stage = try stage()
        #expect(stage.handCount == 6 && stage.stepCount == 6)
        let hands = (0..<stage.handCount).map { stage.stations(ofHand: $0) }
        let clockwise = "1面の左端の糸を3面の中央へ、3面の右端の糸を1面の中央へ（時計回り、同時に）"
        let anticlockwise = "1面の右端の糸を3面の中央へ、3面の左端の糸を1面の中央へ（反時計回り、同時に）"
        #expect(hands.map(\.sentence) == [clockwise, anticlockwise, clockwise, anticlockwise, clockwise, anticlockwise])
        #expect(hands.map(\.carried) == [[1, 7], [6, 12], [2, 8], [5, 11], [3, 9], [4, 10]])
        for (index, hand) in hands.enumerated() {
            let way: BraidStepWay = index % 2 == 0 ? .clockwise : .anticlockwise
            #expect(hand.carried.allSatisfy { hand.ways[$0] == way } && hand.arrows.allSatisfy { $0.way == way })
        }
        // The hands the book gives them: 【1】 the right to 3面 and the left to 1面, 【2】 the other way.
        let book = try #require(recipe.standHands).hands
        #expect(book.map { $0.carries.map(\.hand) } == (0..<3).flatMap { _ in [[.right, .left], [.left, .right]] })
    }

    /// **The two threads of a hand go at the same time and never touch**: half a turn apart all
    /// the way, nearly two thirds of the way round each. Neither passes the other.
    @Test func theTwoOfAHandGoTogetherAndNeverTouch() throws {
        let stage = try stage()
        for step in 0..<stage.stepCount {
            let stations = stage.stations(ofStep: step)
            #expect(stations.inTurn.isEmpty && stage.durations[step] == BraidStepTiming.normal.hand)
            #expect(stations.arrows.allSatisfy { abs($0.turnsRound - 0.65) < 1e-9 })
            for time in stride(from: 0.0, through: BraidStepTiming.normal.hand, by: 0.02) {
                let frame = stage.picture(atStep: step, time: time, reduceMotion: false).frame
                let two = frame.balls.filter { stations.carried.contains($0.thread) }.map(\.point)
                #expect(two.count == 2)
                let apart = hypot(two[0].x - two[1].x, two[0].y - two[1].y)
                #expect(apart > 2 * stage.geometry.ballRadius + 1, "step \(step + 1) at \(time): \(apart)")
            }
        }
    }

    /// **The middle is open again after every hand** (the book draws each figure so, and lifts
    /// the six threads of the group to let them go together): the group's other four move on a
    /// thread's room as the hand settles, the other group stands still, and only the two carried
    /// are lit. So a dan ends in the starting form, with nothing to line up.
    @Test func theMiddleIsOpenAgainAfterEveryHand() throws {
        let working = try working()
        let homes = Set(working.homes.values.map { [$0.turn, $0.radius] })
        for (index, hand) in working.hands.enumerated() {
            #expect(Set(hand.after.values.map { [$0.turn, $0.radius] }) == homes, "hand \(index + 1)")
            let carried = Set(hand.carries.map(\.thread)), moved = Set(hand.adjustments.map(\.thread))
            #expect(carried.count == 2 && moved.count == 4)
            let group = index % 2 == 0 ? Self.clockwiseGroup : Set(1...12).subtracting(Self.clockwiseGroup)
            #expect(carried.union(moved) == group, "hand \(index + 1)")
            for move in hand.adjustments {
                let from = try #require(hand.before[move.thread]), to = try #require(hand.after[move.thread])
                #expect(abs(abs(BraidBookWorking.between(from.turn, to.turn)) - working.geometry.faceTurn) < 1e-9)
            }
            #expect(hand.setting == nil)
        }
        let stage = try stage()
        for step in 0..<stage.stepCount {
            let stations = stage.stations(ofStep: step)
            let settling = BraidStepTiming.normal.lead + BraidStepTiming.normal.carry + BraidStepTiming.normal.settle / 2
            for time in [0, 0.7, settling] {
                let lit = stage.picture(atStep: step, time: time, reduceMotion: false).frame.balls.filter(\.isCarried)
                #expect(Set(lit.map(\.thread)) == stations.carried, "step \(step + 1) at \(time)")
            }
        }
    }

    /// **Each of its arrows goes all but straight to the ring in the open middle of the face
    /// opposite** (Task 143 追補1, the author: crossing as the book's do, they looked like a loop or
    /// a knot). They do not change places, so the rings stand; each passes the middle on its own
    /// side, bowed a little away from it, and points at its ring.
    @Test func itsArrowsGoStraightToTheOpenMiddles() throws {
        let stage = try stage()
        for step in 0..<stage.stepCount {
            let stations = stage.stations(ofStep: step)
            #expect(stations.arrows.count == 2)
            #expect(stations.arrows.allSatisfy { $0.isInsideTheBalls && !$0.changesPlaces })
            for arrow in stations.arrows {
                let landing = try #require(arrow.landing)
                let line = arrow.line(placeCount: stage.geometry.placeCount)
                let root = try #require(line.first), tip = try #require(line.last)
                let length = zip(line, line.dropFirst()).reduce(0) { $0 + hypot($1.1.x - $1.0.x, $1.1.y - $1.0.y) }
                let straight = hypot(tip.x - root.x, tip.y - root.y)
                #expect(length > straight && length < 1.02 * straight, "step \(step + 1)")
                // Bowed away from the middle: half way along, further out than the straight line.
                let half = line[line.count / 2]
                #expect(hypot(half.x, half.y) > hypot((root.x + tip.x) / 2, (root.y + tip.y) / 2) + 0.03)
                // Gone on with as its head points, it meets the ring near its own middle.
                let back = line[line.count - 2], last = hypot(tip.x - back.x, tip.y - back.y)
                let aside = ((landing.x - tip.x) * (tip.y - back.y) - (landing.y - tip.y) * (tip.x - back.x)) / last
                #expect(abs(aside) < stage.geometry.ballRadius / 4, "step \(step + 1): \(aside)")
                #expect(hypot(landing.x - tip.x, landing.y - tip.y) > stage.geometry.ballRadius + 0.1)
                #expect(stations.before.values.allSatisfy {
                    hypot($0.cartesian.x - landing.x, $0.cartesian.y - landing.y) > 2 * stage.geometry.ballRadius
                }, "step \(step + 1)")
            }
        }
    }

    @Test(arguments: BraidMethodCatalog.recipes.filter { $0.id != "ayasugi-12" })
    func noOtherBraidKeepsAMiddleOpen(recipe: BraidRecipe) {
        #expect(recipe.standHands?.faces.allSatisfy { $0.openInTheMiddle == 0 && !$0.places.isEmpty } ?? true)
    }

    // MARK: The numbers

    /// **Every thread is home after two dan** — a dan changes the three of 1面 with the three of
    /// 3面 in each group, so the colours of the starting figure are back after one, as the book's
    /// 「1段目終了」 shows — by the book's hands and by the table alike. **The solved section is two
    /// hands, a third of a dan**: three of them take each thread where a dan does.
    @Test func theThreadsAreHomeAfterTwoDanAndASectionIsAThirdOfOne() throws {
        let round = try working().round
        #expect(round.count == 1)
        let dan = try #require(round.first).ends
        #expect(dan == Dictionary(uniqueKeysWithValues: (1...12).map { ($0, ($0 + 5) % 12 + 1) }))
        let colours = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID) })
        #expect((1...12).allSatisfy { place in dan[place].map { colours[$0] == colours[place] } ?? false })
        #expect(try #require(recipe.worked(on: stand)).derivation.repeatCycleCount == 2)

        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 6 && section.turn == 0)
        let next = section.threadsOfSectionZero(inSection: 1)
        for (place, thread) in [1: 2, 2: 3, 3: 7, 4: 12, 5: 4, 6: 5, 7: 8, 8: 9, 9: 1, 10: 6, 11: 10, 12: 11] {
            #expect(next[place] == thread, "place \(place)")
        }
        let afterADan = section.threadsOfSectionZero(inSection: 3)
        for (from, to) in dan { #expect(afterADan[to] == from, "place \(from)") }
    }

    /// **「左斜め方向のグループと右斜め方向のグループが、側面と正面に線となって並びます」** (p.77): the
    /// solid shows the two groups in columns that never mix — one each side from 1面, and from
    /// its right corner the one down the middle with the other at both edges, as the photograph
    /// above the book's figures has the pink between the black.
    @Test func theTwoGroupsStandInColumns() throws {
        let section = try SharedMeshes.section(recipe.id)

        /// The clockwise group's share of what is seen from the direction `front`, in each tenth
        /// of the width: in each small patch the thread nearest the eye.
        func shares(front: Double) -> [Double] {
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
            return (0..<10).map { column in
                let seen = nearest.filter { $0.key.across == column }.map(\.value.thread)
                return Double(seen.filter(Self.clockwiseGroup.contains).count) / Double(max(seen.count, 1))
            }
        }
        // 1面 is north, a quarter turn on from the angles' y, and 4面, its right, east.
        let north = Double.pi / 2
        let face = shares(front: north)
        #expect(face[1...3].allSatisfy { $0 > 0.8 } && face[6...8].allSatisfy { $0 < 0.2 }, "\(face)")
        // The corner the card and the solid show first (追補1).
        #expect(section.front == 0.7854)
        let corner = shares(front: north - .pi / 4)
        #expect(corner[4...5].allSatisfy { $0 < 0.2 }, "\(corner)")
        #expect((corner[0...1] + corner[8...9]).allSatisfy { $0 > 0.8 }, "\(corner)")
        let otherCorner = shares(front: north + .pi / 4)
        #expect(otherCorner[4...5].allSatisfy { $0 > 0.8 }, "\(otherCorner)")
        #expect((otherCorner[0...1] + otherCorner[8...9]).allSatisfy { $0 < 0.2 }, "\(otherCorner)")
    }

    // MARK: The colours and the preset

    /// **The starting figure's two** (p.76): the clockwise group black, the other pink.
    @Test func itsColouringIsTheStartingFigures() {
        let byPosition = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID.rawValue) })
        #expect((1...12).allSatisfy {
            byPosition[$0] == (Self.clockwiseGroup.contains($0) ? "amerry-f-526" : "amerry-f-505")
        })
    }

    @Test func itIsTheThirdOfTwelveThreads() {
        #expect(BraidPresetCatalog.availablePresets(threadCount: 12).map(\.displayName) == ["江戸源氏", "十二平唐", "綾杉", "十二金剛S", "十二金剛Z", "十二金剛返し"])
        #expect(BraidMethodCatalog.recipe(for: .ayasugi12) == recipe)
        #expect(BraidPresetCatalog.ayasugi.prototypeNotice
                == "手順は『かわいい組ひもの教科書』p.76–77から。"
                + "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。")
    }
}
