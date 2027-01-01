import SwiftUI

/// The stand itself, drawn from one frame.
struct BraidStandDrawing: View {
    let frame: BraidStepFrame
    let stage: BraidStepStage
    let colours: [Int: ThreadColorID]
    /// Which thread each ball is, for its colour.
    let threads: [Int: Int]
    /// The numbers round it at this moment (`BraidStepStage.picture`): with the balls
    /// on a disk, on the faces of a round stand (Task 115).
    let labels: [BraidStepStage.ShownLabel]
    /// The thread picked out, by the place it began at (Task 106): its ball has a
    /// ring of its own and that place's number on it, as on the board the colours
    /// are set out on, and takes both with it as the steps move it.
    var selected: Int?
    /// Whether the others are drawn faint behind it.
    var fadesOthers = true
    /// **Read from beside the stand while braiding** (Task 108): the arrows, the rings and
    /// the numbers grow with the drawing instead of staying as they are in the detail.
    var seenFromAfar = false

    private static let boardRadius: Double = 1.07
    private static let holeRadius: Double = 0.11
    /// How much of the threads not picked out is left.
    private static let faint: Double = 0.35
    /// The least radius of the ball picked out, so that its number can be read: the
    /// balls of sixteen threads on an iPhone are smaller.
    private static let leastNumberedRadius: CGFloat = 8

    var body: some View {
        Canvas { context, size in
            let layout = BraidStandLayout(
                size: size, labels: stage.labels, numbersGoRound: stage.numbersGoRound,
                arrowsReach: stage.arrowsReach, seenFromAfar: seenFromAfar
            ) { text, numberSize in
                context.resolve(Self.number(text, size: numberSize)).measure(in: size)
            }
            let (middle, scale) = (layout.middle, layout.scale)
            let marks = seenFromAfar ? Marks(scale: scale) : Marks()
            let onCanvas = layout.onCanvas
            let ballRadius = stage.geometry.ballRadius * scale

            let board = circle(at: middle, radius: Self.boardRadius * scale)
            context.fill(board, with: .color(Color.brown.opacity(0.24)))
            context.stroke(board, with: .color(Color.brown.opacity(0.55)), lineWidth: 2)

            for label in labels {
                var context = context
                context.opacity = label.opacity
                context.draw(Self.number(label.text, size: layout.numberSize), at: layout.point(of: label))
            }

            if !seenFromAfar { drawArrows(marks: marks, in: &context, onCanvas: onCanvas) }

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

            // Over the threads, which hide where it points.
            if seenFromAfar { drawArrows(marks: marks, in: &context, onCanvas: onCanvas) }

            let hole = circle(at: middle, radius: Self.holeRadius * scale)
            context.fill(hole, with: .color(Color(uiColor: .systemBackground)))
            context.stroke(hole, with: .color(.primary.opacity(0.5)), lineWidth: 2)

            for ball in balls {
                let centre = onCanvas(ball.point)
                let isSelected = isSelected(ball)
                let radius = isSelected ? max(ballRadius, Self.leastNumberedRadius) : ballRadius
                // Closer in round a ball drawn larger than the rest, whose neighbours
                // it would hide.
                let (ring, ringWidth): (CGFloat, CGFloat) = radius > ballRadius ? (2.75, 2) : (4, 3)
                if ball.isCarried {
                    // Outside the selected ball's own ring.
                    context.stroke(
                        circle(at: centre, radius: radius + (isSelected ? ring + ringWidth + 1 : marks.ringGap)),
                        with: .color(.accentColor), lineWidth: marks.ringWidth
                    )
                }
                if isSelected {
                    context.stroke(
                        circle(at: centre, radius: radius + ring), with: .color(.primary), lineWidth: ringWidth
                    )
                }
                let bobbin = circle(at: centre, radius: radius)
                var context = context
                context.opacity = opacity(of: ball)
                context.fill(bobbin, with: .color(colour(of: ball.thread)))
                context.stroke(bobbin, with: .color(.primary.opacity(0.7)), lineWidth: 1.5)
                if isSelected, let selected {
                    context.draw(
                        Text(verbatim: "\(selected)")
                            .font(.system(size: min(radius * 1.1, 16), weight: .bold))
                            .foregroundStyle(threadColour(of: ball.thread)?.numberColor ?? .primary),
                        at: centre
                    )
                }
            }

            // Over the balls, for a thread is often laid where another stands: a line only,
            // so that the one under it is still seen (Task 142).
            for arrow in frame.arrows {
                context.stroke(
                    circle(at: onCanvas(arrow.landing), radius: ballRadius),
                    with: .color(.accentColor), style: marks.landing(radius: ballRadius)
                )
            }
        }
        .aspectRatio(1, contentMode: .fit)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    /// What shows the hand, in points: the ring round a ball carried, the arrow, and the ring
    /// where it is laid.
    private struct Marks {
        var ringGap: CGFloat = 4
        var ringWidth: CGFloat = 3
        var arrowWidth: CGFloat = 2.5
        var arrowHead: CGFloat = 10
        /// How far from the arrow's tip its line ends.
        var lineStopsShort: CGFloat = 0

        init() {}

        /// For a stand of this radius seen from afar, and never less than the others.
        init(scale: CGFloat) {
            ringGap = max(ringGap, scale * 0.035)
            ringWidth = max(ringWidth, scale * 0.032)
            arrowWidth = max(arrowWidth, scale * 0.035)
            arrowHead = max(arrowHead, scale * 0.14)
            lineStopsShort = arrowHead * 0.7
        }

        /// **The dotted ring where a thread is laid** (Task 142): as thick as the arrow, and
        /// thinner round a small ball, which would have too few dots to read as a ring. Round
        /// dots, a whole number of them, so that none is cut where the ring closes.
        func landing(radius: CGFloat) -> StrokeStyle {
            let width = min(arrowWidth, radius * 0.24), round = 2 * .pi * radius
            return StrokeStyle(lineWidth: width, lineCap: .round, dash: [0, round / (round / (width * 2)).rounded()])
        }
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
        selected == nil || !fadesOthers || isSelected(ball) ? 1 : Self.faint
    }

    private func colour(of thread: Int) -> Color {
        threadColour(of: thread)?.swiftUIColor ?? .gray
    }

    private func threadColour(of thread: Int) -> ThreadColor? {
        colours[threads[thread] ?? thread].flatMap(ThreadColorCatalog.color(for:))
    }

    private func circle(at centre: CGPoint, radius: CGFloat) -> Path {
        Path(ellipseIn: CGRect(x: centre.x - radius, y: centre.y - radius, width: 2 * radius, height: 2 * radius))
    }

    private func drawArrows(
        marks: Marks, in context: inout GraphicsContext, onCanvas: (CGPoint) -> CGPoint
    ) {
        guard frame.arrows.contains(where: \.isOver) else {
            for arrow in frame.arrows { drawArrow(arrow, marks: marks, in: &context, onCanvas: onCanvas) }
            return
        }
        // On their own, so that one arrow can break another without breaking the stand.
        context.drawLayer { layer in
            for arrow in frame.arrows { drawArrow(arrow, marks: marks, in: &layer, onCanvas: onCanvas) }
        }
    }

    /// What is left of an arrow (`BraidStepFrame.Arrow.line`), with its head at the end.
    /// **One that crosses over the arrows before it breaks them where they meet** (Task 127),
    /// as the textbook's figures do: only with what is left of it (Task 141).
    private func drawArrow(
        _ arrow: BraidStepFrame.Arrow, marks: Marks, in context: inout GraphicsContext,
        onCanvas: (CGPoint) -> CGPoint
    ) {
        let points = arrow.line(placeCount: stage.geometry.placeCount).map(onCanvas)
        guard points.count >= 2, let root = points.first, let tip = points.last else { return }
        let length = marks.arrowHead, spread: CGFloat = .pi / 7
        // Once its line is used up as far as its head, the head goes too, or it would be left
        // alone (Task 141).
        guard arrow.gone == 0 || hypot(tip.x - root.x, tip.y - root.y) > length * cos(spread) else { return }
        let back = points[points.count - 2]
        let angle = atan2(tip.y - back.y, tip.x - back.x)
        var line = points
        if marks.lineStopsShort > 0 {
            // A thick line ends inside its head, which it would blunt.
            let short = marks.lineStopsShort
            line.removeAll { hypot(tip.x - $0.x, tip.y - $0.y) < short }
            line.append(CGPoint(x: tip.x - short * cos(angle), y: tip.y - short * sin(angle)))
        }
        var path = Path()
        path.addLines(line)
        if arrow.isOver {
            var breaking = context
            breaking.blendMode = .destinationOut
            breaking.stroke(path, with: .color(.black), style: StrokeStyle(lineWidth: marks.arrowWidth * 4, lineCap: .butt))
        }
        context.stroke(path, with: .color(.accentColor), style: StrokeStyle(lineWidth: marks.arrowWidth, lineCap: .round))

        var head = Path()
        head.move(to: tip)
        head.addLine(to: CGPoint(x: tip.x - length * cos(angle - spread), y: tip.y - length * sin(angle - spread)))
        head.addLine(to: CGPoint(x: tip.x - length * cos(angle + spread), y: tip.y - length * sin(angle + spread)))
        head.closeSubpath()
        context.fill(head, with: .color(.accentColor))
    }
}
