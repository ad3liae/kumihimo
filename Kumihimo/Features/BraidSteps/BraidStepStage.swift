import Foundation

/// **Where every thread stands at each moment of each hand, and what the hand
/// is called** (Task 066, Task 067, Task 068): the working's round
/// (`BraidBookWorking.round`) as the drawing plays it. Before the hand, where
/// its carries set the threads down, and after it has settled — the book's
/// adjustments made. **At the end of a dan one more step sets every thread back
/// in the starting form**: it is not a hand, and the count stays at the dan's
/// last. **A hand of the disk that goes over no thread is such a step too** (Task
/// 142, the author: 「整えるだけのものは、サイクル終わりの整えと同じ扱いでOK」),
/// wherever in the dan it is: it makes no stitch, and only lines the threads up.
///
/// **The round plays on and on, and the threads go on with it** (Task 068
/// 追補1): a ball is named by the place it stands at as its dan begins, and
/// which thread it is — whose colour — follows from how many dans have gone
/// (`threads(atStep:)`). Nothing is wound back.
///
/// **A dan the book works again and again is shown once at the normal speed,
/// and the rest of the times fast-forwarded** (Task 069): one step of the
/// playback, every hand of every time really worked, so the colours are the
/// braid's own. **At the stand every time is played, a hand a step** (Task 113
/// 追補1): `fastForwards` is false there.
///
/// The places are named where they began: 「場所5」 on one, 「場所2の隣」
/// between. A braid worked on a round stand's faces is said in the book's own
/// words instead (「3面の左端と右端の糸を、1面の中央へ（左手・右手）」), and
/// its faces are what the stand is labelled with.
struct BraidStepStage {
    struct Stations: Equatable {
        /// The hand it is in its dan, from 0; for a setting the hand before it, or the
        /// first where its dan begins with one (Task 142: 八つ瀬組).
        let hand: Int
        /// Hands in its dan, the settings not counted: not always as many as the book's
        /// (Task 142).
        let handsInDan: Int
        /// **Lining the threads up**, once a dan is done or within it (Task 142): not a
        /// hand, and nothing lit.
        let isSetting: Bool
        /// **The step that ends its dan with every thread where the dan began**: the
        /// setting back, or the last hand where none follows it (Task 123 追補1, 八つ瀬組's).
        /// The numbers turn over in it.
        let endsInTheStartingForm: Bool
        /// **Worked again, fast-forwarded** (Task 069): nothing lit, no arrow.
        let isFastForward: Bool
        /// **The name of the hand-over it is a hand or the setting of**
        /// (「持ち替え」); `nil` for any other. The book counts no hand-over as a
        /// dan (Task 113 追補1).
        let handOver: String?
        /// The threads the step moves as it carries: a hand's carries, lit from
        /// its start until it settles; every thread a setting moves.
        let carried: Set<Int>
        /// **Its threads one after another, each over the one before** (Task 127): a hand whose
        /// threads cross. Empty for one that carries its threads at once.
        let inTurn: [Int]
        let before: [Int: BraidStepFrame.Polar]
        let afterCarrying: [Int: BraidStepFrame.Polar]
        let after: [Int: BraidStepFrame.Polar]
        /// The way round each thread it carries goes.
        let ways: [Int: BraidStepWay]
        let arrows: [BraidStepFrame.Arrow]
        /// The hand in words, as the picture shows it.
        let sentence: String

        /// 「3 / 4 手目」, and **`nil` for a setting, which is no hand** (Task 142 追補1): with the
        /// number of the hand before it, or of the one to come, two steps running were the same.
        var count: String? { isSetting ? nil : BraidStepsStrings.count(hand + 1, of: handsInDan) }

        /// **This setting and the one straight after it as one** (Task 142), so that the
        /// same is never said twice running: every thread goes to where the second leaves it.
        func goingOn(to next: Stations) -> Stations {
            Stations(
                hand: hand, handsInDan: handsInDan, isSetting: true,
                endsInTheStartingForm: next.endsInTheStartingForm, isFastForward: isFastForward,
                handOver: handOver, carried: Set(before.keys.filter { before[$0] != next.after[$0] }), inTurn: [],
                before: before, afterCarrying: next.after, after: next.after, ways: [:],
                arrows: [], sentence: sentence
            )
        }

        /// The same, fast-forwarded and said otherwise.
        func fastForwarded(saying sentence: String) -> Stations {
            Stations(
                hand: hand, handsInDan: handsInDan, isSetting: isSetting,
                endsInTheStartingForm: endsInTheStartingForm, isFastForward: true,
                handOver: handOver, carried: carried, inTurn: inTurn,
                before: before, afterCarrying: afterCarrying, after: after, ways: ways,
                arrows: [], sentence: sentence
            )
        }
    }

    /// A number drawn round the stand: a place's, or a face's.
    struct Label: Equatable {
        let text: String
        let turn: Double
    }

    /// **A number as it is drawn at a moment** (Task 115): where it stands, and how
    /// strongly. While a ball is set back two share it, the one fading as the other
    /// comes.
    struct ShownLabel: Equatable {
        let text: String
        let turn: Double
        var opacity: Double = 1
    }

    /// **What the stand shows at a moment of a step** (Task 115): the hand or
    /// setting, its frame, and the numbers round it. The braiding mode, the detail's
    /// steps and the tests all draw from this.
    struct Picture: Equatable {
        let moment: Moment
        let frame: BraidStepFrame
        let labels: [ShownLabel]
    }

    /// **One hand or setting within a step of the playback**: a step is one
    /// of them, or a fast-forward of many.
    struct Part: Equatable {
        let stations: Stations
        let timing: BraidStepTiming
        /// The dan worked, counted through the round's dans every time the
        /// book works them.
        let dan: Int
    }

    /// **What to draw at a moment of a step**: the hand or setting, the time
    /// into it, and which thread each ball is.
    struct Moment: Equatable {
        let stations: Stations
        let time: Double
        let timing: BraidStepTiming
        let threads: [Int: Int]
    }

    let working: BraidBookWorking
    let labels: [Label]
    private let steps: [[Part]]
    /// The fast-forwards, and what is said of each when it is not played out
    /// (「この4手を6回くり返した」).
    private let doneSaying: [Int: String]
    private let handSteps: [Int]
    /// For each dan worked in a round, the place each ball stood at as the
    /// round began.
    private let fromRoundStart: [[Int: Int]]
    /// **Where the thread at each place as a round begins stood as the round
    /// before it began**: one round's turning of the threads.
    private let roundBefore: [Int: Int]
    /// Rounds until every thread is back where it began.
    private let roundsToComeBack: Int

    var geometry: BraidBookGeometry { working.geometry }
    /// Hands in a round, each shown at the normal speed once.
    var handCount: Int { handSteps.count }
    /// Steps of the playback in a round: hands, settings and fast-forwards,
    /// again and again.
    var stepCount: Int { steps.count }
    /// How long each step of a round takes.
    var durations: [Double] { steps.map { $0.reduce(0) { $0 + $1.timing.hand } } }
    /// The steps that fast-forward.
    var fastForwardSteps: Set<Int> { Set(doneSaying.keys) }
    /// **The steps of a round that begin a dan**, whatever they are: a hand, or a setting
    /// (Task 142: 八つ瀬組). A hand-over is no dan (Task 113 追補1), and a fast-forward goes
    /// on with the one it repeats.
    let danStarts: [Int]

    /// `fastForwards`: whether a dan the book works again and again is played at
    /// the normal speed once and fast-forwarded the rest of the times, or played
    /// every time, a hand a step.
    init?(recipe: BraidRecipe, stand: BraidStand, fastForwards: Bool = true) {
        guard let working = BraidBookWorking(recipe: recipe, stand: stand),
              working.round.contains(where: { !$0.hands.isEmpty }) else { return nil }
        func polars(_ seats: [Int: BraidBookWorking.Seat]) -> [Int: BraidStepFrame.Polar] {
            seats.mapValues { BraidStepFrame.Polar(turn: $0.turn, radius: $0.radius) }
        }
        let homeTurns = working.homes.mapValues(\.turn)
        // On a place within half a drawn notch: a thread set down beside
        // another is a whole one off.
        let onAPlace: Double
        if case .disk(let notches) = working.form {
            onAPlace = working.geometry.notchTurn(notches: notches) / 2
        } else {
            onAPlace = working.geometry.faceTurn / 2
        }
        // **Midway between two places, it is beside the one the thread takes once
        // the dan is done** (Task 104): a slit between two pairs is a notch from
        // both, and the thread it lands beside there is its new partner.
        func spot(at turn: Double, taking place: Int?) -> BraidStepsStrings.Spot {
            let away = homeTurns.mapValues { abs(BraidBookWorking.between(turn, $0)) }
            let least = away.values.min() ?? .infinity
            let nearest = away.filter { $0.value < least + 1e-9 }.keys
            return BraidStepsStrings.Spot(
                place: nearest.first { $0 == place } ?? nearest.min() ?? 1, isBeside: least >= onAPlace
            )
        }

        func timing(_ stations: Stations) -> BraidStepTiming { .normal.inTurn(stations.inTurn.count) }

        var steps = [[Part]]()
        var doneSaying = [Int: String]()
        var handSteps = [Int]()
        var worked = 0
        for dan in working.round {
            // The dan once, at the normal speed: its hands and its setting.
            var once = [Stations]()
            let named = dan.hands.first.flatMap { working.tableCount > 1 || $0.isHandOver ? $0.name : nil }
            // **A hand of the disk that goes over no thread lines up, and is not counted**
            // (Task 142). A round stand's table does not say what its hands go over.
            let linesUp = dan.hands.map { $0.standHand == nil && $0.carries.allSatisfy(\.over.isEmpty) }
            let handsInDan = linesUp.filter { !$0 }.count
            var hands = 0
            func append(_ stations: Stations) {
                if stations.isSetting, let last = once.last, last.isSetting {
                    once[once.count - 1] = last.goingOn(to: stations)
                } else {
                    once.append(stations)
                }
            }
            let name = BraidStepsStrings.danName(named, hands: handsInDan, repeats: dan.repeats)
            let handOver = dan.hands.first.flatMap { $0.isHandOver ? $0.name : nil }
            for (index, hand) in dan.hands.enumerated() {
                let before = polars(hand.before), afterCarrying = polars(hand.afterCarrying)
                let after = polars(hand.after)
                var ways = [Int: BraidStepWay]()
                for carry in hand.carries { ways[carry.thread] = carry.way }
                let inTurn = hand.standHand?.crosses == true ? hand.carries.map(\.thread) : []
                var arrows = hand.carries.compactMap { carry in
                    before[carry.thread].flatMap { from in
                        afterCarrying[carry.thread].map {
                            BraidStepFrame.Arrow(
                                thread: carry.thread, from: from.turn, to: $0.turn, landingRadius: $0.radius,
                                way: carry.way, isOver: (inTurn.firstIndex(of: carry.thread) ?? 0) > 0
                            )
                        }
                    }
                }
                // **Two the same way, all the way round between them, are drawn inside the balls**
                // (Task 143): outside the rim they would ring the stand.
                if arrows.count == 2, arrows[0].way == arrows[1].way,
                   arrows[0].turnsRound + arrows[1].turnsRound > 1 - 1e-9 {
                    let changesPlaces = zip(arrows, arrows.reversed()).allSatisfy {
                        abs(BraidBookWorking.between($0.to, $1.from)) < 1e-9
                    }
                    for index in arrows.indices {
                        arrows[index].isInsideTheBalls = true
                        arrows[index].changesPlaces = changesPlaces
                    }
                }
                let sentence: String
                if linesUp[index] {
                    sentence = BraidStepsStrings.setting
                } else if let standHand = hand.standHand {
                    sentence = BraidStepsStrings.named(name, BraidStepsStrings.standSentence(standHand))
                } else {
                    sentence = BraidStepsStrings.diskSentence(
                        carries: hand.carries.map { carry in
                            (from: spot(at: before[carry.thread]?.turn ?? 0, taking: nil),
                             to: spot(at: afterCarrying[carry.thread]?.turn ?? 0, taking: dan.ends[carry.thread]),
                             way: carry.way)
                        },
                        isHandOver: hand.isHandOver,
                        name: name
                    )
                }
                if !linesUp[index] { hands += 1 }
                append(Stations(
                    hand: max(hands - 1, 0), handsInDan: handsInDan, isSetting: linesUp[index],
                    endsInTheStartingForm: hand.endsADan && hand.setting == nil, isFastForward: false,
                    handOver: handOver,
                    carried: Set(hand.carries.map(\.thread)), inTurn: inTurn,
                    // The threads it adjusts are not lit: they only make room, and would hide
                    // which it carries (Task 128 on a round stand, Task 131 on a disk).
                    before: before, afterCarrying: afterCarrying, after: after, ways: ways,
                    arrows: linesUp[index] ? [] : arrows,
                    sentence: sentence
                ))
                if let setting = hand.setting.map(polars) {
                    append(Stations(
                        hand: max(hands - 1, 0), handsInDan: handsInDan, isSetting: true,
                        endsInTheStartingForm: true, isFastForward: false,
                        handOver: handOver,
                        carried: Set(setting.keys.filter { setting[$0] != after[$0] }), inTurn: [],
                        before: after, afterCarrying: setting, after: setting,
                        ways: [:], arrows: [], sentence: BraidStepsStrings.setting
                    ))
                }
            }
            for stations in once {
                if !stations.isSetting { handSteps.append(steps.count) }
                steps.append([Part(stations: stations, timing: timing(stations), dan: worked)])
            }
            worked += 1
            // The second time to the last, every hand as it was the first time.
            if !fastForwards {
                for _ in 1..<max(dan.repeats, 1) {
                    steps += once.map { [Part(stations: $0, timing: timing($0), dan: worked)] }
                    worked += 1
                }
            }
            // The second time to the last, fast-forwarded as one step.
            if fastForwards, dan.repeats > 1 {
                var fast = [Part]()
                for time in 2...dan.repeats {
                    let saying = BraidStepsStrings.repeating(named, hands: handsInDan, time: time, of: dan.repeats)
                    fast += once.map {
                        Part(stations: $0.fastForwarded(saying: saying), timing: .fastForward, dan: worked)
                    }
                    worked += 1
                }
                doneSaying[steps.count] = BraidStepsStrings.repeated(named, hands: handsInDan, times: dan.repeats)
                steps.append(fast)
            }
        }

        // Each dan's balls named back to the places they stood at as the round
        // began, dan by dan, every time the book works it.
        let places = Array(working.homes.keys)
        var fromRoundStart = [Dictionary(uniqueKeysWithValues: places.map { ($0, $0) })]
        for dan in working.round {
            for _ in 0..<dan.repeats {
                guard let current = fromRoundStart.last else { return nil }
                var next = [Int: Int]()
                for (from, to) in dan.ends {
                    guard let start = current[from] else { return nil }
                    next[to] = start
                }
                guard next.count == places.count else { return nil }
                fromRoundStart.append(next)
            }
        }
        guard let roundBefore = fromRoundStart.popLast(), fromRoundStart.count == worked else { return nil }
        var rounds = 1
        var turned = roundBefore
        while turned.contains(where: { $0.key != $0.value }), rounds <= places.count * places.count {
            turned = turned.mapValues { roundBefore[$0] ?? $0 }
            rounds += 1
        }

        switch working.form {
        case .disk:
            labels = homeTurns.sorted { $0.key < $1.key }.map { Label(text: "\($0.key)", turn: $0.value) }
        case .stand(let hands):
            // The faces are marked, as the book's stand is; a border between two is not.
            labels = hands.faces.compactMap { face in
                guard case .face(let number) = face.name else { return nil }
                return Label(text: BraidStepsStrings.faceLabel(number), turn: face.turn)
            }
        }
        self.working = working
        self.steps = steps
        self.doneSaying = doneSaying
        self.handSteps = handSteps
        danStarts = steps.indices.filter {
            let part = steps[$0][0]
            return part.stations.handOver == nil && !part.stations.isFastForward
                && ($0 == 0 || steps[$0 - 1][0].dan != part.dan)
        }
        self.fromRoundStart = fromRoundStart
        self.roundBefore = roundBefore
        roundsToComeBack = rounds
    }

    /// **What to draw at a moment of any step**, the round played again and
    /// again: step 0 is the first hand, `stepCount` the first hand again, -1
    /// the last step of the round before. **With 「視差効果を減らす」 a
    /// fast-forward is not played out**: it stands at its end, said to be done.
    func moment(atStep step: Int, time: Double, reduceMotion: Bool) -> Moment {
        let index = Self.wrapped(step, steps.count)
        let parts = steps[index]
        if reduceMotion, let done = doneSaying[index], let last = parts.last {
            return Moment(
                stations: last.stations.fastForwarded(saying: done), time: last.timing.hand, timing: last.timing,
                threads: threads(of: last, atStep: step)
            )
        }
        var into = max(time, 0)
        for part in parts.dropLast() {
            guard into >= part.timing.hand else {
                return Moment(stations: part.stations, time: into, timing: part.timing, threads: threads(of: part, atStep: step))
            }
            into -= part.timing.hand
        }
        let last = parts[parts.count - 1]
        return Moment(stations: last.stations, time: into, timing: last.timing, threads: threads(of: last, atStep: step))
    }

    /// **Whether the numbers go round with the balls** (Task 115): a disk's places do;
    /// a round stand's faces stay where they are.
    var numbersGoRound: Bool {
        if case .disk = working.form { return true }
        return false
    }

    /// **The stand at a moment of any step**: the moment, its frame, and the numbers.
    func picture(atStep step: Int, time: Double, reduceMotion: Bool) -> Picture {
        let moment = moment(atStep: step, time: time, reduceMotion: reduceMotion)
        let stations = moment.stations
        let frame = BraidStepFrame.at(
            moment.time, of: stations, carried: stations.carried,
            reduceMotion: reduceMotion, timing: moment.timing
        )
        return Picture(
            moment: moment, frame: frame, labels: shownLabels(on: frame, at: moment, reduceMotion: reduceMotion)
        )
    }

    /// **On a disk each number goes round with its ball** (Task 115, the author: 「糸位置の
    /// ラベルは初期配置にしないで」): the place the ball stood at as its dan began,
    /// which is what the words call it — 「場所5の糸を、左回りに場所2の隣へ」 leaves 「5」
    /// beside 「2」. A place left empty has no number. **As the threads are set back the
    /// number turns into the place the ball is set back at**, so that the next dan
    /// begins with every number on its place, as the words of that dan call them.
    /// **A dan that ends with every thread where it began has no setting back, and its
    /// last step turns the numbers instead, as its carries go** (Task 123 追補1). Within
    /// any other step, a setting on the way too (Task 142), a number stays what it is. A
    /// round stand's faces stay where they are.
    private func shownLabels(on frame: BraidStepFrame, at moment: Moment, reduceMotion: Bool) -> [ShownLabel] {
        guard numbersGoRound else { return labels.map { ShownLabel(text: $0.text, turn: $0.turn) } }
        let stations = moment.stations
        let turns = stations.endsInTheStartingForm
        let setBack = turns
            ? BraidStepFrame.carried(at: moment.time, timing: moment.timing, reduceMotion: reduceMotion) : 0
        return frame.balls.sorted { $0.thread < $1.thread }.flatMap { ball -> [ShownLabel] in
            let turn = BraidStepFrame.turn(of: ball.point)
            let now = ShownLabel(text: "\(ball.thread)", turn: turn, opacity: 1 - setBack)
            guard turns, let seat = stations.after[ball.thread],
                  let place = working.homes.first(where: {
                      abs(BraidBookWorking.between($0.value.turn, seat.turn)) < 1e-9
                  })?.key, place != ball.thread
            else { return [ShownLabel(text: "\(ball.thread)", turn: turn)] }
            let then = ShownLabel(text: "\(place)", turn: turn, opacity: setBack)
            return [now, then].filter { $0.opacity > 0 }
        }
    }

    /// Every hand or setting of a step, each at its start.
    func moments(ofStep step: Int) -> [Moment] {
        steps[Self.wrapped(step, steps.count)].map {
            Moment(stations: $0.stations, time: 0, timing: $0.timing, threads: threads(of: $0, atStep: step))
        }
    }

    /// A step's first hand or setting.
    func stations(ofStep step: Int) -> Stations {
        steps[Self.wrapped(step, steps.count)][0].stations
    }

    /// **Which thread each ball is as a step begins** — the place it stood at
    /// when the braid began, whose colour it has —, the rounds before it having
    /// turned the threads on.
    func threads(atStep step: Int) -> [Int: Int] {
        threads(of: steps[Self.wrapped(step, steps.count)][0], atStep: step)
    }

    /// A hand's own step in the round, the hands counted through its dans.
    func stations(ofHand index: Int) -> Stations {
        stations(ofStep: handSteps[Self.wrapped(index, handSteps.count)])
    }

    /// The setting that follows a hand, if one does.
    func setting(afterHand index: Int) -> Stations? {
        let next = handSteps[Self.wrapped(index, handSteps.count)] + 1
        guard next < steps.count, steps[next][0].stations.isSetting, !steps[next][0].stations.isFastForward
        else { return nil }
        return steps[next][0].stations
    }

    private func threads(of part: Part, atStep step: Int) -> [Int: Int] {
        let round = Int((Double(step) / Double(steps.count)).rounded(.down))
        let times = Self.wrapped(round, roundsToComeBack)
        return fromRoundStart[part.dan].mapValues { place in
            var thread = place
            for _ in 0..<times { thread = roundBefore[thread] ?? thread }
            return thread
        }
    }

    private static func wrapped(_ value: Int, _ count: Int) -> Int {
        guard count > 0 else { return 0 }
        return (value % count + count) % count
    }
}
