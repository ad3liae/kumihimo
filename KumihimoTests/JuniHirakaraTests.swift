import Foundation
import Testing
@testable import Kumihimo

/// Task 127: **十二平唐組**, the textbook's p.72–73 — twelve threads, four, two, four and two
/// to a face, four hands a dan, the threads of the first two crossing. Its solved shape and
/// its card are read with the other braids' (`BraidSilkSectionTests`, `BraidSilkMeshTests`);
/// here are its hands, its crossings and its numbers.
@MainActor
struct JuniHirakaraTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.juniHirakara12Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand12 }

    private func working() throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    private func stage() throws -> BraidStepStage {
        try #require(BraidStepStage(recipe: recipe, stand: stand))
    }

    // MARK: The stand

    /// **組みはじめ stands four, two, four and two to a face** (p.72), 1面 at the top, and
    /// the places run clockwise from 1面's left. Seen from above.
    @Test func theThreadsStandFourAndTwoToAFace() throws {
        #expect(BraidMethodCatalog.stand(for: recipe) == stand)
        let homes = try working().homes
        func onFace(at middle: Double) -> [Int] {
            homes.filter { abs(($0.value.turn - middle).remainder(dividingBy: 1)) < 0.125 }
                .sorted {
                    ($0.value.turn - middle).remainder(dividingBy: 1) < ($1.value.turn - middle).remainder(dividingBy: 1)
                }
                .map(\.key)
        }
        #expect(onFace(at: 0) == [1, 2, 3, 4])
        #expect(onFace(at: 0.25) == [5, 6])
        #expect(onFace(at: 0.5) == [7, 8, 9, 10])
        #expect(onFace(at: 0.75) == [11, 12])
    }

    // MARK: The hands

    /// **The four hands take the threads the book's figures circle, and say it in the book's
    /// words**; of the two that cross, the hand that goes first and the one on top.
    @Test func theHandsAreTheBooksFigures() throws {
        let stage = try stage()
        #expect(stage.handCount == 4)
        let hands = (0..<stage.handCount).map { stage.stations(ofHand: $0) }
        #expect(hands.map(\.sentence) == [
            "1面の左から2番目の糸を4面の手前へ、1面の右から2番目の糸を2面の手前へ（右手・左手、左手が上）",
            "3面の右から2番目の糸を2面の奥へ、3面の左から2番目の糸を4面の奥へ（左手・右手、右手が上）",
            "2面の手前から2番目の糸を1面の左端へ、4面の手前から2番目の糸を1面の右端へ（左手・右手）",
            "2面の中央の糸を3面の左端へ、4面の中央の糸を3面の右端へ（左手・右手）",
        ])
        #expect(hands.map(\.carried) == [[2, 3], [8, 9], [11, 6], [12, 5]])
        #expect(hands.allSatisfy { $0.ways.values.allSatisfy { $0 == .across } })
        #expect(stage.labels.map(\.text) == ["1面", "4面", "3面", "2面"])
    }

    /// **The two that cross go one after the other, the one on top last**, each in the time
    /// of a carry: as the second goes, the first lies where it was laid, and is drawn under
    /// it. The other hands carry theirs at once.
    @Test func theThreadsThatCrossGoInTurnTheUpperLast() throws {
        let stage = try stage()
        let normal = BraidStepTiming.normal
        #expect((0..<4).map { stage.stations(ofHand: $0).inTurn } == [[2, 3], [8, 9], [], []])
        let longer = normal.inTurn(2).hand
        #expect(abs(longer - normal.hand - normal.carry) < 1e-9)
        #expect(Array(stage.durations.prefix(4)) == [longer, longer, normal.hand, normal.hand])

        for (step, lower, upper) in [(0, 2, 3), (1, 8, 9)] {
            let stations = stage.stations(ofHand: step)
            func ball(_ thread: Int, at time: Double, reduceMotion: Bool) throws -> CGPoint {
                let frame = stage.picture(atStep: step, time: time, reduceMotion: reduceMotion).frame
                // The upper one is drawn last of all.
                #expect(frame.balls.last?.thread == upper)
                return try #require(frame.balls.first { $0.thread == thread }).point
            }
            for reduceMotion in [false, true] {
                // Half way through the hand's carrying: one has landed, the other not begun.
                let half = normal.lead + normal.carry
                let landed = try #require(stations.afterCarrying[lower]).cartesian
                let waiting = try #require(stations.before[upper]).cartesian
                #expect(try close(ball(lower, at: half, reduceMotion: reduceMotion), landed))
                #expect(try close(ball(upper, at: half, reduceMotion: reduceMotion), waiting))
            }
            // Both under way at no time.
            for tenth in 1..<20 {
                let time = normal.lead + normal.carry * Double(tenth) / 10
                let isMoving = try [lower, upper].map { thread in
                    let point = try ball(thread, at: time, reduceMotion: false)
                    let from = try #require(stations.before[thread]).cartesian
                    let to = try #require(stations.afterCarrying[thread]).cartesian
                    return !close(point, from) && !close(point, to)
                }
                #expect(isMoving == [tenth < 10, tenth > 10], "\(tenth)")
            }
        }
    }

    /// **The upper thread's arrow breaks the lower's where they meet**, as the book draws it:
    /// the left hand's in 【1】, the right hand's in 【2】. The two arrows do meet; those of 【3】
    /// and 【4】 do not, and none is broken.
    @Test func theUpperThreadsArrowIsOver() throws {
        let stage = try stage()
        let hands = (0..<4).map { stage.stations(ofHand: $0) }
        #expect(hands.map { $0.arrows.map(\.isOver) } == [[false, true], [false, true], [false, false], [false, false]])
        let carries = try #require(recipe.standHands).hands
        #expect(carries.map(\.crosses) == [true, true, false, false])
        #expect(carries.prefix(2).map { $0.carries.last?.hand } == [.left, .right])

        func meet(_ arrows: [BraidStepFrame.Arrow]) -> Bool {
            let ends = arrows.map { arrow in
                [arrow.from, arrow.to].map { BraidStepFrame.Polar(turn: $0, radius: 1).cartesian }
            }
            func side(_ a: CGPoint, _ b: CGPoint, _ p: CGPoint) -> Bool {
                (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x) > 0
            }
            let (one, other) = (ends[0], ends[1])
            return side(one[0], one[1], other[0]) != side(one[0], one[1], other[1])
                && side(other[0], other[1], one[0]) != side(other[0], other[1], one[1])
        }
        #expect(hands.map { meet($0.arrows) } == [true, true, false, false])
    }

    /// **No other braid's hands cross**, but 平唐組's (Task 135, `HirakaraTests`): their arrows and
    /// their times are as they were.
    @Test(arguments: BraidMethodCatalog.recipes.filter { !["juni-hirakara-12", "hirakara-16"].contains($0.id) })
    func noOtherBraidsHandsCross(recipe: BraidRecipe) throws {
        let stand = try #require(BraidMethodCatalog.stand(for: recipe))
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        for hand in 0..<stage.handCount {
            let stations = stage.stations(ofHand: hand)
            #expect(stations.inTurn.isEmpty && stations.arrows.allSatisfy { !$0.isOver })
        }
    }

    /// **In the table the lower thread of a crossing comes first**, each an instant of its own.
    @Test func theLowerThreadIsSetDownFirstInTheTable() {
        let moves = recipe.notation.braidingMoves
        let place = recipe.notation.standPositionByRestingNotch
        #expect(moves.map { place[$0.from] } == [2, 3, 8, 9, 11, 6, 12, 5])
        #expect(recipe.notation.stepReading == .oneThreadAnInstant)
        #expect(recipe.notation.repositioningMoves.count == 12)
    }

    // MARK: The numbers

    /// **Every thread is home after six dan, and its colours after three** (「糸の色は3段ごとに
    /// 戻ります」), by the book's hands and by the table alike; and a dan takes the thread at a
    /// place where the next solved section has it begin — the app's places are the section's
    /// numbers.
    @Test func theThreadsAreHomeAfterSixDanAndTheColoursAfterThree() throws {
        let round = try working().round
        #expect(round.count == 1)
        let dan = try #require(round.first).ends
        #expect(dan == [1: 2, 2: 6, 3: 11, 4: 3, 5: 7, 6: 4, 7: 8, 8: 12, 9: 5, 10: 9, 11: 1, 12: 10])
        let colours = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID) })
        var at = Dictionary(uniqueKeysWithValues: (1...12).map { ($0, $0) })
        for done in 1...6 {
            for thread in 1...12 { at[thread] = dan[try #require(at[thread])] }
            #expect((1...12).allSatisfy { at[$0] == $0 } == (done == 6), "after \(done)")
            let asAtFirst = try (1...12).allSatisfy { colours[try #require(at[$0])] == colours[$0] }
            #expect(asAtFirst == (done % 3 == 0), "after \(done)")
        }
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.repeatCycleCount == 6)

        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 6 && section.turn == 0)
        let next = section.threadsOfSectionZero(inSection: 1)
        for (from, to) in dan { #expect(next[to] == from, "place \(from)") }
    }

    /// **「配色は、ひもの表側と裏側で反転する」** (p.73): the threads go round in two loops of six,
    /// and the solid's two broad faces show the one loop down the middle and the other at the
    /// edges, each the other way about — the book's 「縁取り模様」.
    @Test func theTwoFacesShowTheTwoLoopsTheOtherWayAbout() throws {
        let section = try SharedMeshes.section(recipe.id)
        let loop: Set<Int> = [1, 2, 6, 4, 3, 11]
        let dan = try #require(try working().round.first).ends
        #expect(Set(loop.compactMap { dan[$0] }) == loop)
        #expect(section.turn == 0)

        /// The first loop's share of what is seen from the direction `front`, down the middle
        /// of the width and at its two edges: in each small patch the thread nearest the eye.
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
                return Double(seen.filter(loop.contains).count) / Double(max(seen.count, 1))
            }
            return (share(of: [4, 5]), share(of: [0, 9]))
        }
        let front = section.front ?? section.outline.narrowestAngle
        let one = shares(front: front), other = shares(front: front + .pi)
        #expect(one.middle > 0.6 && one.edges < 0.4, "\(one)")
        #expect(other.middle < 0.4 && other.edges > 0.6, "\(other)")
    }

    // MARK: The colours and the preset

    /// **The starting figure's three** (p.72): 3面's two ends teal and the two between them
    /// violet, the rest yellow.
    @Test func itsColouringIsTheStartingFigures() {
        let byPosition = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID.rawValue) })
        let yellow = "amerry-f-503", teal = "amerry-f-528", violet = "amerry-f-511"
        #expect((1...12).map { byPosition[$0] }
                == Array(repeating: yellow, count: 6) + [teal, violet, violet, teal, yellow, yellow])
    }

    @Test func itIsTheSecondOfTwelveThreads() {
        #expect(BraidPresetCatalog.availablePresets(threadCount: 12).map(\.displayName).dropFirst().first == "十二平唐")
        #expect(BraidMethodCatalog.recipe(for: .juniHirakara12) == recipe)
        #expect(BraidPresetCatalog.juniHirakara.prototypeNotice
                == "手順は『かわいい組ひもの教科書』p.72–73から。"
                + "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。")
    }

    private func close(_ one: CGPoint, _ other: CGPoint) -> Bool {
        hypot(one.x - other.x, one.y - other.y) < 1e-6
    }
}
