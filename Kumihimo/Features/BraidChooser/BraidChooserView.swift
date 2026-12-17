import SwiftData
import SwiftUI

/// **A new project starts from a braid** (Task 107): people who braid think of 「丸四つ」
/// or 「八つ金剛」 before they think of how many threads that takes. The editor opens
/// on the braid chosen, in its recipe's colours.
///
/// **At the foot of the screen, always there, the way in by stand and thread count**,
/// with no braid chosen (Task 115, the author: 「ビューポートの最下端のイメージだった。いつも
/// 同じ場所になるので」). The list scrolls under it, and its last card can still be
/// scrolled clear of it.
struct BraidChooserView: View {
    let context: ModelContext

    var body: some View {
        ScrollView {
            BraidChoiceGrid { preset in
                NavigationLink {
                    ProjectEditorContainerView(context: context, startingWith: preset.id)
                } label: {
                    BraidChoiceCard(preset: preset)
                }
                .buttonStyle(.plain)
                .accessibilityHint(BraidChooserStrings.startHint)
                .accessibilityIdentifier(BraidChooserAccessibilityIdentifiers.braid(preset.id))
            }
            .padding()
            .frame(maxWidth: Self.width)
            .frame(maxWidth: .infinity)
        }
        .background(Color(uiColor: .systemGroupedBackground).ignoresSafeArea())
        .safeAreaInset(edge: .bottom, spacing: 0) {
            NavigationLink {
                ProjectEditorContainerView(context: context)
            } label: {
                coloursOnly
            }
            .buttonStyle(.plain)
            .accessibilityIdentifier(BraidChooserAccessibilityIdentifiers.coloursOnly)
            .padding(.horizontal)
            .padding(.vertical, 8)
            .frame(maxWidth: Self.width)
            .frame(maxWidth: .infinity)
            .background(.bar)
        }
        .navigationTitle(BraidChooserStrings.title)
        .navigationBarTitleDisplayMode(.inline)
    }

    private static let width: CGFloat = 1_220

    private var coloursOnly: some View {
        HStack(spacing: 12) {
            Image(systemName: "circle.grid.cross")
                .font(.title2)
                .foregroundStyle(.tint)
            VStack(alignment: .leading, spacing: 2) {
                Text(BraidChooserStrings.coloursOnlyTitle)
                    .font(.headline)
                Text(BraidChooserStrings.coloursOnlyMessage)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
            .multilineTextAlignment(.leading)
            .frame(maxWidth: .infinity, alignment: .leading)
            Image(systemName: "chevron.forward")
                .font(.footnote.weight(.semibold))
                .foregroundStyle(.tertiary)
        }
        .padding()
        .chooserCard()
        .accessibilityElement(children: .combine)
    }
}

/// The same list over the editor, to change the project's braid. **A braid of another
/// thread count or stand asks first**, here, over the list it was chosen from.
struct BraidChangeSheet: View {
    @Bindable var store: ProjectEditorStore

    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ScrollView {
                BraidChoiceGrid { preset in
                    Button {
                        store.requestBraid(preset)
                        if store.pendingBraid == nil { dismiss() }
                    } label: {
                        BraidChoiceCard(
                            preset: preset, isSelected: preset.id == store.draft.selectedBraidPresetID
                        )
                    }
                    .buttonStyle(.plain)
                    .accessibilityIdentifier(BraidChooserAccessibilityIdentifiers.braid(preset.id))
                }
                .padding()
            }
            .background(Color(uiColor: .systemGroupedBackground).ignoresSafeArea())
            .navigationTitle(BraidChooserStrings.title)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    SheetCloseButton { dismiss() }
                }
            }
        }
        .braidChangeConfirmation(store) { dismiss() }
    }
}

extension View {
    /// **Asks before a braid of another thread count or stand is taken**, as it brings its
    /// own colours in place of the project's (Task 107). The same over the list of every
    /// braid and under the editor's other braids (Task 116).
    func braidChangeConfirmation(
        _ store: ProjectEditorStore, changed: @escaping () -> Void = {}
    ) -> some View {
        alert(
            BraidChooserStrings.changeTitle(to: store.pendingBraid?.displayName ?? ""),
            isPresented: Binding(
                get: { store.showsBraidChangeConfirmation },
                set: { store.showsBraidChangeConfirmation = $0 }
            ),
            presenting: store.pendingBraid
        ) { _ in
            Button(ProjectEditorStrings.cancel, role: .cancel, action: store.cancelBraidChange)
            Button(BraidChooserStrings.change, role: .destructive) {
                store.confirmBraidChange()
                changed()
            }
        } message: { preset in
            Text(BraidChooserStrings.changeMessage(
                from: BraidChooserStrings.facts(
                    threadCount: store.draft.threadCount, standKind: store.draft.standKind
                ),
                to: preset.facts
            ))
        }
    }

    /// **A page-sized sheet, not a small form sheet**: on an iPad held sideways it stands
    /// as a card in the middle with the editor behind it. iOS 17 has no sizing to ask for
    /// and keeps its default sheet. (It was the braid's detail's, Task 058, until that went
    /// in Task 116.)
    @ViewBuilder
    func pageSizedSheet() -> some View {
        if #available(iOS 18.0, *) {
            presentationSizing(.page)
        } else {
            self
        }
    }
}

enum BraidChooserAccessibilityIdentifiers {
    static let coloursOnly = "braid-chooser.colours-only"

    static func braid(_ id: BraidPresetID) -> String { "braid-chooser.\(id.rawValue)" }
}
