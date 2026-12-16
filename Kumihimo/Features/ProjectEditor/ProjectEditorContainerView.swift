import SwiftData
import SwiftUI

@MainActor
struct ProjectEditorContainerView: View {
    @State private var store: ProjectEditorStore

    /// An existing project, or a new one: of a braid, or of none yet.
    init(context: ModelContext, projectID: UUID? = nil, startingWith presetID: BraidPresetID? = nil) {
        let persistence = ProjectEditorPersistenceService(context: context)
        _store = State(initialValue: ProjectEditorStore(
            persistence: persistence,
            projectID: projectID,
            startingWith: presetID
        ))
    }

    var body: some View {
        ProjectEditorView(store: store)
    }
}
