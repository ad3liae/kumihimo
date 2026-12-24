import Foundation

struct ProjectDraft: Equatable, Sendable {
    /// What the editor offers: the counts a braid of the app is made with.
    static let supportedThreadCounts = [4, 8, 12, 16]
    /// What a project may have. **Twelve was not offered from Task 098 to Task 126**; a
    /// project saved with it before, of a braid the app does not handle now, opens and can
    /// be saved again.
    static let savableThreadCounts = [4, 8, 12, 16]

    /// A braid the project was saved with and this app does not handle now.
    /// **Kept as it was saved** until something else is chosen, so that opening
    /// and saving a project loses nothing.
    struct UnhandledBraid: Equatable, Sendable {
        let key: String
        let name: String
    }

    var name: String
    private(set) var selectedBraidPresetID: BraidPresetID?
    private(set) var unhandledBraid: UnhandledBraid?

    /// What to write for the braid this draft has chosen. **Goes through
    /// `BraidSavedBraid`**, so the saved key is the recipe's identifier.
    var savedBraidKey: String? {
        selectedBraidPresetID.flatMap(BraidSavedBraid.savedKey(forPreset:)) ?? unhandledBraid?.key
    }
    private(set) var braidTypeName: String

    /// Whether the project says no braid at all.
    var hasNoBraid: Bool { selectedBraidPresetID == nil && unhandledBraid == nil }
    /// The stand the braid is set up on. A new project starts on a round stand.
    var standKind: BraidStandKind
    var threadCount: Int
    var threadAssignments: [ThreadAssignment]

    init(
        name: String = "",
        selectedBraidPresetID: BraidPresetID? = nil,
        braidTypeName: String = KumihimoProject.undecidedBraidName,
        standKind: BraidStandKind = .round,
        threadCount: Int = 4,
        threadAssignments: [ThreadAssignment]? = nil
    ) {
        self.name = name
        self.selectedBraidPresetID = selectedBraidPresetID
        self.braidTypeName = braidTypeName
        self.standKind = standKind
        self.threadCount = threadCount
        self.threadAssignments = threadAssignments
            ?? Self.defaultAssignments(count: threadCount)
        normalizeAssignments()
    }

    /// A new project of a braid (Task 107): its stand, its threads and the colours its
    /// recipe is shown in.
    init(startingWith preset: BraidPreset) {
        self.init()
        start(with: preset)
    }

    /// A new project of another braid than `draft`'s (Task 120), **in `draft`'s colours
    /// where the braid is of its stand and as many threads**, and in its recipe's own where
    /// it is not.
    init(startingWith preset: BraidPreset, inColorsOf draft: ProjectDraft) {
        self.init(startingWith: preset)
        if standKind == draft.standKind, threadCount == draft.threadCount {
            threadAssignments = draft.threadAssignments
        }
    }

    init(project: KumihimoProject) {
        self.init(
            name: project.name,
            selectedBraidPresetID: project.braidPresetID,
            braidTypeName: project.braidTypeName,
            standKind: project.standKind,
            threadCount: project.threadCount,
            threadAssignments: project.threadAssignments
        )
        if let key = project.selectedBraidRecipeID, project.braidPresetID == nil {
            unhandledBraid = UnhandledBraid(key: key, name: project.braidTypeName)
        }
    }

    var trimmedName: String {
        name.trimmingCharacters(in: .whitespacesAndNewlines)
    }

    var hasValidAssignments: Bool {
        guard Self.savableThreadCounts.contains(threadCount) else { return false }
        let expectedPositions = Array(1...threadCount)
        let positions = threadAssignments.map(\.position).sorted()
        guard
            positions == expectedPositions,
            threadAssignments.allSatisfy({ ThreadColorCatalog.contains($0.colorID) })
        else {
            return false
        }
        guard let selectedBraidPresetID else { return true }
        guard let preset = BraidPresetCatalog.preset(for: selectedBraidPresetID) else {
            return false
        }
        return preset.supports(threadCount: threadCount)
            && preset.supports(standKind: standKind)
            && braidTypeName == preset.savedName
    }

    /// Chooses a braid, or none. Either way a braid the app does not handle is let
    /// go of.
    mutating func chooseBraid(_ preset: BraidPreset?) {
        selectedBraidPresetID = preset?.id
        braidTypeName = preset?.savedName ?? KumihimoProject.undecidedBraidName
        unhandledBraid = nil
    }

    /// Takes the braid with all that is its own: **the stand, the thread count, and its
    /// recipe's colours in place of the ones there were**. Nothing for a braid without a
    /// recipe, which the app cannot braid.
    private mutating func start(with preset: BraidPreset) {
        guard let recipe = BraidMethodCatalog.recipe(for: preset.id), let stand = preset.standKind else {
            return
        }
        standKind = stand
        threadCount = recipe.colouring.count
        threadAssignments = recipe.colouring
        normalizeAssignments()
        chooseBraid(preset)
    }

    mutating func setThreadCount(_ newCount: Int) {
        guard Self.supportedThreadCounts.contains(newCount) else { return }
        threadCount = newCount
        normalizeAssignments()
    }

    mutating func setColor(_ colorID: ThreadColorID, at position: Int) {
        guard ThreadColorCatalog.contains(colorID) else { return }
        guard let index = threadAssignments.firstIndex(where: { $0.position == position }) else {
            return
        }
        threadAssignments[index].colorID = colorID
    }

    mutating func normalizeAssignments() {
        let existing = Dictionary(
            threadAssignments.map { ($0.position, $0.colorID) },
            uniquingKeysWith: { first, _ in first }
        )
        threadAssignments = Self.defaultAssignments(count: threadCount).map { assignment in
            guard
                let existingColor = existing[assignment.position],
                ThreadColorCatalog.contains(existingColor)
            else {
                return assignment
            }
            return ThreadAssignment(position: assignment.position, colorID: existingColor)
        }
    }

    private static func defaultAssignments(count: Int) -> [ThreadAssignment] {
        guard count > 0 else { return [] }
        return (1...count).map {
            ThreadAssignment(position: $0, colorID: ThreadColorCatalog.defaultColor.id)
        }
    }
}
