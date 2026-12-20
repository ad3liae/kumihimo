import SwiftData
import SwiftUI

/// **A new project starts from a braid** (Task 107): people who braid think of 「丸四つ」
/// or 「八つ金剛」 before they think of how many threads that takes. The editor opens
/// on the braid chosen, in its recipe's colours.
///
/// **At the foot of the screen, always there, the way in by stand and thread count**,
/// with no braid chosen (Task 115, the author: 「ビューポートの最下端のイメージだった。いつも
/// 同じ場所になるので」). The list scrolls under it, and its last card can still be
/// scrolled clear of it. Its text stops at the largest size short of the accessibility
/// sizes, as the band over the solid does (`ThreadTapHint`): at the largest of those it
/// was ten lines, and stood over the whole list.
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
        .dynamicTypeSize(...DynamicTypeSize.xxxLarge)
        .accessibilityElement(children: .combine)
    }
}

enum BraidChooserAccessibilityIdentifiers {
    static let coloursOnly = "braid-chooser.colours-only"

    static func braid(_ id: BraidPresetID) -> String { "braid-chooser.\(id.rawValue)" }
}
