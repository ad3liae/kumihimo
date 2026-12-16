import SwiftUI

/// The stand itself, drawn from one frame.
struct BraidStandDrawing: View {
    let frame: BraidStepFrame
    let stage: BraidStepStage
    let colours: [Int: ThreadColorID]
    /// Which thread each ball is, for its colour.
    let threads: [Int: Int]
    /// The thread picked out, by the place it began at (Task 106): the others are
    /// drawn faint, and its ball has a ring of its own.
    var selected: Int?

    private static let boardRadius: Double = 1.07
    private static let holeRadius: Double = 0.11
    /// How much of the threads not picked out is left.
    private static let faint: Double = 0.35

    var body: some View {
        Canvas { context, size in
            let layout = BraidStandLayout(size: size, labels: stage.labels) { text, numberSize in
                context.resolve(Self.number(text, size: numberSize)).measure(in: size)
            }
            let (middle, scale) = (layout.middle, layout.scale)
            let onCanvas = layout.onCanvas
            let ballRadius = stage.geometry.ballRadius * scale

            let board = circle(at: middle, radius: Self.boardRadius * scale)
            context.fill(board, with: .color(Color.brown.opacity(0.24)))
            context.stroke(board, with: .color(Color.brown.opacity(0.55)), lineWidth: 2)

            for (label, point) in zip(stage.labels, layout.labelPoints) {
                context.draw(Self.number(label.text, size: layout.numberSize), at: point)
            }

            for arrow in frame.arrows {
                drawArrow(arrow, in: &context, onCanvas: onCanvas, scale: scale)
            }

            // The thread picked out over all the others.
            let balls = frame.balls.filter { !isSelected($0) } + frame.balls.filter(isSelected)
            let lineWidth = max(2, ballRadius * 0.34)
            for ball in balls {
                // From the ball's edge, so that it does not show through a faint one.
                let centre = onCanvas(ball.point)
                let length = hypot(centre.x - middle.x, centre.y - middle.y)
                guard length > ballRadius else { continue }
                let inside = (ballRadius * ballRadius - lineWidth * lineWidth / 4).squareRoot() / length
                var line = Path()
                line.move(to: CGPoint(
                    x: centre.x + (middle.x - centre.x) * inside, y: centre.y + (middle.y - centre.y) * inside
                ))
                line.addLine(to: middle)
                var context = context
                context.opacity = opacity(of: ball)
                context.stroke(line, with: .color(.primary.opacity(0.42)), lineWidth: lineWidth + 2)
                context.stroke(line, with: .color(colour(of: ball.thread)), lineWidth: lineWidth)
            }

            let hole = circle(at: middle, radius: Self.holeRadius * scale)
            context.fill(hole, with: .color(Color(uiColor: .systemBackground)))
            context.stroke(hole, with: .color(.primary.opacity(0.5)), lineWidth: 2)

            for ball in balls {
                let centre = onCanvas(ball.point)
                let isSelected = isSelected(ball)
                if ball.isCarried {
                    // Outside the selected ball's own ring.
                    context.stroke(
                        circle(at: centre, radius: ballRadius + (isSelected ? 8 : 4)),
                        with: .color(.accentColor), lineWidth: 3
                    )
                }
                if isSelected {
                    context.stroke(
                        circle(at: centre, radius: ballRadius + 4), with: .color(.primary), lineWidth: 3
                    )
                }
                let bobbin = circle(at: centre, radius: ballRadius)
                var context = context
                context.opacity = opacity(of: ball)
                context.fill(bobbin, with: .color(colour(of: ball.thread)))
                context.stroke(bobbin, with: .color(.primary.opacity(0.7)), lineWidth: 1.5)
            }
        }
        .aspectRatio(1, contentMode: .fit)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    /// The numbers are part of the drawing, so they go with its size rather than
    /// the text size; VoiceOver reads the hand instead.
    private static func number(_ text: String, size: CGFloat) -> Text {
        Text(text).font(.system(size: size)).foregroundStyle(.secondary)
    }

    private func isSelected(_ ball: BraidStepFrame.Ball) -> Bool {
        selected != nil && threads[ball.thread] == selected
    }

    private func opacity(of ball: BraidStepFrame.Ball) -> Double {
        selected == nil || isSelected(ball) ? 1 : Self.faint
    }

    private func colour(of thread: Int) -> Color {
        colours[threads[thread] ?? thread].flatMap(ThreadColorCatalog.color(for:))?.swiftUIColor ?? .gray
    }

    private func circle(at centre: CGPoint, radius: CGFloat) -> Path {
        Path(ellipseIn: CGRect(x: centre.x - radius, y: centre.y - radius, width: 2 * radius, height: 2 * radius))
    }

    /// An arc just outside the rim from the place left to the place reached,
    /// the way the thread goes, with its head at the end; straight over the
    /// middle for a thread carried across.
    private func drawArrow(
        _ arrow: BraidStepFrame.Arrow, in context: inout GraphicsContext,
        onCanvas: (CGPoint) -> CGPoint, scale: CGFloat
    ) {
        let from = arrow.from, to = arrow.to
        var points = [CGPoint]()
        if arrow.way == .across {
            let start = BraidStepFrame.Polar(turn: from, radius: 0.8).cartesian
            let end = BraidStepFrame.Polar(turn: to, radius: 0.8).cartesian
            points = [onCanvas(start), onCanvas(end)]
        } else {
            // A little short of both places, so two arrows that meet — a hand of
            // two carried half way round each — still read as two.
            let gap = 0.12 / Double(max(stage.geometry.placeCount, 1)) * (arrow.way == .clockwise ? 1 : -1)
            let startPolar = BraidStepFrame.Polar(turn: from + gap, radius: BraidStandLayout.arrowRadius)
            let endPolar = BraidStepFrame.Polar(turn: to - gap, radius: BraidStandLayout.arrowRadius)
            let samples = 48
            for index in 0...samples {
                let share = Double(index) / Double(samples)
                let polar = BraidStepFrame.slide(
                    from: startPolar, to: endPolar, way: arrow.way, share: share, lift: 0
                )
                points.append(onCanvas(polar.cartesian))
            }
        }
        guard points.count >= 2, let tip = points.last else { return }
        var path = Path()
        path.addLines(points)
        context.stroke(path, with: .color(.accentColor), style: StrokeStyle(lineWidth: 2.5, lineCap: .round))

        let back = points[points.count - 2]
        let angle = atan2(tip.y - back.y, tip.x - back.x)
        let length: CGFloat = 10, spread: CGFloat = .pi / 7
        var head = Path()
        head.move(to: tip)
        head.addLine(to: CGPoint(x: tip.x - length * cos(angle - spread), y: tip.y - length * sin(angle - spread)))
        head.addLine(to: CGPoint(x: tip.x - length * cos(angle + spread), y: tip.y - length * sin(angle + spread)))
        head.closeSubpath()
        context.fill(head, with: .color(.accentColor))
    }
}
