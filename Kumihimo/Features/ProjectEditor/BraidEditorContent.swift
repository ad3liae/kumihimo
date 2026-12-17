import SwiftUI

/// The editor of a project that has its braid (Task 107): **the place to find colours
/// and the pattern they braid into** (Task 116). The braid itself, solid; the stand its
/// colours are set out on; and every other braid, in the same colours where it takes
/// them. The stand and the thread count are the braid's, so they are said under its name
/// and not asked.
///
/// - Where there is width, the stand and the other braids under it on the left, and the
///   solid, large, on the right.
/// - In one column, **the solid at the top scrolls away with the rest** (the author,
///   2026-12-18: the solid need not be in sight all the time). Until then it stayed and
///   only the rest scrolled. The solid turns to a drag across it only, so a drag up or
///   down on it scrolls.
///
/// **Its steps are the braiding mode's**, at 「組みはじめる」 (Task 116): the detail sheet
/// with a solid and the steps went, the solid here and the stand there doing all it did.
///
/// **A thread tapped on the solid is picked out on it and on the stand**, with its
/// place in words and the button to change its colour (Task 106),
/// **on a band over the foot of the solid** (Task 115), away from the stand's balls.
/// A ball tapped on the stand opens the colours at once, as it always has.
struct BraidEditorContent: View {
    @Bindable var store: ProjectEditorStore
    let preset: BraidPreset
    let layout: ProjectEditorLayout

    @StateObject private var controller = BraidViewerController()
    /// The place on the stand of the thread picked out on the solid.
    @State private var selectedPlace: Int?
    /// While its colours are open the braid is shown in all of its own.
    @State private var showsColors = false

    /// The solid's share of the height in one column. **As much as leaves the whole
    /// stand in sight under it, and the heading of the other braids after the stand**,
    /// on an iPhone 16, before anything is scrolled.
    private static let solidShare: CGFloat = 0.28
    /// What the name, the stand and that heading take at the standard text size,
    /// points. **Height beyond it goes to the solid**, as on an iPad held upright.
    private static let restOfTheColumn: CGFloat = 600
    /// **The room the thread's row took between the name and the stand**, and its
    /// spacing, until it went over the solid (Task 115): the solid's now.
    private static let rowGivenBack: CGFloat = SelectedThreadRow.minimumHeight + 12
    /// The stand is drawn inside a square with room to spare above and below it. This
    /// much of it is given back; a ball's 44-point target still fits inside.
    private static let standsSpareRoom: CGFloat = 20

    var body: some View {
        content
            // Another braid may not have the place, and its threads run elsewhere.
            .onChange(of: preset.id) { selectedPlace = nil }
    }

    @ViewBuilder
    private var content: some View {
        switch layout {
        case .singleColumn:
            GeometryReader { geometry in
                ScrollView {
                    VStack(spacing: 0) {
                        solid
                            .padding(.top, 8)
                            .frame(height: (max(
                                geometry.size.height * Self.solidShare,
                                geometry.size.height - Self.restOfTheColumn
                            ) + Self.rowGivenBack).rounded())
                        Divider()
                        VStack(alignment: .leading, spacing: 12) {
                            header
                            board
                            OtherBraidsSection(store: store)
                        }
                        .padding()
                    }
                }
            }
        case .twoColumn:
            // **The other braids under the stand, on the left** (Task 116): the solid
            // stays where it is and nothing scrolls over it, as in one column.
            HStack(alignment: .top, spacing: 24) {
                ScrollView {
                    VStack(alignment: .leading, spacing: 20) {
                        header
                        board
                        OtherBraidsSection(store: store, inAColumn: true)
                    }
                    .padding(.vertical)
                }
                .frame(minWidth: 360, idealWidth: 420, maxWidth: 460)

                Divider()

                solid
                    .padding(.vertical)
                    .frame(minWidth: 420, maxWidth: .infinity, maxHeight: .infinity)
            }
            .padding(.horizontal, 24)
            .frame(maxWidth: 1_400, maxHeight: .infinity)
        }
    }

    /// The braid's name and notes, its threads and stand, and the way to the stand itself
    /// (Task 108) — **the one way to its steps** (Task 116).
    private var header: some View {
        VStack(alignment: .leading, spacing: 4) {
            ViewThatFits(in: .horizontal) {
                HStack(spacing: 12) {
                    name
                    Spacer(minLength: 12)
                    braidButton
                }
                VStack(alignment: .leading, spacing: 8) {
                    name
                    braidButton
                }
            }
            if !store.isExistingProject {
                // Braided before it is saved, it is not kept (Task 116).
                Text(ProjectEditorStrings.braidingNotKeptNote)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, alignment: .trailing)
            }
        }
    }

    private var name: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack(spacing: 6) {
                Text(preset.displayName)
                    .font(.title3.bold())
                    .accessibilityAddTraits(.isHeader)
                BraidNotesButton(preset: preset)
            }
            Text(preset.facts)
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
    }

    private var braidButton: some View {
        Button(BraidingStrings.begin, action: store.requestBraiding)
            .buttonStyle(.borderedProminent)
            .accessibilityIdentifier(BraidingAccessibilityIdentifiers.begin)
    }

    @ViewBuilder
    private var solid: some View {
        if let recipe = BraidMethodCatalog.recipe(for: preset.id) {
            BraidSolidPreview(
                recipe: recipe, assignments: store.draft.threadAssignments, controller: controller,
                selected: showsColors ? nil : selectedPlace, select: { selectedPlace = $0 },
                foot: AnyView(threadRow)
            )
        } else {
            BraidNothingDrawsItView(text: ProjectEditorStrings.nothingDrawsThisBraid)
        }
    }

    private var threadRow: some View {
        SelectedThreadRow(
            assignment: selectedPlace.flatMap { place in
                store.draft.threadAssignments.first { $0.position == place }
            },
            setColor: store.setColor,
            showsColors: $showsColors
        )
    }

    private var board: some View {
        KumihimoBoardView(
            assignments: store.draft.threadAssignments,
            selected: selectedPlace,
            fadesOthers: !showsColors,
            selectPosition: openColors
        )
        .frame(maxWidth: 440)
        .padding(.vertical, -Self.standsSpareRoom)
        .frame(maxWidth: .infinity)
    }

    /// A ball of the stand tapped. **The thread picked out on the solid is let go of**,
    /// so that the colour chosen is seen among all the others. With its colours
    /// already open they go over to this thread.
    private func openColors(at place: Int) {
        if showsColors {
            selectedPlace = place
        } else {
            selectedPlace = nil
            store.selectedThreadPosition = place
        }
    }
}
