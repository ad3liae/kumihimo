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
    private static let numberRadius: Double = 1.34
    /// Between the arrows and the nearest edge of a number.
    private static let numberGap: Double = 0.05
    /// How far from a ball's middle a finger still means it: a button's least
    /// size is twice this.
    static let touchRadius: CGFloat = 22

    let middle: CGPoint
    let scale: CGFloat
    let numberSize: CGFloat
    /// Where the middle of each label goes.
    let labelPoints: [CGPoint]

    /// `measure` says how big a label is at a text size. **The numbers grow with the
    /// stand, up to 15 points**, or without end on one seen from afar (Task 108).
    init(
        size: CGSize, labels: [BraidStepStage.Label], seenFromAfar: Bool = false,
        measure: (String, CGFloat) -> CGSize
    ) {
        let half = min(size.width, size.height) / 2
        let numberSize = min(max(half / Self.reach * 0.16, 9), seenFromAfar ? .infinity : 15)
        // How far each number reaches from its middle, out from the stand:
        // 「2面」 at the side reaches further than 「2」.
        let extents = labels.map { label in
            let measured = measure(label.text, numberSize)
            let angle = 2 * Double.pi * label.turn
            return measured.width / 2 * abs(sin(angle)) + measured.height / 2 * abs(cos(angle))
        }
        // The stand drawn a little smaller when a number would not fit outside
        // the arrows otherwise.
        let scale = extents.reduce(half / Self.reach) {
            min($0, (half - 2 * $1) / (Self.arrowRadius + Self.numberGap))
        }
        let middle = CGPoint(x: size.width / 2, y: size.height / 2)
        self.numberSize = numberSize
        self.scale = scale
        self.middle = middle
        labelPoints = zip(labels, extents).map { label, extent in
            let radius = max(Self.numberRadius, Self.arrowRadius + Self.numberGap + extent / scale)
            let point = BraidStepFrame.Polar(turn: label.turn, radius: radius).cartesian
            return CGPoint(x: middle.x + point.x * scale, y: middle.y + point.y * scale)
        }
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
