import SwiftUI

/// The results for the project as it is now, in the editor of a project with no braid:
/// **the braids of its stand and thread count, in its colours**. A card tapped is the
/// braid chosen, and the editor becomes that braid's (Task 116; until then the picture
/// opened the braid's detail).
struct ProjectBraidResults: View {
    let store: ProjectEditorStore

    var body: some View {
        SimulationResultsBoundaryView(
            state: store.simulationResultsState,
            standKind: store.draft.standKind,
            threadCount: store.draft.threadCount,
            assignments: store.draft.threadAssignments,
            presets: store.availableBraidPresets,
            selectedPresetID: store.draft.selectedBraidPresetID,
            selectPreset: store.selectBraidPreset
        )
    }
}

/// Opens the list of every braid, those of other stands and thread counts too. **In the
/// editor of a project with no braid only** (the author, 2026-12-18).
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
                .pageSizedSheet()
        }
    }
}
