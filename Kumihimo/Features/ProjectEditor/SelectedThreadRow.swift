import SwiftUI

/// **The thread picked out on the solid or the stand, in words**, and the button
/// that opens the colours for it (Task 106): 「組みはじめ 場所7の糸（511 紫）」「色を変える」.
/// With none picked out it says how to pick one, in the same room, so that
/// picking a thread moves nothing under it.
///
/// **A band over the foot of the solid** (Task 115, the author: 「この位置では組台上の糸を
/// タップしてしまう」): the braid stands in the middle third of it, so the band hides
/// none of it. A touch on the band is the band's — the button, or nothing —; anywhere
/// else on the solid it is the solid's, to turn it, zoom it or pick a thread. Its text
/// stops at the largest size short of the accessibility sizes, which would stand it over
/// the braid.
///
/// **Choosing a colour does not close the colours**, so that several can be tried
/// against the braid: on an iPhone they take the lower half and leave the solid in
/// sight, undimmed and still to be tapped; where there is width they hang from the
/// band.
struct SelectedThreadRow: View {
    /// The place on the stand and the colour there, or `nil` for none.
    let assignment: ThreadAssignment?
    /// Colours the thread at a place of the stand.
    let setColor: (ThreadColorID, Int) -> Void

    /// Whether the colours are open: the braid is shown in all its colours then.
    @Binding var showsColors: Bool

    var body: some View {
        HStack(spacing: 10) {
            if let assignment {
                let color = ThreadColorCatalog.color(for: assignment.colorID)
                HStack(spacing: 10) {
                    Circle()
                        .fill(color?.swiftUIColor ?? .gray)
                        .overlay { Circle().stroke(.primary.opacity(0.7), lineWidth: 1.5) }
                        .frame(width: 22, height: 22)
                        .accessibilityHidden(true)
                    // On one line where it fits; else broken before the colour.
                    ViewThatFits(in: .horizontal) {
                        Text(BraidStepsStrings.thread(begunAt: assignment.position, color: color))
                        Text(BraidStepsStrings.threadInLines(begunAt: assignment.position, color: color)
                            .joined(separator: "\n"))
                    }
                    .font(.subheadline.weight(.semibold))
                    .fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.selectedThread)
                }
                Button(ProjectEditorStrings.changeThreadColor) { showsColors = true }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.small)
                    .fixedSize()
                    .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.changeThreadColor)
            } else {
                Text(ProjectEditorStrings.selectThreadHint)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity)
                    .multilineTextAlignment(.center)
            }
        }
        .frame(minHeight: Self.minimumHeight)
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
        .background(.regularMaterial, in: .rect(cornerRadius: Self.cornerRadius))
        .contentShape(.rect(cornerRadius: Self.cornerRadius))
        .dynamicTypeSize(...DynamicTypeSize.xxxLarge)
        .padding(Self.margin)
        // From the band, outside the stop on the text size: the colours take any.
        .popover(isPresented: $showsColors) {
            if let assignment { colors(for: assignment) }
        }
        // Let go of with the colours open, they close, and stay closed when the
        // next thread is picked out.
        .onChange(of: assignment == nil) { _, isNone in
            if isNone { showsColors = false }
        }
    }

    private func colors(for assignment: ThreadAssignment) -> some View {
        ThreadColorSelectionView(
            position: assignment.position,
            selectedColorID: assignment.colorID,
            selectColor: { setColor($0, assignment.position) },
            close: { showsColors = false }
        )
        .frame(idealWidth: 420, idealHeight: 420)
        .presentationDetents([.medium, .large])
        .presentationBackgroundInteraction(.enabled(upThrough: .medium))
        .presentationCompactAdaptation(.sheet)
    }

    /// Two lines of the words.
    static let minimumHeight: CGFloat = 40
    private static let cornerRadius: CGFloat = 12
    /// Between the band and the edges of the solid.
    private static let margin: CGFloat = 8
}
