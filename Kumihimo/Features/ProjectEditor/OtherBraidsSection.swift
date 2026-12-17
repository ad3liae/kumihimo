import SwiftUI

/// 「この配色のほかの組み方」 (Task 116): **every other braid there is, laid out from the
/// start**, to find the colours and the pattern by (the author: 「他の配色をタップで開くので
/// はなく、最初からもう他の組み方もサムネイルが羅列されている方が良い」).
///
/// - A braid of the same stand and thread count is drawn in the project's colours, and
///   changes with them; one of another in its recipe's own, which the project's cannot be
///   set on. Every card says its threads and stand.
/// - **A card tapped is the braid the project is of**: the solid and the stand above become
///   it. The colours stay with one of the same stand and thread count; another asks first,
///   and brings its own.
/// - The cards keep the order of the list of braids (Task 107) whichever is chosen, so the
///   braid left comes in where it stands in that list, and the scroll stays where it was.
///
/// Choosing no braid is a card after them, as it was in the comparison it replaces.
struct OtherBraidsSection: View {
    @Bindable var store: ProjectEditorStore
    /// Beside the solid, in a column as narrow as an iPhone.
    var inAColumn = false

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            VStack(alignment: .leading, spacing: 2) {
                Text(ProjectEditorStrings.otherBraidsSection)
                    .font(.headline)
                    .accessibilityAddTraits(.isHeader)
                Text(ProjectEditorStrings.otherBraidsNote)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
            if store.simulationResultsState == .available {
                BraidChoiceGrid(presets: store.otherBraids, inAColumn: inAColumn) { preset in
                    Button {
                        store.requestBraid(preset)
                    } label: {
                        BraidChoiceCard(
                            preset: preset, assignments: store.colouring(toDraw: preset),
                            isOnGroupedBackground: false
                        )
                    }
                    .buttonStyle(.plain)
                    .accessibilityHint(ProjectEditorStrings.otherBraidHint)
                    .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.otherBraid(preset.id))
                }
            } else {
                SimulationUnavailableView(state: store.simulationResultsState)
            }
            NoBraidCard(isSelected: store.draft.hasNoBraid) { store.selectBraidPreset(nil) }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .accessibilityElement(children: .contain)
        .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.otherBraids)
        .braidChangeConfirmation(store)
    }
}
