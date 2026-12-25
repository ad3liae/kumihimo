import CoreGraphics
import Foundation

/// **Where the stand falls in the room it is drawn in**: its middle, how big it
/// is, and the numbers round it. The drawing, the finger and VoiceOver all read it
/// here (Task 106).
struct BraidStandLayout {
    /// The drawing's reach in units of the rim's radius: the numbers stand
    /// outside the arrows, which stand outside the rim.
    private static let reach: Double = 1.44
    static let arrowRadius: Double = 1.17
    /// How much further out an arrow ends that goes on past where another begins (Task 128):
    /// room for its head beside the other's line.
    static let arrowLane: Double = 0.12
    private static let numberRadius: Double = 1.34
    /// Between the arrows and the nearest edge of a number.
    private static let numberGap: Double = 0.05
    /// How far from a ball's middle a finger still means it: a button's least
    /// size is twice this.
    static let touchRadius: CGFloat = 22

    let middle: CGPoint
    let scale: CGFloat
    let numberSize: CGFloat
    /// How big each number is, by its text.
    private let numberSizes: [String: CGSize]
    private let arrowsReach: Double

    /// `measure` says how big a label is at a text size. **The numbers grow with the
    /// stand, up to 15 points**, or without end on one seen from afar (Task 108).
    /// `numbersGoRound`: the numbers go round with the balls (Task 115), and so are
    /// given room at any angle, not only at their places. `arrowsReach`: how far out the
    /// arrows go, which the numbers stand outside (Task 128).
    init(
        size: CGSize, labels: [BraidStepStage.Label], numbersGoRound: Bool = false,
        arrowsReach: Double = Self.arrowRadius, seenFromAfar: Bool = false,
        measure: (String, CGFloat) -> CGSize
    ) {
        let half = min(size.width, size.height) / 2
        let numberSize = min(max(half / Self.reach * 0.16, 9), seenFromAfar ? .infinity : 15)
        let numberSizes = Dictionary(
            labels.map { ($0.text, measure($0.text, numberSize)) }, uniquingKeysWith: { first, _ in first }
        )
        // How far each number reaches from its middle, out from the stand:
        // 「2面」 at the side reaches further than 「2」. One that goes round may
        // stand at any angle, where its corner reaches furthest.
        let extents = labels.map { label in
            let measured = numberSizes[label.text] ?? .zero
            return numbersGoRound
                ? hypot(measured.width, measured.height) / 2 : Self.extent(of: measured, at: label.turn)
        }
        // The stand drawn a little smaller when a number would not fit outside
        // the arrows otherwise.
        let scale = extents.reduce(half / Self.reach) {
            min($0, (half - 2 * $1) / (arrowsReach + Self.numberGap))
        }
        self.numberSize = numberSize
        self.numberSizes = numberSizes
        self.arrowsReach = arrowsReach
        self.scale = scale
        middle = CGPoint(x: size.width / 2, y: size.height / 2)
    }

    /// **Where the middle of a number goes**: out from the arrows at its angle, by as
    /// much as it reaches there.
    func point(of label: BraidStepStage.ShownLabel) -> CGPoint {
        let extent = Self.extent(of: numberSizes[label.text] ?? .zero, at: label.turn)
        let radius = max(Self.numberRadius, arrowsReach + Self.numberGap + extent / scale)
        return onCanvas(BraidStepFrame.Polar(turn: label.turn, radius: radius).cartesian)
    }

    private static func extent(of size: CGSize, at turn: Double) -> CGFloat {
        let angle = 2 * Double.pi * turn
        return size.width / 2 * abs(sin(angle)) + size.height / 2 * abs(cos(angle))
    }

    func onCanvas(_ point: CGPoint) -> CGPoint {
        CGPoint(x: middle.x + point.x * scale, y: middle.y + point.y * scale)
    }

    /// The thread a finger means, by the place it began at: the one in the nearest
    /// ball **now**, wherever the steps have taken it. `threads` says which thread
    /// each ball is.
    func place(at location: CGPoint, of balls: [BraidStepFrame.Ball], threads: [Int: Int]) -> Int? {
        ball(at: location, of: balls).flatMap { threads[$0.thread] }
    }

    /// The ball nearest a finger, if one is near enough.
    private func ball(at location: CGPoint, of balls: [BraidStepFrame.Ball]) -> BraidStepFrame.Ball? {
        func distance(to ball: BraidStepFrame.Ball) -> CGFloat {
            let point = onCanvas(ball.point)
            return hypot(point.x - location.x, point.y - location.y)
        }
        return balls
            .min { distance(to: $0) < distance(to: $1) }
            .flatMap { distance(to: $0) <= Self.touchRadius ? $0 : nil }
    }
}
