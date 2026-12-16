import SwiftUI

/// The ⓘ beside a braid's name: **where its steps are from and how far its solid has
/// been checked**, and, where there is a solid to turn, how to turn it (Task 106).
struct BraidNotesButton: View {
    let preset: BraidPreset
    /// Whether the braid's solid is on the same screen.
    var explainsGestures = true

    @State private var showsNotes = false

    var body: some View {
        Button(ProjectEditorStrings.braidNotes, systemImage: "info.circle") { showsNotes = true }
            .labelStyle(.iconOnly)
            .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.braidNotes)
            .popover(isPresented: $showsNotes) {
                notes.presentationCompactAdaptation(.popover)
            }
    }

    private var notes: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                Text(preset.prototypeNotice)
                if explainsGestures, drawsSolid {
                    Text(ProjectEditorStrings.solidGestureHelp)
                        .foregroundStyle(.secondary)
                }
            }
            .font(.footnote)
            .fixedSize(horizontal: false, vertical: true)
            .padding()
        }
        .scrollBounceBehavior(.basedOnSize)
        .frame(idealWidth: 320, maxWidth: 360)
    }

    private var drawsSolid: Bool {
        BraidMethodCatalog.recipe(for: preset.id).flatMap(BraidSilkLibrary.section(for:)) != nil
    }
}
