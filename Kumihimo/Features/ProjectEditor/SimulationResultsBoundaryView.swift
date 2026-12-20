import SwiftUI

struct SimulationResultsBoundaryView: View {
    let state: ProjectEditorStore.SimulationResultsState
    let standKind: BraidStandKind
    let threadCount: Int
    let assignments: [ThreadAssignment]
    let presets: [BraidPreset]
    let selectedPresetID: BraidPresetID?
    let selectPreset: (BraidPresetID?) -> Void

    /// **Only braids.** Choosing no braid is a card of its own above this
    /// section's heading (`NoBraidCard`, Task 058 追補1).
    var body: some View {
        LazyVGrid(columns: [GridItem(.adaptive(minimum: Self.cardWidth), spacing: 12)], spacing: 12) {
            resultsContent
        }
        .frame(maxWidth: .infinity)
    }

    /// The narrowest a card is: beside each other where there is room for two, to be
    /// compared. Never wide enough to outgrow the pictures the app carries
    /// (`BraidSilkPictureFile.width`).
    private static let cardWidth: CGFloat = 300

    static func isSelected(_ preset: BraidPreset, selectedPresetID: BraidPresetID?) -> Bool {
        selectedPresetID == preset.id
    }

    @ViewBuilder
    private var resultsContent: some View {
        switch state {
        case .available:
            if presets.isEmpty {
                ContentUnavailableView {
                    Label(
                        ProjectEditorStrings.noCompatiblePresetTitle,
                        systemImage: "circle.grid.cross"
                    )
                } description: {
                    Text(ProjectEditorStrings.noCompatiblePresetMessage(standKind: standKind))
                }
            } else {
                ForEach(presets) { preset in
                    VStack(alignment: .leading, spacing: 12) {
                        // **The picture chooses the braid too** (Task 116): there is no
                        // detail to open. VoiceOver finds the one button, the name's.
                        Button {
                            selectPreset(preset.id)
                        } label: {
                            thumbnail(for: preset)
                                .frame(height: CGFloat(BraidSilkPictureFile.cardHeight))
                                .contentShape(.rect)
                        }
                        .buttonStyle(.plain)
                        .accessibilityHidden(true)

                        HStack(spacing: 12) {
                            Button {
                                selectPreset(preset.id)
                            } label: {
                                BraidSelectionRow(
                                    title: preset.displayName,
                                    gloss: preset.gloss,
                                    subtitle: ProjectEditorStrings.threadCountValue(threadCount),
                                    isSelected: Self.isSelected(preset, selectedPresetID: selectedPresetID)
                                )
                            }
                            .buttonStyle(.plain)
                            .accessibilityIdentifier(
                                ProjectEditorAccessibilityIdentifiers.presetButton(preset.id)
                            )
                            BraidNotesButton(preset: preset, explainsGestures: false)
                        }
                    }
                    .braidChoiceCard(
                        isSelected: Self.isSelected(preset, selectedPresetID: selectedPresetID)
                    )
                }
            }
        case .calculating, .failed:
            SimulationUnavailableView(state: state)
        }
    }

    @ViewBuilder
    private func thumbnail(for preset: BraidPreset) -> some View {
        if let recipe = BraidMethodCatalog.recipe(for: preset.id) {
            BraidThumbnailView(recipe: recipe, assignments: assignments)
        } else {
            BraidNothingDrawsItView(text: ProjectEditorStrings.nothingDrawsThisBraid)
        }
    }
}

/// **Where the braids would be while they cannot be drawn**: being worked out, or failed.
/// Nothing when they can. The same in the results and under the editor's stand (Task 116).
struct SimulationUnavailableView: View {
    let state: ProjectEditorStore.SimulationResultsState

    var body: some View {
        switch state {
        case .available:
            EmptyView()
        case .calculating:
            ProgressView(ProjectEditorStrings.simulationCalculating)
                .frame(maxWidth: .infinity, minHeight: 140)
        case .failed:
            ContentUnavailableView {
                Label(ProjectEditorStrings.simulationFailedTitle, systemImage: "exclamationmark.triangle")
            } description: {
                Text(ProjectEditorStrings.simulationFailedMessage)
            }
        }
    }
}

/// A choice's name, what it means, and whether it is the one chosen — **a check
/// as well as the border**, so being chosen is not told by colour alone.
struct BraidSelectionRow: View {
    let title: String
    /// What a braid's name means, where the language shows it (`BraidPreset.gloss`).
    var gloss: String?
    var subtitle: String?
    let isSelected: Bool

    var body: some View {
        HStack(spacing: 12) {
            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .font(.headline)
                    .foregroundStyle(.primary)
                if let gloss {
                    Text(gloss)
                        .font(.subheadline)
                }
                if let subtitle {
                    Text(subtitle)
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                }
            }
            Spacer()
            Image(systemName: isSelected ? "checkmark.circle.fill" : "circle")
                .foregroundStyle(isSelected ? Color.accentColor : .secondary)
                .imageScale(.large)
        }
        .contentShape(.rect)
        .accessibilityElement(children: .combine)
        .accessibilityAddTraits(isSelected ? .isSelected : [])
        .accessibilityValue(
            isSelected
                ? ProjectEditorStrings.selectionSelected
                : ProjectEditorStrings.selectionNotSelected
        )
    }
}

extension View {
    /// The card a choice sits on. **The same for a braid and for no braid**, so
    /// being chosen looks the same on both: an accent border.
    func braidChoiceCard(isSelected: Bool) -> some View {
        padding()
            .background(.quaternary.opacity(0.35), in: RoundedRectangle(cornerRadius: 16))
            .overlay {
                RoundedRectangle(cornerRadius: 16)
                    .strokeBorder(isSelected ? Color.accentColor : .clear, lineWidth: 2)
            }
    }
}
