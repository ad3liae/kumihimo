import CoreGraphics
import Foundation
import Testing
@testable import Kumihimo

/// Task 066, Task 067, Task 068: **the step animation as drawn** — every
/// thread at the angle the working puts it, the hands in words as the picture
/// shows them, the threads set back once a dan is done, no two bobbins on top
/// of each other.
@MainActor
struct BraidStepStageTests {
    private func stage(_ recipe: BraidRecipe) throws -> BraidStepStage {
        let stand = try #require(BraidMethodCatalog.stand(for: recipe))
        return try #require(BraidStepStage(recipe: recipe, stand: stand))
    }

    private func recipe(_ id: String) throws -> BraidRecipe {
        try #require(BraidMethodCatalog.recipes.first { $0.id == id })
    }

    private func sentences(_ stage: BraidStepStage) -> [String] {
        (0..<stage.handCount).map { stage.stations(ofHand: $0).sentence }
    }

    private func between(_ from: Double, _ to: Double) -> Double { BraidBookWorking.between(from, to) }

    private func homeTurn(_ stage: BraidStepStage, _ place: Int) -> Double {
        stage.labels.first { $0.text == "\(place)" }?.turn ?? -1
    }

    // MARK: 1. 八つ金剛 on the book's disk

    /// **八つ金剛 S's hand 1 takes the south pair's right-hand thread round
    /// outside the east pair to beside the north pair's right-hand one** (p.37
    /// figure 1, slit 20 to slit 6), and every dan is the printed one.
    @Test func kongoSIsTheBooksDisk() throws {
        let stage = try stage(try recipe("yatsu-kongo-s-8"))
        let first = stage.stations(ofHand: 0)
        #expect(first.carried == [5])
        #expect(first.sentence == "場所5の糸を、左回りに場所2の隣へ")
        let before = try #require(first.before[5]), landing = try #require(first.afterCarrying[5])
        #expect(abs(between(homeTurn(stage, 5), before.turn)) < 1e-9)
        #expect(between(homeTurn(stage, 2), landing.turn) > 0)
        let middle = BraidStepFrame.slide(from: before, to: landing, way: .anticlockwise, share: 0.5, lift: 0)
        #expect(abs(between(0.25, middle.turn)) < 0.06)
        // The round is the one dan (Task 068 追補1): the book's 「【1】〜【4】をくり返す」.
        #expect(sentences(stage) == [
            "場所5の糸を、左回りに場所2の隣へ", "場所1の糸を、左回りに場所6の隣へ",
            "場所3の糸を、左回りに場所8の隣へ", "場所7の糸を、左回りに場所4の隣へ",
        ])
    }

    /// 8Z's hand 1 is S's mirror, and its round is one dan too.
    @Test func kongoZIsSsMirror() throws {
        let said = sentences(try stage(try recipe("yatsu-kongo-z-8")))
        #expect(said.first == "場所2の糸を、右回りに場所5の隣へ")
        #expect(said.count == 4)
    }

    // MARK: 2. Setting back once a dan is done

    /// **八つ金剛 S sets its threads back after hand 4, and only then** (Task
    /// 068): one step more, 「位置をそろえる」, not a hand — the count stays at 4
    /// —, nothing lit and no arrow, every thread slid the short way to the
    /// starting form.
    @Test func kongoSSetsItsThreadsBackAfterADan() throws {
        let stage = try stage(try recipe("yatsu-kongo-s-8"))
        #expect(stage.stepCount == stage.handCount + stage.handCount / 4)
        let steps = (0..<stage.stepCount).map { stage.stations(ofStep: $0) }
        #expect(steps.map(\.isSetting) == (0..<stage.stepCount).map { $0 % 5 == 4 })
        let setting = steps[4]
        #expect(setting.hand == 3 && setting.handsInDan == 4 && setting.sentence == "位置をそろえる")
        #expect(setting.count == nil && steps[3].count == "4 / 4 手目")
        #expect(setting.arrows.isEmpty)
        #expect(setting.before == steps[3].after)
        #expect(setting.carried == Set(1...8))
        #expect(stage.setting(afterHand: 3) == setting && stage.setting(afterHand: 0) == nil)
        for time in stride(from: 0.0, through: BraidStepTiming.normal.hand, by: 0.05) {
            let frame = BraidStepFrame.at(time, of: setting, carried: setting.carried, reduceMotion: false)
            #expect(frame.balls.allSatisfy { !$0.isCarried } && frame.arrows.isEmpty)
            #expect(frame.balls.allSatisfy { abs(hypot($0.point.x, $0.point.y) - 1) < 1e-9 })
        }
    }

    /// **The disk's hands that go over no thread line up, wherever in the dan they are, and
    /// no other braid has one** (Task 142): nothing lit, no arrow, none ridden over, each the
    /// short way it went as a hand, and not counted — the hand before it is, or the first where
    /// the dan begins with one. A round stand's hands stay hands, 角八つ組's round a corner with no
    /// thread between too.
    @Test func theHandsThatGoOverNoneLineUp() throws {
        var linesUp = [String: [Int]]()
        for recipe in BraidMethodCatalog.recipes {
            let stage = try stage(recipe)
            let round = (0..<stage.stepCount).map { stage.stations(ofStep: $0) }
            for (step, stations) in round.enumerated() {
                let said = "\(recipe.id) step \(step + 1)"
                #expect(stations.isSetting == (stations.sentence == "位置をそろえる"), "\(said)")
                #expect((stations.isSetting || stations.isFastForward) == stations.arrows.isEmpty, "\(said)")
                #expect((0..<stations.handsInDan).contains(stations.hand), "\(said)")
                // No number for what is no hand (追補1), on the screen or read out.
                #expect(stations.isSetting == (stations.count == nil), "\(said)")
                // Never said twice running, the round after's first step too.
                #expect(!stations.isSetting || !stage.stations(ofStep: step + 1).isSetting, "\(said)")
                guard stations.isSetting else { continue }
                for time in stride(from: 0.0, through: BraidStepTiming.normal.hand, by: 0.05) {
                    let frame = BraidStepFrame.at(time, of: stations, carried: stations.carried, reduceMotion: false)
                    #expect(frame.balls.allSatisfy { !$0.isCarried && hypot($0.point.x, $0.point.y) < 1 + 1e-9 })
                    #expect(frame.arrows.isEmpty, "\(said)")
                }
            }
            // The working's own hands, one step each: which of them are settings.
            let hands = stage.working.round.flatMap(\.hands)
            guard hands.count == stage.stepCount else { continue }
            let these = hands.indices.filter { round[$0].isSetting }
            #expect(these == hands.indices.filter { index in
                hands[index].standHand == nil && hands[index].carries.allSatisfy(\.over.isEmpty)
            })
            if !these.isEmpty { linesUp[recipe.id] = these.map { $0 + 1 } }
            #expect(these.allSatisfy { round[$0].carried == Set(hands[$0].carries.map(\.thread)) })
        }
        #expect(linesUp == ["edo-yatsu-8": [5, 10], "yatsuse-8": [1, 6], "kara-yatsu-8": [7], "kawari-kara-yatsu-8": [7]])

        func counts(_ id: String) throws -> [String?] {
            let stage = try stage(try recipe(id))
            return (0..<stage.stepCount).map { stage.stations(ofStep: $0).count }
        }
        func hands(_ range: ClosedRange<Int>, of total: Int) -> [String?] { range.map { "\($0) / \(total) 手目" } }
        #expect(try counts("edo-yatsu-8") == hands(1...4, of: 8) + [nil] + hands(5...8, of: 8) + [nil])
        #expect(try counts("yatsuse-8") == [nil] + hands(1...4, of: 8) + [nil] + hands(5...8, of: 8))
        #expect(try counts("kara-yatsu-8") == hands(1...6, of: 6) + [nil])
    }

    /// **A setting straight after another is one with it** (Task 142): no braid's dan has the
    /// two, so the two are put together here from 唐八つ組's last step.
    @Test func aSettingGoesOnIntoTheOneAfterIt() throws {
        let stage = try stage(try recipe("kara-yatsu-8"))
        let first = stage.stations(ofStep: 6)
        // The one after sets thread 3 on, and leaves the others where the first put them.
        var after = first.after
        after[3] = BraidStepFrame.Polar(turn: 0.5, radius: 1)
        let second = BraidStepStage.Stations(
            hand: first.hand, handsInDan: first.handsInDan, isSetting: true, endsInTheStartingForm: true,
            isFastForward: false, handOver: nil, carried: [3], inTurn: [], before: first.after,
            afterCarrying: after, after: after, ways: [:], arrows: [], sentence: first.sentence
        )
        let one = first.goingOn(to: second)
        #expect(one.isSetting && one.endsInTheStartingForm && one.sentence == "位置をそろえる")
        #expect(one.hand == first.hand && one.handsInDan == first.handsInDan)
        #expect(one.before == first.before && one.after == after && one.afterCarrying == after)
        #expect(one.carried == first.carried.union([3]) && one.arrows.isEmpty)
    }

    // MARK: 3. 丸四つ組 as the textbook works it (p.52)

    /// **丸四つ組 in the textbook's words** (p.52), and nothing to set back.
    @Test func maruYotsuSaysTheTextbooksWords() throws {
        let stage = try stage(try recipe("maru-yotsu-4"))
        #expect(sentences(stage) == [
            "1面の糸を3面へ、3面の糸を1面へ（時計回り、同時に）",
            "2面の糸を4面へ、4面の糸を2面へ（反時計回り、同時に）",
        ])
        #expect(stage.stepCount == stage.handCount)
        #expect(stage.stations(ofHand: 0).carried == [1, 3] && stage.stations(ofHand: 1).carried == [2, 4])
    }

    /// **Hand 1 turns clockwise and hand 2 anticlockwise, the two threads at
    /// once, and neither further than half a turn** (Task 068 2.1, 3.4): the
    /// thread's angle, followed through every moment of the hand, goes half a
    /// turn the book's way and never past it — not on, and back. The threads
    /// not carried never move.
    @Test func maruYotsuTurnsTheTextbooksWaysAndNoFurther() throws {
        let stage = try stage(try recipe("maru-yotsu-4"))
        for (hand, sign) in [(0, 1.0), (1, -1.0)] {
            let stations = stage.stations(ofHand: hand)
            var turned = [Int: Double]()
            var last = [Int: Double]()
            var most = [Int: Double]()
            for time in stride(from: 0.0, through: BraidStepTiming.normal.hand, by: 0.01) {
                let frame = BraidStepFrame.at(time, of: stations, carried: stations.carried, reduceMotion: false)
                for ball in frame.balls {
                    var turn = atan2(Double(ball.point.x), -Double(ball.point.y)) / (2 * .pi)
                    if turn < 0 { turn += 1 }
                    if let before = last[ball.thread] {
                        let step = between(before, turn)
                        #expect(step * sign >= -1e-9, "hand \(hand + 1): thread \(ball.thread) turns back")
                        turned[ball.thread, default: 0] += step
                    }
                    last[ball.thread] = turn
                    most[ball.thread] = max(most[ball.thread] ?? 0, abs(turned[ball.thread] ?? 0))
                }
                // The two carried threads have always turned alike: at once.
                let carried = stations.carried.sorted().compactMap { turned[$0] }
                #expect(carried.count < 2 || abs(carried[0] - carried[1]) < 1e-9, "hand \(hand + 1) at \(time)")
            }
            for thread in 1...4 {
                let whole = turned[thread] ?? 0
                if stations.carried.contains(thread) {
                    #expect(abs(whole - sign * 0.5) < 1e-9, "hand \(hand + 1): thread \(thread) \(whole)")
                    #expect((most[thread] ?? 0) <= 0.5 + 1e-9, "hand \(hand + 1): thread \(thread)")
                } else {
                    #expect((most[thread] ?? 0) < 1e-9, "hand \(hand + 1): thread \(thread)")
                }
            }
        }
    }

    // MARK: 4. 丸源氏 and 平源氏 on the textbook's round stand

    /// **丸源氏's four hands, in the textbook's words** (p.94–95), carried
    /// straight over the mirror; the stand labelled with its faces, 1面 at the
    /// top, 2面 on the left, 3面 at the bottom, 4面 on the right.
    @Test func maruGenjiIsTheTextbooksRoundStand() throws {
        let stage = try stage(try recipe("maru-genji-16"))
        #expect(Array(sentences(stage).prefix(4)) == [
            "3面の左端と右端の糸を、1面の中央へ（左手・右手）",
            "1面の左端と右端の糸を、3面の中央へ（左手・右手）",
            "4面の奥と手前の糸を、2面の中央へ（右手・左手）",
            "2面の奥と手前の糸を、4面の中央へ（右手・左手）",
        ])
        // 「1面」, not 「1」: not to be read as the colouring screen's place 1 (Task 068 追補1).
        #expect(stage.labels == [
            .init(text: "1面", turn: 0), .init(text: "4面", turn: 0.25),
            .init(text: "3面", turn: 0.5), .init(text: "2面", turn: 0.75),
        ])
        let first = stage.stations(ofHand: 0)
        #expect(first.carried.count == 2)
        #expect(first.ways.values.allSatisfy { $0 == .across })
        // The left hand's thread lands left of the middle of 1面, the right hand's right.
        let landings = first.carried.compactMap { first.afterCarrying[$0]?.turn }.map { between(0, $0) }.sorted()
        #expect(landings.count == 2 && landings[0] < 0 && landings[1] > 0)
    }

    /// 平源氏's fifth and sixth hands, in the textbook's words (p.96–97).
    @Test func hiraGenjiSaysTheTextbooksWords() throws {
        let said = sentences(try stage(try recipe("hira-genji-16")))
        #expect(said[2] == "3面の左から2番目と右から2番目の糸を、1面の中央へ（左手・右手）")
        #expect(said[4] == "3面の左端の糸を1面の左端の糸の右側へ、3面の右端の糸を1面の右端の糸の左側へ（左手・右手）")
        #expect(said[5] == "1面の左端と右端の糸を、3面の左端と右端へ（左手・右手）")
    }

    // MARK: 5. No two bobbins on top of each other

    /// **At no moment of any hand or setting do two bobbins overlap**, but for
    /// a carried one passing over the threads it goes by, which it is drawn
    /// over on purpose, and a thread the settle moves on purpose. At the start
    /// and end of every step none at all overlap.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func noTwoBobbinsOverlap(recipeID: String) throws {
        let stage = try stage(try recipe(recipeID))
        let least = 2 * stage.geometry.ballRadius
        func check(_ balls: [BraidStepFrame.Ball], _ label: String) {
            for (index, one) in balls.enumerated() {
                for other in balls[(index + 1)...] {
                    let distance = hypot(one.point.x - other.point.x, one.point.y - other.point.y)
                    #expect(distance >= least - 1e-9, "\(recipeID) \(label): threads \(one.thread) and \(other.thread)")
                }
            }
        }
        for number in 0..<stage.stepCount {
            // Every hand and setting of the step, a fast-forward's too.
            for (part, moment) in stage.moments(ofStep: number).enumerated() {
                let stations = moment.stations, timing = moment.timing
                let label = "step \(number + 1) part \(part + 1)"
                // Threads carried move over the others on purpose; a setting's do not.
                let moving = stations.isSetting ? [] : stations.carried
                for reduceMotion in [false, true] {
                    for time in stride(from: 0.0, through: timing.hand, by: min(0.05, timing.hand / 10)) {
                        let frame = BraidStepFrame.at(
                            time, of: stations, carried: stations.carried, reduceMotion: reduceMotion, timing: timing
                        )
                        check(frame.balls.filter { !moving.contains($0.thread) }, "\(label) at \(time)")
                    }
                }
                for time in [0, timing.hand] {
                    let frame = BraidStepFrame.at(time, of: stations, carried: stations.carried, reduceMotion: false, timing: timing)
                    check(frame.balls, "\(label) standing at \(time)")
                }
            }
        }
    }

    // MARK: 6. The round played on and on

    /// **The round plays again and again, and the threads go on with it**
    /// (Task 068 追補1): at every step the balls start where the step before
    /// left them, the same thread in each — over the end of a round and back
    /// past the first step alike. Nothing is wound back: after one round of
    /// 八つ金剛 S the threads are not where they began.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func theThreadsGoOnFromRoundToRound(recipeID: String) throws {
        let stage = try stage(try recipe(recipeID))
        let count = stage.stepCount
        // Every hand and setting in turn, the fast-forwards' included (Task 069).
        let moments = ((-2 * count)...(3 * count)).flatMap { step in
            stage.moments(ofStep: step).map { (step: step, moment: $0) }
        }
        for (was, now) in zip(moments, moments.dropFirst()) {
            let threads = now.moment.threads, threadsBefore = was.moment.threads
            #expect(Set(threads.values) == Set(1...threads.count), "\(recipeID) step \(now.step)")
            for (ball, thread) in threads {
                let there = try #require(now.moment.stations.before[ball])
                let ballBefore = try #require(threadsBefore.first { $0.value == thread }?.key)
                let left = try #require(was.moment.stations.after[ballBefore])
                #expect(abs(between(there.turn, left.turn)) < 1e-9 && abs(there.radius - left.radius) < 1e-9,
                        "\(recipeID) step \(now.step): thread \(thread)")
            }
        }
        if recipeID == "yatsu-kongo-s-8" {
            #expect(stage.threads(atStep: count) != stage.threads(atStep: 0))
        }
    }

    /// **A finger on a ball means the thread in it now, by the place it began at**
    /// (Task 106 追補1). 丸源氏's first two hands by the book: 10 and 7, the ends of
    /// 3面, to the middle of 1面; then 15 and 2, its ends, to the middle of 3面. Once
    /// the dan is done and set back, the next begins with the balls named afresh.
    @Test func aFingerOnABallMeansTheThreadInItNow() throws {
        let stage = try stage(try recipe("maru-genji-16"))
        let layout = BraidStandLayout(size: CGSize(width: 300, height: 300), labels: stage.labels) { _, size in
            CGSize(width: size, height: size)
        }
        let expected: [(step: Int, top: [Int], bottom: [Int])] = [
            (0, [15, 16, 1, 2], [10, 9, 8, 7]),
            (2, [16, 10, 7, 1], [9, 15, 2, 8]),
            (stage.stepCount, [16, 10, 7, 1], [9, 15, 2, 8]),
        ]
        for (step, top, bottom) in expected {
            let moment = stage.moment(atStep: step, time: 0, reduceMotion: false)
            let balls = BraidStepFrame.at(
                0, of: moment.stations, carried: moment.stations.carried, reduceMotion: false
            ).balls
            func touched(_ isThere: (CGPoint) -> Bool) -> [Int?] {
                balls.map(\.point).filter(isThere).sorted { $0.x < $1.x }.map { point in
                    // A little off the ball's middle, as a finger is.
                    let on = layout.onCanvas(point)
                    return layout.place(
                        at: CGPoint(x: on.x + 2, y: on.y - 3), of: balls, threads: moment.threads
                    )
                }
            }
            #expect(touched { $0.y < -abs($0.x) } == top, "step \(step)")
            #expect(touched { $0.y > abs($0.x) } == bottom, "step \(step)")
            #expect(layout.place(at: layout.middle, of: balls, threads: moment.threads) == nil)
        }
    }

    // MARK: 7. No dan is worked again

    /// **Every step is a normal hand's length, or of a carry more where two threads cross
    /// (Task 127), with no fast-forward** (Task 069),
    /// but for the two 返し組, the braids with a dan to work again
    /// (`YatsuKongoGaeshiTests`, `JurokuKongoGaeshiTests`).
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id).filter { !$0.contains("gaeshi") })
    func noFastForwardWithoutRepeats(recipeID: String) throws {
        let stage = try stage(try recipe(recipeID))
        #expect(stage.fastForwardSteps.isEmpty)
        for step in 0..<stage.stepCount {
            let threads = stage.stations(ofStep: step).inTurn.count
            #expect(stage.durations[step] == BraidStepTiming.normal.inTurn(threads).hand)
            #expect(stage.moments(ofStep: step).count == 1)
        }
    }

    // MARK: 8. Moving and playing

    /// **A carried thread slides round the rim the way it goes** and rides a
    /// little out as it passes; with 「視差効果を減らす」 it is switched, never part
    /// way. 八つ金剛 S's hand 1 takes place 5's thread anticlockwise past the east pair.
    @Test func theCarriedThreadSlidesTheWayItGoes() throws {
        let stage = try stage(try recipe("yatsu-kongo-s-8"))
        let stations = stage.stations(ofHand: 0)
        let middle = BraidStepTiming.normal.lead + BraidStepTiming.normal.carry / 2
        let frame = BraidStepFrame.at(middle, of: stations, carried: stations.carried, reduceMotion: false)
        let ball = try #require(frame.balls.last)
        #expect(ball.thread == 5 && ball.isCarried)
        var turn = atan2(Double(ball.point.x), -Double(ball.point.y)) / (2 * .pi)
        if turn < 0 { turn += 1 }
        #expect(between(homeTurn(stage, 2), turn) > 0 && between(turn, homeTurn(stage, 5)) > 0)
        #expect(hypot(ball.point.x, ball.point.y) > 1)
        let landing = try #require(stations.afterCarrying[5])
        #expect(frame.arrows == [BraidStepFrame.Arrow(
            thread: 5, from: homeTurn(stage, 5), to: landing.turn, landingRadius: landing.radius, way: .anticlockwise, gone: 0.5
        )])
        let places = [stations.before, stations.afterCarrying, stations.after].compactMap { $0[5] }.map(\.cartesian)
        for time in stride(from: 0.0, through: BraidStepTiming.normal.hand, by: 0.05) {
            let still = BraidStepFrame.at(time, of: stations, carried: stations.carried, reduceMotion: true)
            let point = try #require(still.balls.first { $0.thread == 5 }).point
            #expect(places.contains { abs($0.x - point.x) < 1e-9 && abs($0.y - point.y) < 1e-9 })
        }
    }

    @Test func playbackOpensStoppedBeforeTheFirstHandAndStepsBothWays() {
        let start = Date(timeIntervalSinceReferenceDate: 0)
        let hand = BraidStepTiming.normal.hand
        var playback = BraidStepPlayback()
        #expect(!playback.isRunning)
        #expect(playback.position(at: start.addingTimeInterval(10)) == .init(hand: 0, time: 0))

        playback.stepForward(at: start)
        #expect(playback.isRunning && !playback.isPlaying)
        #expect(playback.position(at: start.addingTimeInterval(hand / 2)).hand == 0)
        let after = start.addingTimeInterval(hand + 0.1)
        #expect(playback.hasFinishedStepping(at: after))
        playback.settle(at: after)
        #expect(!playback.isRunning)
        #expect(playback.position(at: after) == .init(hand: 1, time: 0))

        // Back over the hand, as fast as it went on, from where its threads came to rest
        // (Task 108 追補1).
        let whole = hand - BraidStepTiming.normal.rest
        playback.stepBack(at: after)
        #expect(playback.isRunning && !playback.isPlaying)
        #expect(playback.position(at: after) == .init(hand: 0, time: whole, isGoingBack: true))
        #expect(playback.position(at: after + 0.5) == .init(hand: 0, time: whole - 0.5, isGoingBack: true))
        #expect(playback.position(at: after + 0.5).shown(reduceMotion: true) == .init(hand: 0, time: 0))
        // Pressed on the way: that hand is back at its start, and the one before it goes.
        // Past the first step it is the round before's last (Task 068 追補1).
        playback.stepBack(at: after + 0.5)
        #expect(playback.position(at: after + 0.5) == .init(hand: -1, time: whole, isGoingBack: true))
        #expect(playback.hasFinishedStepping(at: after + 0.6 + whole))
        playback.settle(at: after + 0.6 + whole)
        #expect(!playback.isRunning && playback.position(at: after) == .init(hand: -1, time: 0))
        // On a hand on the way back: from its start.
        playback.stepBack(at: after)
        playback.stepForward(at: after + 0.5)
        #expect(playback.position(at: after + 0.5) == .init(hand: -2, time: 0))
        playback.settle(at: after + 0.5 + hand)
        #expect(playback.position(at: after) == .init(hand: -1, time: 0))

        playback.play(at: after)
        #expect(playback.isPlaying)
        let later = after.addingTimeInterval(2.5 * hand)
        let there = playback.position(at: later)
        #expect(there.hand == 1 && abs(there.time - hand / 2) < 1e-9)
        playback.pause(at: later)
        #expect(!playback.isRunning)
        #expect(playback.position(at: later.addingTimeInterval(5)) == there)
        // Back from part way through a hand: from there, to its start.
        playback.stepBack(at: later)
        #expect(playback.position(at: later) == .init(hand: 1, time: there.time, isGoingBack: true))
        #expect(playback.position(at: later + hand) == .init(hand: 1, time: 0))
    }

    /// **Each arrow is used up from its root as its thread goes** (Task 141): whole until the
    /// thread moves, never longer than a moment before, its root level with the ball, and gone
    /// once the thread lands — of threads carried in turn, each with its own. With
    /// 「視差効果を減らす」 it is whole or gone, as its ball is switched.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func anArrowIsUsedUpAsItsThreadGoes(recipeID: String) throws {
        let stage = try stage(try recipe(recipeID))
        let places = stage.geometry.placeCount
        func length(_ line: [CGPoint]) -> Double {
            zip(line, line.dropFirst()).reduce(0) { $0 + hypot($1.1.x - $1.0.x, $1.1.y - $1.0.y) }
        }
        for hand in 0..<stage.handCount {
            let stations = stage.stations(ofHand: hand)
            let timing = BraidStepTiming.normal.inTurn(stations.inTurn.count)
            func frame(_ time: Double, still: Bool = false) -> BraidStepFrame {
                .at(time, of: stations, carried: stations.carried, reduceMotion: still, timing: timing)
            }
            #expect(frame(0).arrows == stations.arrows && frame(timing.lead).arrows == stations.arrows)
            #expect(frame(timing.lead + timing.carry + 1e-6).arrows.isEmpty)
            var before = Dictionary(uniqueKeysWithValues: stations.arrows.map {
                ($0.thread, length($0.line(placeCount: places)))
            })
            #expect(Set(before.keys) == stations.carried)
            for time in stride(from: timing.lead, to: timing.lead + timing.carry, by: 0.05) {
                let now = frame(time)
                for (thread, last) in before {
                    let line = now.arrows.first { $0.thread == thread }?.line(placeCount: places) ?? []
                    #expect(length(line) <= last + 1e-9, "hand \(hand + 1), thread \(thread), \(time)")
                    before[thread] = length(line)
                    // On its way, and not within a ball's room of either end, which an arrow
                    // stops short of; and not one inside the balls, its own out on the rim (Task 143).
                    guard let root = line.first, line.count > 1, let way = stations.ways[thread], way != .across,
                          !now.arrows.contains(where: \.isInsideTheBalls), let ball = now.balls.first(where: { $0.thread == thread }) else { continue }
                    let apart = between(BraidStepFrame.turn(of: ball.point), BraidStepFrame.turn(of: root))
                    #expect(abs(apart) <= 0.12 / Double(places) + 1e-9, "hand \(hand + 1), thread \(thread), \(time)")
                }
                #expect(frame(time, still: true).arrows.allSatisfy { stations.arrows.contains($0) })
            }
            #expect(frame(timing.lead + timing.carry, still: true).arrows.isEmpty)
        }
    }

    /// **A ring stands where each thread carried is set down, at its arrow's tip** (Task 142):
    /// where the carry leaves the thread and not where it settles; from the start of the hand
    /// until its ball is there, played or switched; and none in a setting or a fast-forward, or
    /// for two that change places (Task 143).
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func aRingStandsWhereAThreadIsLaidUntilItIs(recipeID: String) throws {
        let stage = try stage(try recipe(recipeID))
        let places = Double(stage.geometry.placeCount)
        func isAt(_ one: CGPoint, _ other: CGPoint?) -> Bool {
            other.map { hypot(one.x - $0.x, one.y - $0.y) < 1e-9 } ?? false
        }
        for step in 0..<stage.stepCount {
            for moment in stage.moments(ofStep: step) {
                let (stations, timing) = (moment.stations, moment.timing)
                let isShown = !stations.isSetting && !stations.isFastForward
                for reduceMotion in [false, true] {
                    for time in stride(from: 0.0, through: timing.hand, by: timing.hand / 40) {
                        let frame = BraidStepFrame.at(
                            time, of: stations, carried: stations.carried, reduceMotion: reduceMotion, timing: timing
                        )
                        // Those still on their way: not set down yet, nor settled after.
                        let waiting = frame.balls.filter { ball in
                            stations.carried.contains(ball.thread) && time < timing.lead + timing.carry
                                && !isAt(ball.point, stations.afterCarrying[ball.thread]?.cartesian)
                        }.map(\.thread)
                        #expect(Set(frame.arrows.map(\.thread)) == (isShown ? Set(waiting) : []),
                                "step \(step + 1) at \(time) \(reduceMotion)")
                        for arrow in frame.arrows {
                            #expect((arrow.landing == nil) == arrow.changesPlaces)
                            guard let landing = arrow.landing else { continue }
                            #expect(isAt(landing, stations.afterCarrying[arrow.thread]?.cartesian))
                        }
                    }
                }
                for arrow in stations.arrows {
                    // One inside the balls comes at its ring aslant (`AyasugiTests`).
                    guard let landing = arrow.landing, !arrow.isInsideTheBalls else { continue }
                    let tip = try #require(arrow.line(placeCount: stage.geometry.placeCount).last)
                    let apart = between(BraidStepFrame.turn(of: tip), BraidStepFrame.turn(of: landing))
                    #expect(abs(apart) <= 0.12 / places + 1e-9, "step \(step + 1), thread \(arrow.thread)")
                }
            }
        }
    }

    /// **Of two that cross, the upper's arrow is whole until the lower's is used up**
    /// (Task 141; 十二平唐組, Task 127).
    @Test func arrowsInTurnAreUsedUpInTurn() throws {
        let stations = try stage(try recipe("juni-hirakara-12")).stations(ofHand: 0)
        let timing = BraidStepTiming.normal.inTurn(stations.inTurn.count)
        func gone(_ share: Double) -> [Double] {
            BraidStepFrame.at(
                timing.lead + timing.carry * share, of: stations, carried: stations.carried,
                reduceMotion: false, timing: timing
            ).arrows.map(\.gone)
        }
        let lower = gone(0.25), upper = gone(0.75)
        #expect(lower.count == 2 && abs(lower[0] - 0.5) < 1e-9 && lower[1] == 0)
        #expect(upper.count == 1 && abs(upper[0] - 0.5) < 1e-9)
    }

    /// **No arrow goes all the way round** (Task 141): no hand sets a thread down where it took
    /// it up, and an arrow round the rim is a little shorter than its thread's own way.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func noArrowGoesAllTheWayRound(recipeID: String) throws {
        let stage = try stage(try recipe(recipeID))
        for hand in 0..<stage.handCount {
            for arrow in stage.stations(ofHand: hand).arrows {
                #expect(abs(between(arrow.from, arrow.to)) > 0.05, "hand \(hand + 1)")
                #expect(arrow.turnsRound < 0.66, "hand \(hand + 1)")
                guard arrow.way != .across, !arrow.isInsideTheBalls else { continue }
                let line = arrow.line(placeCount: stage.geometry.placeCount)
                let drawn = zip(line, line.dropFirst()).reduce(0) {
                    $0 + abs(between(BraidStepFrame.turn(of: $1.0), BraidStepFrame.turn(of: $1.1)))
                }
                #expect(drawn < arrow.turnsRound && drawn > 0, "hand \(hand + 1)")
            }
        }
    }

    /// **Two carried the same way, all the way round between them, are shown inside the balls**
    /// (Task 143), and only in these four: outside the rim their arrows would ring the stand.
    /// Each is clear of the hole and of every ball, and the two keep well apart from end to end.
    /// Where the two change places each passes the middle on the side its thread goes by, and no
    /// ring stands on either ball; 綾杉組's keep to the near side (追補1).
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func twoThatRingTheStandAreShownInsideTheBalls(recipeID: String) throws {
        let stage = try stage(try recipe(recipeID))
        let places = stage.geometry.placeCount
        let hands = (0..<stage.handCount).map { stage.stations(ofHand: $0) }
        let inside = hands.filter { $0.arrows.contains(where: \.isInsideTheBalls) }
        let expected = ["maru-yotsu-4": 2, "kusari-tsunagi-8": 4, "yatsu-tsukushi-8": 6, "ayasugi-12": 6]
        #expect(inside.count == expected[recipeID] ?? 0)
        for stations in hands where !inside.contains(stations) {
            #expect(stations.arrows.map(\.turnsRound).reduce(0, +) < 0.9 && !stations.arrows.contains(where: \.changesPlaces))
        }
        func apart(_ one: CGPoint, _ other: CGPoint) -> Double { hypot(one.x - other.x, one.y - other.y) }
        for stations in inside {
            #expect(stations.arrows.count == 2)
            let changes = recipeID != "ayasugi-12"
            let lines = stations.arrows.map { $0.line(placeCount: places) }
            for (arrow, line) in zip(stations.arrows, lines) {
                #expect(arrow.isInsideTheBalls && arrow.changesPlaces == changes)
                #expect(line.allSatisfy { hypot($0.x, $0.y) < 0.9 }, "inside the balls")
                #expect(line.allSatisfy { hypot($0.x, $0.y) > 0.4 }, "clear of the hole")
                // Half way along, half way round the way its thread goes, or the other way.
                let half = line[line.count / 2], side: Double = arrow.way == .clockwise ? 1 : -1
                let turn = BraidStepFrame.turn(of: half)
                #expect(abs(between(arrow.from + side * arrow.turnsRound / 2 + (changes ? 0 : 0.5), turn)) < 1e-9)
                for (thread, seat) in stations.before {
                    let least = line.map { apart($0, seat.cartesian) }.min() ?? 0
                    #expect(least > stage.geometry.ballRadius + 0.1, "thread \(arrow.thread) by \(thread)")
                }
            }
            let least = lines[0].flatMap { one in lines[1].map { apart(one, $0) } }.min() ?? 0
            #expect(least > 0.35)
            for reduceMotion in [false, true] {
                for time in stride(from: 0.0, through: BraidStepTiming.normal.hand, by: 0.1) {
                    let frame = BraidStepFrame.at(
                        time, of: stations, carried: stations.carried, reduceMotion: reduceMotion
                    )
                    #expect(frame.arrows.allSatisfy { ($0.landing == nil) == changes })
                }
            }
        }
    }

    /// Going back over a hand (Task 108 追補1), its threads pass where they passed, and its
    /// arrow **grows back to its root with them** (Task 141).
    @Test func goingBackTheArrowGrowsBackWithTheThreads() throws {
        let stage = try stage(try recipe("maru-genji-16"))
        let start = Date(timeIntervalSinceReferenceDate: 0)
        let timing = BraidStepTiming.normal
        var playback = BraidStepPlayback(durations: stage.durations)
        playback.stepForward(at: start)
        playback.settle(at: start + timing.hand)
        playback.stepBack(at: start + timing.hand)
        // Its threads settled, half way back, and back.
        let frames = [0, timing.settle + timing.carry / 2, timing.settle + timing.carry].map { time in
            let position = playback.position(at: start + timing.hand + time)
            return stage.picture(atStep: position.hand, time: position.time, reduceMotion: false).frame
        }
        #expect(frames[0].arrows.isEmpty)
        #expect(frames[1].arrows.count == 2 && frames[1].arrows.allSatisfy { abs($0.gone - 0.5) < 1e-6 })
        #expect(frames[2].arrows.map(\.thread) == stage.stations(ofStep: 0).arrows.map(\.thread))
        #expect(frames[2].arrows.allSatisfy { $0.gone < 1e-9 })
    }
}
