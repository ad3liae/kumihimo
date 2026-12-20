import SwiftUI

/// A braid shown solid, to be turned and pinched. **One view for every braid**:
/// the shape is looked up by the recipe, and a recipe the app has no shape for
/// says so instead.
struct BraidSolidPreview: View {
    let recipe: BraidRecipe
    let assignments: [ThreadAssignment]
    @ObservedObject var controller: BraidViewerController
    /// The places on the stand of the threads picked out, if any are (Task 106; those
    /// of one colour since Task 119).
    var selected: Set<Int> = []
    /// **Not while another screen's solid is up** (Task 120): only one `ARView` is drawn at a
    /// time, and one left under the next screen would keep that one's empty. A picture of it
    /// takes its place (the author, 2026-12-20), and the controller keeps how it was held.
    var isDrawn = true
    /// Called with the thread tapped, or `nil` for a tap beside the braid.
    var select: ((Int?) -> Void)?
    /// **Laid over the foot of the canvas, inside it** (Task 115): the thread picked out,
    /// or how to pick one. A touch on it is its own; the rest of the canvas is the braid's.
    var foot: AnyView?

    static let minimumCanvasHeight: CGFloat = 160

    /// **Only the braid.** Whatever holds it brings the title, the way out and the
    /// notes (Task 058), and the canvas takes the whole of the part it is given.
    var body: some View {
        if let section = BraidSilkLibrary.section(for: recipe) {
            canvas(section)
        } else {
            BraidNothingDrawsItView(text: ProjectEditorStrings.nothingDrawsThisBraid)
        }
    }

    private func canvas(_ section: BraidSilkSection) -> some View {
        GeometryReader { geometry in
            ZStack {
                BraidSolidRealityView(
                    section: section,
                    assignments: assignments,
                    controller: controller,
                    viewportSize: geometry.size,
                    selected: selected,
                    isDrawn: isDrawn,
                    select: select
                )
                if controller.didFailToRender {
                    ContentUnavailableView(
                        ProjectEditorStrings.simulationFailedTitle,
                        systemImage: "exclamationmark.triangle",
                        description: Text(ProjectEditorStrings.simulationFailedMessage)
                    )
                }
            }
        }
        .frame(minHeight: Self.minimumCanvasHeight)
        .clipShape(Self.shape)
        .accessibilityLabel(ProjectEditorStrings.surfaceAccessibilityLabel(recipe.name))
        .accessibilityHint(ProjectEditorStrings.solidAccessibilityHint)
        .accessibilityValue(
            controller.didRender
                ? ProjectEditorStrings.solidRenderComplete
                : ProjectEditorStrings.solidRenderPending
        )
        .accessibilityIdentifier("\(recipe.id)-3d-surface")
        .braidViewerAccessibilityActions(controller)
        .overlay(alignment: .bottom) { foot }
        .padding(.horizontal)
        .padding(.bottom)
    }

    private static let shape = RoundedRectangle(cornerRadius: 18)
}

/// The empty space where a braid would be drawn if the app had its shape.
struct BraidNothingDrawsItView: View {
    let text: String

    var body: some View {
        VStack(spacing: 8) {
            Image(systemName: "square.dashed")
                .font(.largeTitle)
                .foregroundStyle(.secondary)
            Text(text)
                .font(.footnote)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .accessibilityElement(children: .combine)
    }
}
