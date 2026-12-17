import SwiftUI

/// **The stand's balls to touch** (Task 106), laid over the drawing: a tap picks
/// the thread of the ball nearest the finger, and a tap with none near lets go of
/// it. The balls stand closer together than a fingertip, so the nearest is asked
/// for rather than each being a button of its own.
///
/// **For VoiceOver each ball is a button**, read by the place its thread began at
/// and its colour. Activating the one picked out lets go of it, there being no
/// empty place to tap.
struct BraidStandBalls: View {
    let frame: BraidStepFrame
    let labels: [BraidStepStage.Label]
    /// Whether they go round with the balls, which gives them room (Task 115).
    let numbersGoRound: Bool
    /// Which thread each ball is.
    let threads: [Int: Int]
    let colours: [Int: ThreadColorID]
    let selected: Int?
    let select: (Int?) -> Void

    var body: some View {
        GeometryReader { geometry in
            let layout = BraidStandLayout(
                size: geometry.size, labels: labels, numbersGoRound: numbersGoRound
            ) { text, size in
                (text as NSString).size(withAttributes: [.font: UIFont.systemFont(ofSize: size)])
            }
            ZStack {
                Color.clear
                    .contentShape(.rect)
                    .onTapGesture { location in
                        select(layout.place(at: location, of: frame.balls, threads: threads))
                    }
                    .accessibilityHidden(true)
                ForEach(balls, id: \.place) { ball in
                    Color.clear
                        .frame(width: 2 * BraidStandLayout.touchRadius, height: 2 * BraidStandLayout.touchRadius)
                        .position(layout.onCanvas(ball.point))
                        .allowsHitTesting(false)
                        .accessibilityElement()
                        .accessibilityLabel(label(of: ball.place))
                        .accessibilityHint(BraidStepsStrings.ballAccessibilityHint)
                        .accessibilityAddTraits(ball.place == selected ? [.isButton, .isSelected] : .isButton)
                        .accessibilityAction { select(ball.place == selected ? nil : ball.place) }
                }
            }
        }
    }

    /// In the order of the places their threads began at, whatever the order drawn.
    private var balls: [(place: Int, point: CGPoint)] {
        frame.balls
            .compactMap { ball in threads[ball.thread].map { (place: $0, point: ball.point) } }
            .sorted { $0.place < $1.place }
    }

    private func label(of place: Int) -> String {
        BraidStepsStrings.thread(
            begunAt: place, color: colours[place].flatMap(ThreadColorCatalog.color(for:))
        )
    }
}
