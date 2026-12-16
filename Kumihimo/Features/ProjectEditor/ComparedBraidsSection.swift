import SwiftUI

/// 「この配色でほかの組み方と比べる」 (Task 107): the project's colours on every braid of
/// its stand and thread count, **shut until it is asked for**, and the ways to another
/// choice — one of those, none, or any braid there is.
struct ComparedBraidsSection: View {
    @Bindable var store: ProjectEditorStore
    let showDetail: (BraidPreset) -> Void

    @State private var isOpen = false

    var body: some View {
        DisclosureGroup(isExpanded: $isOpen) {
            VStack(alignment: .leading, spacing: 12) {
                if store.availableBraidPresets.count == 1 {
                    Text(ProjectEditorStrings.onlyBraid(
                        facts: BraidChooserStrings.facts(
                            threadCount: store.draft.threadCount, standKind: store.draft.standKind
                        )
                    ))
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                }
                ProjectBraidResults(store: store, showDetail: showDetail)
                NoBraidCard(isSelected: store.draft.hasNoBraid) { store.selectBraidPreset(nil) }
                ChangeBraidButton(store: store)
            }
            .padding(.top, 12)
        } label: {
            Text(ProjectEditorStrings.compareSection)
                .font(.headline)
                .multilineTextAlignment(.leading)
                .accessibilityAddTraits(.isHeader)
        }
        .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.compareSection)
    }
}

/// The results for the project as it is now.
struct ProjectBraidResults: View {
    let store: ProjectEditorStore
    let showDetail: (BraidPreset) -> Void

    var body: some View {
        SimulationResultsBoundaryView(
            state: store.simulationResultsState,
            standKind: store.draft.standKind,
            threadCount: store.draft.threadCount,
            assignments: store.draft.threadAssignments,
            presets: store.availableBraidPresets,
            selectedPresetID: store.draft.selectedBraidPresetID,
            selectPreset: store.selectBraidPreset,
            showDetail: showDetail
        )
    }
}

/// Opens the list of every braid, those of other stands and thread counts too.
struct ChangeBraidButton: View {
    let store: ProjectEditorStore

    @State private var showsBraids = false

    var body: some View {
        Button(ProjectEditorStrings.chooseFromAllBraids, systemImage: "square.grid.2x2") {
            showsBraids = true
        }
        .buttonStyle(.bordered)
        .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.chooseFromAllBraids)
        .sheet(isPresented: $showsBraids) {
            BraidChangeSheet(store: store)
                .braidDetailSheetSizing()
        }
    }
}
