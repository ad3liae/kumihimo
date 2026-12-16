import SwiftUI

/// **The thread picked out on the solid or the stand, in words**, and the button
/// that opens the colours for it (Task 106): 「場所7の糸（503 マスタード）」「色を変える」.
/// With none picked out it says how to pick one, in the same room, so that
/// picking a thread moves nothing under it.
///
/// **Choosing a colour does not close the colours**, so that several can be tried
/// against the braid: on an iPhone they take the lower half and leave the solid in
/// sight, undimmed and still to be tapped; where there is width they hang from the
/// button.
struct SelectedThreadRow: View {
    /// The place on the stand and the colour there, or `nil` for none.
    let assignment: ThreadAssignment?
    /// Colours the thread at a place of the stand.
    let setColor: (ThreadColorID, Int) -> Void

    @State private var showsColors = false
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    var body: some View {
        // Beside each other where there is room; large text puts the button under.
        let layout = dynamicTypeSize.isAccessibilitySize
            ? AnyLayout(VStackLayout(spacing: 8)) : AnyLayout(HStackLayout(spacing: 10))
        layout {
            if let assignment {
                let color = ThreadColorCatalog.color(for: assignment.colorID)
                HStack(spacing: 10) {
                    Circle()
                        .fill(color?.swiftUIColor ?? .gray)
                        .overlay { Circle().stroke(.primary.opacity(0.7), lineWidth: 1.5) }
                        .frame(width: 22, height: 22)
                        .accessibilityHidden(true)
                    Text(BraidStepsStrings.thread(atPlace: assignment.position, color: color))
                        .font(.subheadline.weight(.semibold))
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.selectedThread)
                }
                Button(ProjectEditorStrings.changeThreadColor) { showsColors = true }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.small)
                    .fixedSize()
                    .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.changeThreadColor)
                    .popover(isPresented: $showsColors) { colors(for: assignment) }
            } else {
                Text(ProjectEditorStrings.selectThreadHint)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity)
                    .multilineTextAlignment(.center)
            }
        }
        .frame(minHeight: Self.minimumHeight)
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
            cancel: { showsColors = false },
            cancelTitle: ProjectEditorStrings.dismiss
        )
        .frame(idealWidth: 420, idealHeight: 420)
        .presentationDetents([.medium, .large])
        .presentationBackgroundInteraction(.enabled(upThrough: .medium))
        .presentationCompactAdaptation(.sheet)
    }

    static let minimumHeight: CGFloat = 34
}
