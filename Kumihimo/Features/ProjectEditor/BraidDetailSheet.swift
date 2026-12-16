import SwiftUI

/// A braid's detail, opened from its card: **the solid above, the steps below**,
/// in a sheet at every width (Task 058, Task 061).
///
/// The title is the braid's own name — the recipe's, 「丸四つ組」 — with the notes
/// behind the ⓘ beside it (Task 106), and the way out is 閉じる at the top right,
/// or a swipe down. **Nothing scrolls over the solid**, because dragging it turns
/// the braid. The upper part holds the solid alone and does not move; the lower
/// part holds the thread picked out and the steps on a round stand, and scrolls
/// when they do not fit, as at large text sizes.
///
/// **A thread tapped on the solid, or its ball on the stand, is picked out on
/// both**, with its place on the stand in words (Task 106): what the braid looks
/// like says which place to put which colour at. Its colour is changed from here
/// and goes straight into the project being edited.
///
/// **The pattern figure is no longer shown here** (the author, 2026-09-25: 「見ても
/// 人間は理解できない」). Its code and tests stay, for development.
struct BraidDetailSheet: View {
    let preset: BraidPreset
    let assignments: [ThreadAssignment]
    let controller: BraidViewerController
    /// Colours the thread at a place of the stand.
    let setColor: (ThreadColorID, Int) -> Void

    @Environment(\.dismiss) private var dismiss
    /// The place on the stand of the thread picked out.
    @State private var selectedPlace: Int?
    /// **While its colours are open the braid is shown in all its colours**, the
    /// others not set back: a colour is chosen for how the whole comes out.
    @State private var showsColors = false
    @State private var showsNotes = false
    /// How tall the thread's row stands, measured, so the steps can take the rest
    /// of the lower part.
    @State private var rowHeight: CGFloat = SelectedThreadRow.minimumHeight

    /// The upper part's share of the sheet's height, under the navigation bar.
    /// Half: on an iPhone held upright it leaves the canvas about as tall as the
    /// steps below it.
    static let solidShare: CGFloat = 0.5

    /// The steps' least height; below it the lower part scrolls instead.
    static let minimumStepsHeight: CGFloat = 200

    private static let spacing: CGFloat = 8
    private static let padding: CGFloat = 16
    private static let verticalPadding: CGFloat = 8

    var body: some View {
        NavigationStack {
            GeometryReader { geometry in
                let solidHeight = (geometry.size.height * Self.solidShare).rounded()
                VStack(spacing: 0) {
                    solid
                        .padding(.top, 8)
                        .frame(height: solidHeight)
                    Divider()
                    lowerPart
                }
            }
            .navigationTitle(Self.title(for: preset))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .principal) { titleWithNotes }
                ToolbarItem(placement: .confirmationAction) {
                    Button(ProjectEditorStrings.dismiss) { dismiss() }
                }
            }
        }
        .onChange(of: selectedPlace) { announceSelection() }
    }

    /// **The recipe's name**, 「丸四つ組」, not the shorter one on the card.
    static func title(for preset: BraidPreset) -> String {
        BraidMethodCatalog.recipe(for: preset.id)?.name ?? preset.displayName
    }

    private var recipe: BraidRecipe? {
        BraidMethodCatalog.recipe(for: preset.id)
    }

    private var selectedAssignment: ThreadAssignment? {
        selectedPlace.flatMap { place in assignments.first { $0.position == place } }
    }

    private var titleWithNotes: some View {
        HStack(spacing: 4) {
            Text(Self.title(for: preset))
                .font(.headline)
                .lineLimit(1)
                .accessibilityAddTraits(.isHeader)
            Button(ProjectEditorStrings.braidNotes, systemImage: "info.circle") { showsNotes = true }
                .labelStyle(.iconOnly)
                .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.braidNotes)
                .popover(isPresented: $showsNotes) {
                    notes.presentationCompactAdaptation(.popover)
                }
        }
    }

    /// The solid: the braid alone, with no bar, dismiss
    /// button, notes or buttons of its own (Task 060).
    @ViewBuilder
    private var solid: some View {
        if let recipe {
            BraidSolidPreview(
                recipe: recipe, assignments: assignments, controller: controller,
                selected: showsColors ? nil : selectedPlace, select: { selectedPlace = $0 }
            )
        } else {
            BraidNothingDrawsItView(text: ProjectEditorStrings.nothingDrawsThisBraid)
        }
    }

    /// The thread picked out, then the steps. The steps take what the row leaves,
    /// down to `minimumStepsHeight`. **Drawn from the table alone**, so a braid the
    /// app has no shape for still has them.
    private var lowerPart: some View {
        GeometryReader { geometry in
            ScrollView {
                VStack(spacing: Self.spacing) {
                    SelectedThreadRow(
                        assignment: selectedAssignment, setColor: setColor, showsColors: $showsColors
                    )
                        .onGeometryChange(for: CGFloat.self) { $0.size.height } action: {
                            rowHeight = $0
                        }

                    BraidStepsView(
                        recipe: recipe,
                        assignments: assignments,
                        room: CGSize(
                            width: geometry.size.width - 2 * Self.padding,
                            height: stepsHeight(inPartOfHeight: geometry.size.height)
                        ),
                        selected: selectedPlace,
                        fadesOthers: !showsColors,
                        select: { selectedPlace = $0 }
                    )
                }
                .padding(.horizontal, Self.padding)
                .padding(.vertical, Self.verticalPadding)
            }
        }
    }

    private func stepsHeight(inPartOfHeight height: CGFloat) -> CGFloat {
        let left = height - rowHeight - Self.spacing - 2 * Self.verticalPadding
        return max(Self.minimumStepsHeight, left.rounded(.down))
    }

    /// What the braid says about how far it has been checked, and — when there
    /// is a solid to turn — how to turn it.
    private var notes: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 8) {
                Text(preset.prototypeNotice)
                if drawsSolid {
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
        recipe.flatMap(BraidSilkLibrary.section(for:)) != nil
    }

    private func announceSelection() {
        guard UIAccessibility.isVoiceOverRunning, let selectedAssignment else { return }
        AccessibilityNotification.Announcement(BraidStepsStrings.thread(
            begunAt: selectedAssignment.position,
            color: ThreadColorCatalog.color(for: selectedAssignment.colorID)
        )).post()
    }
}

extension View {
    /// **A page-sized sheet, not a small form sheet**: on an iPad held sideways
    /// it stands as a card in the middle with the editor behind it, and still
    /// gives the solid room. iOS 17 has no sizing to ask for and keeps its
    /// default sheet.
    @ViewBuilder
    func braidDetailSheetSizing() -> some View {
        if #available(iOS 18.0, *) {
            presentationSizing(.page)
        } else {
            self
        }
    }
}
