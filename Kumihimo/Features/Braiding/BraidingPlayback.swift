import Foundation

/// **Where the braiding is and what moves it on** (Task 108). What counts is `step`, the
/// step to be worked now; the slide of the one just done, or just taken back, is only how
/// it is shown.
///
/// **A tap is always one step**, unlike the detail's button, which cuts a hand short when
/// it is pressed again: a tap during a slide ends it and slides the next, so that taps
/// never queue. Only a hand taken back while it slides turns round where it is.
struct BraidingPlayback: Equatable {
    /// Which part of the screen was tapped: a strip down its left side, or the rest.
    enum Side: Equatable {
        case back, forward

        /// The strip's share of the width.
        static let backShare = 0.25

        init(x: Double, width: Double) {
            self = x < width * Self.backShare ? .back : .forward
        }
    }

    /// How long each step of a round takes to slide, in seconds.
    let durations: [Double]
    /// The steps done since the braid was begun, and so the step to be worked now.
    private(set) var step: Int
    private(set) var pace = BraidingPace.byTaps
    /// When the step before began to slide on, or this one back; `nil` once it has.
    private(set) var slidingSince: Date?
    /// How far into this step it slides back from; `nil` while it slides on.
    private var backFrom: Double?
    /// When the clock takes the next step; `nil` by taps, and while paused.
    private(set) var due: Date?

    init(durations: [Double], step: Int = 0) {
        self.durations = durations.isEmpty ? [BraidStepTiming.normal.hand] : durations
        self.step = max(0, step)
    }

    /// Waiting for a tap to go on by the clock.
    var isPaused: Bool { pace.seconds != nil && due == nil }

    /// The step drawn, and the time into it: the one before while it slides on, or this one
    /// while it slides back; then this one, to be worked, standing at its start.
    func position(at date: Date) -> BraidStepPlayback.Position {
        guard let slidingSince, !hasSlid(at: date) else { return .init(hand: step, time: 0) }
        let elapsed = max(0, date.timeIntervalSince(slidingSince))
        if let backFrom { return .init(hand: step, time: backFrom - elapsed, isGoingBack: true) }
        return .init(hand: step - 1, time: elapsed)
    }

    /// True once a slide is over: time to `settle`.
    func hasSlid(at date: Date) -> Bool {
        guard let slidingSince else { return false }
        return date.timeIntervalSince(slidingSince) >= backFrom ?? duration(of: step - 1)
    }

    mutating func settle(at date: Date) {
        if hasSlid(at: date) { slidingSince = nil }
    }

    /// **Right is on, left is back.** By the clock, right pauses it and starts it again.
    mutating func tap(_ side: Side, at date: Date) {
        switch side {
        case .back: back(at: date)
        case .forward where pace.seconds == nil: forward(at: date)
        case .forward: due == nil ? startClock(at: date) : pause()
        }
    }

    mutating func forward(at date: Date) {
        step += 1
        slidingSince = date
        backFrom = nil
        if due != nil { startClock(at: date) }
    }

    /// To the start of the step before, **sliding back over it** as it slid on (追補1). The
    /// clock, if it goes, gives that step its whole time again. Nothing before the first.
    mutating func back(at date: Date) {
        guard step > 0 else { return }
        let now = position(at: date)
        step -= 1
        let whole = BraidStepPlayback.timeToGoBackFrom(duration: duration(of: step))
        backFrom = now.hand == step ? min(now.time, whole) : whole
        slidingSince = date
        if due != nil { startClock(at: date) }
    }

    /// Takes the step the clock has come to. **One, however late**: time spent away from
    /// the screen is not braided through.
    mutating func stepIfDue(at date: Date) {
        guard let due, date >= due else { return }
        forward(at: date)
    }

    /// A pace chosen while braiding: by the clock, it starts.
    mutating func choose(_ pace: BraidingPace, at date: Date) {
        self.pace = pace
        startClock(at: date)
    }

    /// The pace of the last time, waiting for a tap.
    mutating func open(at pace: BraidingPace) {
        self.pace = pace
        pause()
    }

    mutating func pause() { due = nil }

    mutating func startAgain() {
        step = 0
        slidingSince = nil
        pause()
    }

    private func duration(of step: Int) -> Double { durations[max(0, step) % durations.count] }

    private mutating func startClock(at date: Date) {
        due = pace.seconds.map(date.addingTimeInterval)
    }
}
