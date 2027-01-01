import CoreGraphics
import Foundation

/// How long each part of a hand takes, in seconds (Task 061). **The author
/// decides the speed**; the normal follows the reviewer's 0.8 s a hand and
/// 0.4 s between.
struct BraidStepTiming: Equatable {
    /// The carried thread lit and its arrow shown, before it moves.
    let lead: Double
    /// Sliding round the rim to where it goes.
    let carry: Double
    /// The closing's tidying, and a thread waiting beside a place moving on to it.
    let settle: Double
    /// Still, before the next hand.
    let rest: Double

    var hand: Double { lead + carry + settle + rest }

    static let normal = BraidStepTiming(lead: 0.35, carry: 0.8, settle: 0.3, rest: 0.4)

    /// **Threads carried one after another in one hand** (Task 127): each has the time of a
    /// carry to itself.
    func inTurn(_ threads: Int) -> BraidStepTiming {
        BraidStepTiming(lead: lead, carry: carry * Double(max(threads, 1)), settle: settle, rest: rest)
    }

    /// **A hand fast-forwarded** (Task 069): about a quarter of a second, no
    /// time before it moves.
    static let fastForward = BraidStepTiming(lead: 0, carry: 0.17, settle: 0.05, rest: 0.03)
}

/// **Where everything on the stand is at one moment of a hand** (Task 061), on
/// a stand of unit radius seen from above: place 1 at the top, the places
/// running clockwise, as the colouring screen draws them. x runs right and y
/// down, so a point can be scaled straight onto a canvas. Every thread stands
/// where the working puts it (`BraidStepStage`, Task 067).
///
/// A pure function of the hand and the time into it, so going back over a hand
/// is only asking for earlier and earlier times (Task 108 追補1).
struct BraidStepFrame: Equatable {
    struct Ball: Equatable {
        /// Named by the place it stood at as its dan began (`BraidStepStage`); which
        /// thread that is, and so its colour, the stage's `threads` says.
        let thread: Int
        let point: CGPoint
        /// Lit: carried in this hand, until it has settled. What a hand adjusts is not (Task 131).
        let isCarried: Bool
    }

    /// From where the carried thread stands to where it is set down, in turns
    /// clockwise from the top, the way it goes.
    struct Arrow: Equatable {
        /// The thread it is for, named as its ball is.
        let thread: Int
        let from: Double
        let to: Double
        /// How far out its thread is set down, the rim being 1.
        let landingRadius: Double
        let way: BraidStepWay
        /// **It crosses over the arrows before it** (Task 127), which are broken where they
        /// meet, as the books draw a crossing.
        var isOver = false
        /// **Drawn inside the balls, though its thread goes round the rim** (Task 143): one of two
        /// that go the same way and all the way round between them, which outside the rim ring
        /// the stand and read as turning it.
        var isInsideTheBalls = false
        /// **The two change places**: each is set down where the other was taken up. Their arrows
        /// bulge to the sides their threads go by, with the middle between them.
        var changesPlaces = false
        /// **How much of its way its thread has gone** (Task 141), from 0 to 1: the arrow is
        /// used up from its root as the thread goes along it.
        var gone: Double = 0

        /// How far round the rim it goes, in turns; none for one straight over the middle.
        var turnsRound: Double {
            switch way {
            case .clockwise: BraidBookWorking.unit(to - from)
            case .anticlockwise: BraidBookWorking.unit(from - to)
            case .across: 0
            }
        }

        /// **Where its thread is set down** (Task 142, the author: 「行き先を示すのはとても良い案」):
        /// a ring stands there for as long as there is an arrow. **None for two that change
        /// places** (Task 143), whose rings would lie on each other's balls and say nothing.
        var landing: CGPoint? { changesPlaces ? nil : Polar(turn: to, radius: landingRadius).cartesian }

        /// How far out an arrow over the middle begins and ends, inside the balls.
        private static let acrossRadius: Double = 0.8
        /// **How far from the middle one of two that change places passes it** (Task 143): the two
        /// are as far apart there as nearly half the board, clear of the hole between them and of
        /// the balls at the sides, as the author asked (「中央部はもっとあけていい」).
        private static let bulge: Double = 0.5
        /// How far to its own side it begins and ends, in turns, where the other ends and begins
        /// (the author: 「始点と終点で二つの矢印が重なるような感じではなく」).
        private static let aside: Double = 0.04
        /// **How far one laid elsewhere bows away from the middle** (Task 143 追補1): enough to
        /// tell it from the threads' own lines, and no more. It goes all but straight to its ring.
        private static let bow: Double = 0.09
        /// How far from its ball it begins, and from its ring it ends.
        private static let room: Double = 0.2

        /// **What is left of its line** (Task 141), from its root to its tip, on a stand of
        /// unit radius: an arc just outside the rim the way the thread goes; straight over the
        /// middle for a thread carried across. The root stands level with the ball. **One inside
        /// the balls** (Task 143) is used up by as much as its thread has gone.
        func line(placeCount: Int) -> [CGPoint] {
            let whole: (Double) -> CGPoint
            let root: Double, samples: Int
            if way == .across {
                let start = Polar(turn: from, radius: Self.acrossRadius).cartesian
                let end = Polar(turn: to, radius: Self.acrossRadius).cartesian
                whole = { CGPoint(x: start.x + (end.x - start.x) * $0, y: start.y + (end.y - start.y) * $0) }
                // The ball goes from rim to rim, along a longer line beside it.
                root = 0.5 + (gone - 0.5) / Self.acrossRadius
                samples = 1
            } else if isInsideTheBalls {
                let side: Double = way == .clockwise ? 1 : -1, halfWay = from + side * turnsRound / 2
                if changesPlaces {
                    whole = Self.parabola(
                        from: Polar(turn: from + side * Self.aside, radius: Self.acrossRadius).cartesian,
                        by: Polar(turn: halfWay, radius: Self.bulge).cartesian,
                        to: Polar(turn: to - side * Self.aside, radius: Self.acrossRadius).cartesian
                    )
                } else {
                    // From ball to ring, on the side of the middle they are both on, whichever way
                    // the thread goes: the two do not cross (Task 143 追補1). Both ends are left
                    // off, so that it points straight at its ring.
                    let ball = Polar(turn: from, radius: 1).cartesian
                    let ring = Polar(turn: to, radius: landingRadius).cartesian
                    let out = Polar(turn: halfWay + 0.5, radius: Self.bow).cartesian
                    let bowed = Self.parabola(
                        from: ball, by: CGPoint(x: (ball.x + ring.x) / 2 + out.x, y: (ball.y + ring.y) / 2 + out.y), to: ring
                    )
                    let short = Self.room / hypot(ring.x - ball.x, ring.y - ball.y)
                    whole = { bowed(short + (1 - 2 * short) * $0) }
                }
                root = gone
                samples = 48
            } else {
                // A little short of both places.
                let short = 0.12 / Double(max(placeCount, 1))
                let gap = way == .clockwise ? short : -short
                let start = Polar(turn: from + gap, radius: BraidStandLayout.arrowRadius)
                let end = Polar(turn: to - gap, radius: BraidStandLayout.arrowRadius)
                whole = { BraidStepFrame.slide(from: start, to: end, way: way, share: $0, lift: 0).cartesian }
                let drawn = turnsRound - 2 * short
                root = drawn > 0 ? (turnsRound * gone - short) / drawn : gone
                samples = 48
            }
            let begins = min(max(root, 0), 1)
            let rest = (0...samples).map { Double($0) / Double(samples) }.filter { $0 > begins }
            return ([begins] + rest).map(whole)
        }

        /// The parabola through three points, the second half way along it.
        private static func parabola(from start: CGPoint, by middle: CGPoint, to end: CGPoint) -> (Double) -> CGPoint {
            { share in
                let (a, b, c) = ((1 - share) * (1 - 2 * share), 4 * share * (1 - share), share * (2 * share - 1))
                return CGPoint(
                    x: a * start.x + b * middle.x + c * end.x, y: a * start.y + b * middle.y + c * end.y
                )
            }
        }
    }

    /// **In drawing order**: the threads that stay first, the carried ones last,
    /// so a carried thread and its line lie over the ones it passes. Of threads carried in
    /// turn, each over the one before (Task 127).
    let balls: [Ball]
    /// Whole from the start of the hand; **each used up from its root as its thread goes, and
    /// gone once the thread lands** (Task 141), and the ring where it lands with it (Task 142).
    let arrows: [Arrow]

    /// How far out a carried thread rides at the middle of its slide, so it is
    /// seen to go over the threads it passes.
    static let lift: Double = 0.1

    /// **A hand at a moment**: each thread slides from where it stands before
    /// the hand to where the carry sets it down, then settles to where it stands
    /// after — the book's adjustments (Task 067). **A setting at the end of a
    /// dan** (Task 068) slides every thread it moves the short way to the
    /// starting form, lighting none and lifting none. **A hand fast-forwarded**
    /// (Task 069) lights none and shows no arrow. **Each arrow is as long as the way its
    /// thread has still to go** (Task 141, the author: 「糸束の動きに合わせて…矢印の長さが消費されていく」),
    /// so going back over a hand it grows back to its root as the thread returns.
    static func at(
        _ time: Double, of stations: BraidStepStage.Stations, carried carriedThreads: Set<Int>, reduceMotion: Bool,
        timing: BraidStepTiming = .normal
    ) -> BraidStepFrame {
        let ways = stations.ways
        let carryStart = timing.lead
        let settleStart = carryStart + timing.carry
        let settleEnd = settleStart + timing.settle
        let lights = !stations.isSetting && !stations.isFastForward
        /// How much of its own carry a thread has done, before it is eased: of those carried in
        /// turn each begins as the one before lands.
        func carried(_ thread: Int) -> Double {
            let share = (time - carryStart) / timing.carry
            guard let turn = stations.inTurn.firstIndex(of: thread) else { return share }
            return share * Double(stations.inTurn.count) - Double(turn)
        }

        var balls = [Ball]()
        for thread in stations.before.keys.sorted() {
            guard let before = stations.before[thread], let after = stations.after[thread] else { continue }
            let isCarried = carriedThreads.contains(thread)
            let middle = isCarried ? stations.afterCarrying[thread] ?? after : before
            let point: Polar
            if reduceMotion {
                // Switched, not slid (the reviewer's 2.2 6): the arrow still shows.
                point = carried(thread) < 0.5 ? before : time < settleEnd ? middle : after
            } else if time < carryStart {
                point = before
            } else if time < settleStart {
                let share = isCarried ? eased(carried(thread)) : 0
                point = slide(
                    from: before, to: middle, way: ways[thread], share: share,
                    lift: stations.isSetting ? 0 : Self.lift
                )
            } else if time < settleEnd {
                let share = eased((time - settleStart) / timing.settle)
                point = slide(from: middle, to: after, way: nil, share: share, lift: 0)
            } else {
                point = after
            }
            balls.append(Ball(
                thread: thread, point: point.cartesian,
                isCarried: isCarried && time < settleEnd && lights
            ))
        }
        let turn = { (ball: Ball) in stations.inTurn.firstIndex(of: ball.thread) ?? 0 }
        balls = balls.filter { !$0.isCarried }
            + balls.filter(\.isCarried).sorted { (turn($0), $0.thread) < (turn($1), $1.thread) }
        let arrows = stations.arrows.compactMap { arrow -> Arrow? in
            let share = carried(arrow.thread)
            // Switched with its ball, never part of it.
            if reduceMotion { return share < 0.5 ? arrow : nil }
            guard share < 1 else { return nil }
            var left = arrow
            left.gone = eased(share)
            return left
        }
        return BraidStepFrame(balls: balls, arrows: lights ? arrows : [])
    }

    /// **How far the carries of a hand have gone at a time into it**, from 0 to 1, as
    /// its balls slide: a setting's numbers turn over as its threads are set back
    /// (Task 115), and so do those of a dan's last hand that needs no setting (Task 123
    /// 追補1).
    static func carried(at time: Double, timing: BraidStepTiming, reduceMotion: Bool) -> Double {
        if reduceMotion { return time < timing.lead + timing.carry / 2 ? 0 : 1 }
        return eased((time - timing.lead) / timing.carry)
    }

    /// The angle of a point of the frame, in turns clockwise from the top.
    static func turn(of point: CGPoint) -> Double {
        atan2(point.x, -point.y) / (2 * .pi)
    }

    /// A point by its angle, in turns clockwise from the top, and its distance
    /// from the middle.
    struct Polar: Equatable {
        let turn: Double
        let radius: Double

        var cartesian: CGPoint {
            let angle = 2 * Double.pi * turn
            return CGPoint(x: radius * sin(angle), y: -radius * cos(angle))
        }
    }

    /// Part way from one point to another: round the rim the given way, or the
    /// short way when none is given; straight over the middle for `.across`.
    static func slide(from start: Polar, to end: Polar, way: BraidStepWay?, share: Double, lift: Double) -> Polar {
        guard share > 0 else { return start }
        guard share < 1 else { return end }
        if way == .across {
            let a = start.cartesian, b = end.cartesian
            let x = a.x + (b.x - a.x) * share, y = a.y + (b.y - a.y) * share
            return Polar(turn: atan2(x, -y) / (2 * .pi), radius: (x * x + y * y).squareRoot())
        }
        var forward = (end.turn - start.turn).truncatingRemainder(dividingBy: 1)
        if forward < 0 { forward += 1 }
        let distance: Double
        switch way {
        case .clockwise?: distance = forward
        case .anticlockwise?: distance = forward - 1
        default: distance = forward <= 0.5 ? forward : forward - 1
        }
        return Polar(
            turn: start.turn + distance * share,
            radius: start.radius + (end.radius - start.radius) * share + lift * sin(.pi * share)
        )
    }

    private static func eased(_ share: Double) -> Double {
        let share = min(max(share, 0), 1)
        return share * share * (3 - 2 * share)
    }
}
