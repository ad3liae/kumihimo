import SwiftUI

/// 「この配色のほかの組み方」 (Task 116): **the other braids of the project's stand and
/// thread count, laid out from the start in its colours**, to find the colours and the
/// pattern by (the author: 「他の配色をタップで開くのではなく、最初からもう他の組み方も
/// サムネイルが羅列されている方が良い」).
///
/// - **Only those that can be braided with nothing changed** (the author, 2026-12-18:
///   「台も糸の本数も変更なしで組めるものを列挙するのが良い」). Until then every braid was
///   here, one of another stand or thread count in its recipe's own colours, which say
///   nothing of the project's.
/// - **A card tapped is the braid the project is of**, at once, and the colours stay: the
///   solid and the stand above become it.
/// - The cards keep the order of the list of braids (Task 107) whichever is chosen, so the
///   braid left comes in where it stands in that list, and the scroll stays where it was.
///
/// **Not shown at all where there is no other**, as for the one braid of four threads: the
/// editor leaves it out. Another stand or thread count is a new project's, from the list
/// one starts from, a step back (both the author, 2026-12-18).
struct OtherBraidsSection: View {
    let store: ProjectEditorStore
    /// Beside the solid, in a column as narrow as an iPhone.
    var inAColumn = false

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(ProjectEditorStrings.otherBraidsSection)
                .font(.headline)
                .accessibilityAddTraits(.isHeader)
            if store.simulationResultsState == .available {
                BraidChoiceGrid(presets: store.otherBraids, inAColumn: inAColumn) { preset in
                    Button {
                        store.selectBraidPreset(preset.id)
                    } label: {
                        BraidChoiceCard(
                            preset: preset, assignments: store.draft.threadAssignments,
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
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .accessibilityElement(children: .contain)
        .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.otherBraids)
    }
}
