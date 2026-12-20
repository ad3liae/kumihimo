import SwiftUI

struct KumihimoBoardView: View {
    let assignments: [ThreadAssignment]
    /// The threads of the colour pointed out in the list under the stand (Task 119; until
    /// Task 116 the one picked out on the solid): their balls have a ring, and the others
    /// are drawn faint behind them unless they are not to be.
    var selected: Set<Int> = []
    var fadesOthers = true
    let selectPosition: (Int) -> Void

    /// How much of the threads not picked out is left: as on the stand of the steps.
    private static let faint: Double = 0.35

    var body: some View {
        GeometryReader { geometry in
            let size = min(geometry.size.width, geometry.size.height)
            let center = CGPoint(x: geometry.size.width / 2, y: geometry.size.height / 2)
            let boardRadius = size * 0.39
            let threadRadius = size * 0.37

            ZStack {
                Circle()
                    .fill(Color.brown.opacity(0.24))
                    .overlay {
                        Circle().stroke(Color.brown.opacity(0.55), lineWidth: 2)
                    }
                    .frame(width: boardRadius * 2, height: boardRadius * 2)

                Canvas { context, _ in
                    // The threads picked out over all the others.
                    for assignment in assignments.filter({ !selected.contains($0.position) })
                        + assignments.filter({ selected.contains($0.position) }) {
                        var context = context
                        context.opacity = opacity(of: assignment.position)
                        // From the ball's edge, so that it does not show through a faint one.
                        let edge = point(
                            position: assignment.position,
                            count: assignments.count,
                            radius: threadRadius - ThreadBall.diameter / 2,
                            center: center
                        )
                        var path = Path()
                        path.move(to: edge)
                        path.addLine(to: center)
                        context.stroke(path, with: .color(.primary.opacity(0.42)), lineWidth: 6)
                        context.stroke(
                            path,
                            with: .color(color(for: assignment.colorID).swiftUIColor),
                            lineWidth: 4
                        )
                    }
                }
                .accessibilityHidden(true)

                Circle()
                    .fill(.background)
                    .frame(width: size * 0.13, height: size * 0.13)
                    .overlay {
                        Circle().stroke(.primary.opacity(0.5), lineWidth: 2)
                    }
                    .accessibilityHidden(true)

                ForEach(assignments) { assignment in
                    let endpoint = point(
                        position: assignment.position,
                        count: assignments.count,
                        radius: threadRadius,
                        center: center
                    )
                    Button {
                        selectPosition(assignment.position)
                    } label: {
                        ZStack {
                            ThreadBall(color: color(for: assignment.colorID))
                            Text("\(assignment.position)")
                                .font(.system(size: 12, weight: .bold))
                                .foregroundStyle(color(for: assignment.colorID).numberColor)
                        }
                        .opacity(opacity(of: assignment.position))
                        .threadBallRing(selected.contains(assignment.position))
                        .frame(width: 44, height: 44)
                        .contentShape(.circle)
                    }
                    .buttonStyle(.plain)
                    .position(endpoint)
                    .accessibilityLabel(
                        ProjectEditorStrings.threadAccessibilityLabel(
                            position: assignment.position,
                            colorName: ProjectEditorStrings.threadColorAccessibilityLabel(
                                color(for: assignment.colorID)
                            )
                        )
                    )
                    .accessibilityHint(ProjectEditorStrings.threadAccessibilityHint)
                    .accessibilityAddTraits(selected.contains(assignment.position) ? .isSelected : [])
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .aspectRatio(1, contentMode: .fit)
        .accessibilityElement(children: .contain)
        .accessibilityLabel(ProjectEditorStrings.boardAccessibilityLabel)
    }

    private func opacity(of position: Int) -> Double {
        selected.isEmpty || selected.contains(position) || !fadesOthers ? 1 : Self.faint
    }

    private func point(
        position: Int,
        count: Int,
        radius: CGFloat,
        center: CGPoint
    ) -> CGPoint {
        guard count > 0 else { return center }
        let angle = -CGFloat.pi / 2
            + (2 * CGFloat.pi * CGFloat(position - 1) / CGFloat(count))
        return CGPoint(
            x: center.x + cos(angle) * radius,
            y: center.y + sin(angle) * radius
        )
    }

    private func color(for id: ThreadColorID) -> ThreadColor {
        ThreadColorCatalog.color(for: id) ?? ThreadColorCatalog.defaultColor
    }
}

/// A ball of the stand without its number: **the stand's and the list of colours' one
/// drawing of it** (Task 119).
struct ThreadBall: View {
    let color: ThreadColor

    static let diameter: CGFloat = 24

    var body: some View {
        Circle()
            .fill(color.swiftUIColor)
            .frame(width: Self.diameter, height: Self.diameter)
            .overlay {
                Circle().stroke(.primary.opacity(0.7), lineWidth: 1.5)
            }
    }
}

extension View {
    /// The ring round a ball picked out.
    func threadBallRing(_ isShown: Bool) -> some View {
        overlay {
            if isShown {
                Circle().stroke(.primary, lineWidth: 3).padding(-5)
            }
        }
    }
}
