import SwiftUI

/// Every braid the app has, as cards in a grid: **the list a new project starts from,
/// the one a project's braid is changed from** (Task 107), **and the editor's other
/// braids** (Task 116), in the same order. What a card does is the caller's.
struct BraidChoiceGrid<Choice: View>: View {
    /// The braids, as `BraidPresetCatalog.fewestThreadsFirst` orders them.
    var presets = BraidPresetCatalog.fewestThreadsFirst
    /// In a column beside something else, as narrow as an iPhone's screen: two across
    /// there too.
    var inAColumn = false
    @ViewBuilder let choice: (BraidPreset) -> Choice

    @Environment(\.horizontalSizeClass) private var horizontalSizeClass
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    var body: some View {
        LazyVGrid(columns: columns, spacing: 12) {
            ForEach(presets, content: choice)
        }
    }

    /// Two across on an iPhone, as many as fit on an iPad, and one when the text is
    /// large.
    private var columns: [GridItem] {
        let minimum: CGFloat = if dynamicTypeSize.isAccessibilitySize {
            300
        } else {
            horizontalSizeClass == .regular && !inAColumn ? 240 : 150
        }
        return [GridItem(.adaptive(minimum: minimum), spacing: 12, alignment: .top)]
    }
}

/// A braid to choose: **how it comes out in its recipe's own colours**, or in the
/// project's where it is one of the editor's other braids (Task 116), what it is
/// called, its threads and stand, and what kind of cord it is. The notes on where it
/// is from wait in the editor.
struct BraidChoiceCard: View {
    let preset: BraidPreset
    /// The one the project has now.
    var isSelected = false
    /// The colours to draw it in; `nil` for its recipe's own.
    var assignments: [ThreadAssignment]?
    /// On the list's grey, or on the editor's plain background, where it sits on the
    /// same grey as the card for choosing no braid under it.
    var isOnGroupedBackground = true

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            if let recipe = BraidMethodCatalog.recipe(for: preset.id) {
                BraidThumbnailView(recipe: recipe, assignments: assignments ?? recipe.colouring)
                    .frame(height: CGFloat(BraidSilkPictureFile.cardHeight))
            }
            HStack(alignment: .top, spacing: 8) {
                VStack(alignment: .leading, spacing: 2) {
                    Text(preset.displayName)
                        .font(.headline)
                    Text(facts)
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                    Text(BraidChooserStrings.cordShape(preset.cordShape))
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }
                .multilineTextAlignment(.leading)
                .frame(maxWidth: .infinity, alignment: .leading)
                if isSelected {
                    Image(systemName: "checkmark.circle.fill")
                        .foregroundStyle(.tint)
                        .imageScale(.large)
                        .accessibilityHidden(true)
                }
            }
        }
        .padding(12)
        .chooserCard(isOnGroupedBackground: isOnGroupedBackground)
        .overlay {
            if isSelected {
                RoundedRectangle(cornerRadius: 16).stroke(.tint, lineWidth: 2)
            }
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(
            [preset.displayName, facts, BraidChooserStrings.cordShape(preset.cordShape)].joined(separator: "、")
        )
        .accessibilityAddTraits(isSelected ? [.isButton, .isSelected] : .isButton)
    }

    private var facts: String { preset.facts }
}

extension BraidPreset {
    /// 「8本・丸台」, off the recipe.
    var facts: String {
        guard let threadCount, let standKind else { return "" }
        return BraidChooserStrings.facts(threadCount: threadCount, standKind: standKind)
    }
}

extension View {
    /// What a choice in the list of braids sits on: white on the list's grey, and on a
    /// plain background the grey the editor's cards have (`braidChoiceCard`).
    func chooserCard(isOnGroupedBackground: Bool = true) -> some View {
        background(
            isOnGroupedBackground
                ? AnyShapeStyle(Color(uiColor: .secondarySystemGroupedBackground))
                : AnyShapeStyle(.quaternary.opacity(0.35)),
            in: RoundedRectangle(cornerRadius: 16)
        )
        .contentShape(RoundedRectangle(cornerRadius: 16))
    }
}
