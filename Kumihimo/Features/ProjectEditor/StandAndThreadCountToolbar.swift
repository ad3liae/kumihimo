import SwiftUI

/// The stand and the thread count, **while there is no braid to say them** (Task 121):
/// together at the top right of the editor, each showing what it is now, and apart from
/// 「保存」. Until then each was a section of its own over the stand.
struct StandAndThreadCountToolbar: ToolbarContent {
    let store: ProjectEditorStore

    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    var body: some ToolbarContent {
        ToolbarItemGroup(placement: .topBarTrailing) {
            standPicker.padding(.trailing, -closerTogether)
            threadCountPicker.padding(.leading, -closerTogether)
        }
        if #available(iOS 26, *) {
            ToolbarSpacer(.fixed, placement: .topBarTrailing)
        }
    }

    /// What is taken off either side of the room the bar leaves between the two menus, so
    /// that **"Marudai", "16 threads" and "Save" are all in sight on an iPhone 16 upright**,
    /// beside the back button; the title gives way first. With larger text they are not,
    /// taken off or not: the thread count goes into the bar's 「…」.
    private var closerTogether: CGFloat { dynamicTypeSize > .large ? 0 : 8 }

    /// Round or square (Task 058). **The board below stays round for either**;
    /// the square stand's picture comes with its first braid.
    private var standPicker: some View {
        menu(
            ProjectEditorStrings.stand,
            showing: ProjectEditorStrings.standLabel(store.draft.standKind),
            selection: Binding(
                get: { store.draft.standKind },
                set: store.selectStandKind
            )
        ) {
            ForEach(BraidStandKind.allCases, id: \.self) { kind in
                Text(ProjectEditorStrings.standLabel(kind)).tag(kind)
            }
        }
        .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.standPicker)
    }

    private var threadCountPicker: some View {
        menu(
            ProjectEditorStrings.threadCount,
            showing: ProjectEditorStrings.threadCountValue(store.selectedThreadCount),
            selection: Binding(
                get: { store.selectedThreadCount },
                set: store.requestThreadCount
            )
        ) {
            ForEach(store.threadCountChoices, id: \.self) { count in
                Text(ProjectEditorStrings.threadCountValue(count)).tag(count)
            }
        }
        .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.threadCountPicker)
    }

    /// A picker in a menu, **what is chosen and a ⌄ on its button**: the bar leaves the mark
    /// off a `Picker` put straight into it. What it is the choice of is read aloud.
    private func menu<Value: Hashable, Choices: View>(
        _ title: String,
        showing value: String,
        selection: Binding<Value>,
        @ViewBuilder choices: () -> Choices
    ) -> some View {
        Menu {
            Picker(title, selection: selection, content: choices)
        } label: {
            HStack(spacing: 3) {
                Text(value)
                Image(systemName: "chevron.down")
                    .font(.caption2.weight(.semibold))
            }
        }
        .accessibilityLabel(title)
        .accessibilityValue(value)
    }
}
