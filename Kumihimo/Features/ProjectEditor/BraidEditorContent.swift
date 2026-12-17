import SwiftUI

/// The editor of a project that has its braid (Task 107): **the braid itself, solid,
/// and the stand its colours are set out on**. The stand and the thread count are the
/// braid's, so they are said under its name and not asked.
///
/// - Where there is width, the stand on the left and the solid, large, on the right.
/// - In one column, **the solid stays at the top and the rest scrolls under it**, so
///   that the braid is in sight while its colours are changed. Nothing scrolls over
///   the solid, because dragging it turns the braid.
///
/// **A thread tapped on the solid is picked out on it and on the stand**, with its
/// place in words and the button to change its colour, as in the detail (Task 106),
/// **on a band over the foot of the solid** (Task 115), away from the stand's balls.
/// A ball tapped on the stand opens the colours at once, as it always has.
struct BraidEditorContent: View {
    @Bindable var store: ProjectEditorStore
    let preset: BraidPreset
    let layout: ProjectEditorLayout
    /// Whether the detail, with a solid of its own, is over this.
    let detailIsUp: Bool
    let showDetail: (BraidPreset) -> Void

    /// The solid's own: the detail has another.
    @StateObject private var controller = BraidViewerController()
    /// The place on the stand of the thread picked out on the solid.
    @State private var selectedPlace: Int?
    /// While its colours are open the braid is shown in all of its own.
    @State private var showsColors = false

    /// The solid's share of the height in one column. **As much as leaves the whole
    /// stand in sight under it, and the heading after the stand**, on an iPhone 16.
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
                VStack(spacing: 0) {
                    solid
                        .padding(.top, 8)
                        .frame(height: (max(
                            geometry.size.height * Self.solidShare,
                            geometry.size.height - Self.restOfTheColumn
                        ) + Self.rowGivenBack).rounded())
                    Divider()
                    ScrollView {
                        VStack(alignment: .leading, spacing: 12) {
                            header
                            board
                            ComparedBraidsSection(store: store, showDetail: showDetail)
                        }
                        .padding()
                    }
                }
            }
        case .twoColumn:
            HStack(alignment: .top, spacing: 24) {
                ScrollView {
                    VStack(alignment: .leading, spacing: 20) {
                        header
                        board
                        ComparedBraidsSection(store: store, showDetail: showDetail)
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

    /// The braid's name and notes, its threads and stand, and the ways to its steps and to
    /// the stand itself (Task 108).
    private var header: some View {
        ViewThatFits(in: .horizontal) {
            HStack(spacing: 12) {
                name
                Spacer(minLength: 12)
                stepsButton
                braidButton
            }
            VStack(alignment: .leading, spacing: 8) {
                name
                HStack(spacing: 12) {
                    stepsButton
                    braidButton
                }
            }
            VStack(alignment: .leading, spacing: 8) {
                name
                stepsButton
                braidButton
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

    private var stepsButton: some View {
        Button(ProjectEditorStrings.showSteps, systemImage: "play.circle") { showDetail(preset) }
            .buttonStyle(.bordered)
            .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.showSteps)
    }

    private var braidButton: some View {
        Button(BraidingStrings.begin, action: store.requestBraiding)
            .buttonStyle(.borderedProminent)
            .accessibilityIdentifier(BraidingAccessibilityIdentifiers.begin)
    }

    @ViewBuilder
    private var solid: some View {
        if detailIsUp {
            // **One solid at a time**: with two `ARView`s up, RealityKit draws the second
            // once and never again, and the detail's could not be turned (Task 107).
            BraidSolidPreview.emptyCanvas
        } else if let recipe = BraidMethodCatalog.recipe(for: preset.id) {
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
