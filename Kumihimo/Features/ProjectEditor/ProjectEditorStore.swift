import Foundation
import Observation

@MainActor
@Observable
final class ProjectEditorStore {
    enum SimulationResultsState: Equatable {
        case available
        case calculating
        case failed
    }

    enum NameSheetPurpose: Hashable, Identifiable {
        case newProject
        case duplicate

        var id: Self { self }
    }

    enum PendingSave {
        case newProject(String)
        case overwrite
        case duplicate(String)
    }

    private(set) var draft: ProjectDraft {
        didSet { clearHighlight() }
    }
    private(set) var currentProjectID: UUID?
    private(set) var currentCreatedAt: Date?
    private(set) var isLoading = false
    private(set) var hasLoadError = false
    private(set) var isSaving = false
    private(set) var baseline: ProjectDraft?
    private(set) var selectedThreadCount: Int

    var nameSheetPurpose: NameSheetPurpose?
    var proposedName = ""
    /// The thread whose colour is being chosen: the sheet of colours is open while there is one.
    var selectedThreadPosition: Int? {
        didSet { if selectedThreadPosition != nil { clearHighlight() } }
    }
    /// The colour whose threads are shown on the stand and the solid, from its row in the
    /// list of colours (Task 119). **Apart from `selectedThreadPosition`**, which opens the
    /// colours: this is only looked at, and goes with whatever is done next.
    private(set) var highlightedColorID: ThreadColorID?
    var pendingThreadCount: Int?
    var showsThreadCountReductionConfirmation = false
    var showsSaveError = false
    /// How far the saved project has been braided (Task 108). **No part of the draft**: it
    /// is kept as the braid is braided, and is nothing to save again.
    private(set) var braidingProgress = BraidingProgress.none
    /// The sitting at the stand, while there is one.
    var braiding: BraidingSession?
    /// Asked to braid a saved project that has changed since: it is saved first, so that
    /// there is something to keep the dans in, and that says the colours on the stand.
    private(set) var braidsOnceSaved = false
    var showsSaveBeforeBraiding = false
    var showsKeepError = false
    private var failedToKeep = false
    var simulationResultsState: SimulationResultsState
    /// **The new project opened from a card of another braid** (Task 120), on the screen
    /// after this one; `nil` once that is gone back from. It is nothing of this project's.
    var openedProject: ProjectEditorStore?

    private let persistence: ProjectEditorPersistenceService
    private var pendingSave: PendingSave?

    convenience init(
        persistence: ProjectEditorPersistenceService,
        projectID: UUID? = nil,
        startingWith presetID: BraidPresetID? = nil,
        simulationResultsState: SimulationResultsState = .available
    ) {
        self.init(
            persistence: persistence,
            projectID: projectID,
            initialDraft: presetID.flatMap(BraidPresetCatalog.preset(for:))
                .map(ProjectDraft.init(startingWith:)) ?? ProjectDraft(),
            simulationResultsState: simulationResultsState
        )
    }

    private init(
        persistence: ProjectEditorPersistenceService,
        projectID: UUID?,
        initialDraft: ProjectDraft,
        simulationResultsState: SimulationResultsState
    ) {
        self.persistence = persistence
        self.draft = initialDraft
        self.selectedThreadCount = initialDraft.threadCount
        self.simulationResultsState = simulationResultsState
        currentProjectID = projectID

        if projectID != nil {
            load()
        }
    }

    var isExistingProject: Bool { currentProjectID != nil }

    var navigationTitle: String {
        if hasLoadError {
            return ProjectEditorStrings.loadErrorTitle
        }
        return isExistingProject ? draft.name : ProjectEditorStrings.newProjectTitle
    }

    var showsSaveToolbar: Bool {
        !isLoading && !hasLoadError
    }

    /// Whether the stand and the thread count are the user's to choose (Task 121): a braid
    /// says its own. None is one the app does not handle too.
    var choosesStandAndThreadCount: Bool {
        showsSaveToolbar && selectedBraidPreset == nil
    }

    var hasUnsavedChanges: Bool {
        guard let baseline else { return true }
        return draft != baseline
    }

    var canSave: Bool {
        draft.hasValidAssignments && !isSaving && !hasLoadError
    }

    var canOverwrite: Bool {
        canSave && isExistingProject && hasUnsavedChanges
    }

    /// The braid the project is of, or `nil` with none chosen, or one the app does not
    /// handle. **What the editor is laid out by** (Task 107).
    var selectedBraidPreset: BraidPreset? {
        draft.selectedBraidPresetID.flatMap(BraidPresetCatalog.preset(for:))
    }

    /// **The other braids of the project's stand and thread count** (Task 116): the cards
    /// under the stand, to find the colours and the pattern by. Each can be braided as the
    /// project is, in its colours. The project's own is not among them.
    var otherBraids: [BraidPreset] {
        availableBraidPresets.filter { $0.id != draft.selectedBraidPresetID }
    }

    var availableBraidPresets: [BraidPreset] {
        BraidPresetCatalog.availablePresets(
            threadCount: draft.threadCount,
            standKind: draft.standKind
        )
    }

    /// What the thread count's menu lists: what the app offers, and the project's
    /// own count when it was saved with another.
    var threadCountChoices: [Int] {
        Set(ProjectDraft.supportedThreadCounts + [draft.threadCount]).sorted()
    }

    var isProposedNameValid: Bool {
        !proposedName.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }

    func load() {
        guard let currentProjectID else { return }
        isLoading = true
        hasLoadError = false
        do {
            guard let project = try persistence.load(id: currentProjectID) else {
                throw ProjectEditorPersistenceError.projectNotFound
            }
            adopt(project)
        } catch {
            hasLoadError = true
        }
        isLoading = false
    }

    func presentNewSaveSheet() {
        proposedName = draft.trimmedName
        nameSheetPurpose = .newProject
    }

    func presentDuplicateSaveSheet() {
        proposedName = ProjectEditorStrings.copyName(from: draft.name)
        nameSheetPurpose = .duplicate
    }

    func dismissNameSheet() {
        nameSheetPurpose = nil
    }

    func submitNameSheet() {
        guard isProposedNameValid, let purpose = nameSheetPurpose else { return }
        let trimmedName = proposedName.trimmingCharacters(in: .whitespacesAndNewlines)
        switch purpose {
        case .newProject:
            perform(.newProject(trimmedName))
        case .duplicate:
            perform(.duplicate(trimmedName))
        }
    }

    func overwrite() {
        perform(.overwrite)
    }

    func retrySave() {
        guard let pendingSave else { return }
        showsSaveError = false
        perform(pendingSave)
    }

    func requestThreadCount(_ count: Int) {
        guard ProjectDraft.supportedThreadCounts.contains(count), count != selectedThreadCount else {
            return
        }
        selectedThreadCount = count
        if count < draft.threadCount {
            pendingThreadCount = count
            showsThreadCountReductionConfirmation = true
        } else {
            applyThreadCount(count)
        }
    }

    func confirmThreadCountReduction() {
        guard let pendingThreadCount else {
            showsThreadCountReductionConfirmation = false
            selectedThreadCount = draft.threadCount
            return
        }
        showsThreadCountReductionConfirmation = false
        self.pendingThreadCount = nil
        applyThreadCount(pendingThreadCount)
    }

    func cancelThreadCountReduction() {
        pendingThreadCount = nil
        selectedThreadCount = draft.threadCount
        showsThreadCountReductionConfirmation = false
    }

    /// Changes the stand. **A braid the new stand does not offer is unselected and
    /// the colours stay**, the same as changing the thread count.
    func selectStandKind(_ kind: BraidStandKind) {
        guard kind != draft.standKind else { return }
        draft.standKind = kind
        clearBraidPresetIfUnavailable()
    }

    // MARK: The colours used

    /// The project's colours, how many threads of each and where (Task 119).
    var colorUses: [ThreadColorUse] {
        ThreadColorUse.uses(in: draft.threadAssignments)
    }

    /// The places of the colour highlighted; none when none is.
    var highlightedPlaces: Set<Int> {
        Set(colorUses.first { $0.id == highlightedColorID }?.places ?? [])
    }

    /// A row of the list tapped: its colour is shown, and tapped again no longer is.
    func toggleHighlight(of colorID: ThreadColorID) {
        highlightedColorID = highlightedColorID == colorID ? nil : colorID
    }

    func clearHighlight() {
        // Nothing is written where nothing changes, so nothing is drawn again for it.
        if highlightedColorID != nil { highlightedColorID = nil }
    }

    func selectColor(_ colorID: ThreadColorID) {
        guard let selectedThreadPosition else { return }
        self.selectedThreadPosition = nil
        setColor(colorID, at: selectedThreadPosition)
    }

    /// Colours a thread of the draft, whatever the board has selected: the braid's
    /// detail keeps its own selection (Task 106).
    func setColor(_ colorID: ThreadColorID, at position: Int) {
        draft.setColor(colorID, at: position)
    }

    func selectBraidPreset(_ id: BraidPresetID?) {
        guard let id else {
            draft.chooseBraid(nil)
            return
        }
        guard
            let preset = BraidPresetCatalog.preset(for: id),
            preset.supports(threadCount: draft.threadCount),
            preset.supports(standKind: draft.standKind)
        else {
            return
        }
        draft.chooseBraid(preset)
    }

    /// Opens a new project of another braid, in this one's colours (Task 120). **This one
    /// stays as it is**, saved or not: the new one is another project once it is saved.
    func openNewProject(of preset: BraidPreset) {
        // A second tap while the first is still bringing its screen in.
        guard openedProject == nil else { return }
        openedProject = ProjectEditorStore(
            persistence: persistence,
            projectID: nil,
            initialDraft: ProjectDraft(startingWith: preset, inColorsOf: draft),
            simulationResultsState: simulationResultsState
        )
    }

    // MARK: Braiding

    /// Braids the project. **One never saved is braided at once, its name not asked**
    /// (Task 116), and how far it comes is not kept: closed, it begins again. A saved one
    /// that has changed since is saved first, so that its dans are kept with what is braided.
    func requestBraiding() {
        guard selectedBraidPreset != nil else { return }
        clearHighlight()
        if isExistingProject && hasUnsavedChanges {
            showsSaveBeforeBraiding = true
        } else {
            beginBraiding()
        }
    }


    func overwriteAndBraid() {
        overwrite()
        beginBraiding()
    }

    func saveAsAndBraid() {
        braidsOnceSaved = true
        presentDuplicateSaveSheet()
    }

    /// The name sheet has left the screen: saved, or given up.
    func nameSheetHasGone() {
        if braidsOnceSaved { beginBraiding() }
        braidsOnceSaved = false
    }

    /// The braiding has left the screen. **A count that could not be kept is said now**,
    /// not over the stand.
    func braidingHasGone() {
        showsKeepError = failedToKeep
    }

    func keepBraidingAgain() {
        keep(braidingProgress)
        showsKeepError = failedToKeep
    }

    /// A saved project only as it was saved, and from where it came to. **One never saved
    /// from the start, with nothing kept**: there is no project to keep it in (Task 116).
    private func beginBraiding() {
        guard let recipe = selectedBraidPreset.flatMap({ BraidMethodCatalog.recipe(for: $0.id) }) else {
            return
        }
        guard isExistingProject else {
            braiding = BraidingSession(
                recipe: recipe, assignments: draft.threadAssignments, progress: .none, keep: { _ in }
            )
            return
        }
        guard !hasUnsavedChanges else { return }
        braiding = BraidingSession(
            recipe: recipe, assignments: draft.threadAssignments, progress: braidingProgress,
            keep: { [weak self] in self?.keep($0) }
        )
    }

    private func keep(_ progress: BraidingProgress) {
        braidingProgress = progress
        guard let currentProjectID else { return }
        do {
            try persistence.keep(progress, of: currentProjectID)
            failedToKeep = false
        } catch {
            failedToKeep = true
        }
    }

    private func applyThreadCount(_ count: Int) {
        selectedThreadCount = count
        draft.setThreadCount(count)
        clearBraidPresetIfUnavailable()
    }

    /// **A braid the app does not handle goes with the first change of count or
    /// stand**: what it was braided with is no longer what the project has.
    private func clearBraidPresetIfUnavailable() {
        guard !availableBraidPresets.contains(where: { $0.id == draft.selectedBraidPresetID }) else {
            return
        }
        selectBraidPreset(nil)
    }

    private func perform(_ save: PendingSave) {
        guard canSave else { return }
        pendingSave = save
        isSaving = true
        defer { isSaving = false }

        do {
            let project: KumihimoProject
            switch save {
            case .newProject(let name), .duplicate(let name):
                project = try persistence.create(from: draft, name: name)
            case .overwrite:
                guard let currentProjectID else {
                    throw ProjectEditorPersistenceError.projectNotFound
                }
                project = try persistence.overwrite(id: currentProjectID, from: draft)
            }
            adopt(project)
            nameSheetPurpose = nil
            pendingSave = nil
            showsSaveError = false
        } catch {
            showsSaveError = true
        }
    }

    private func adopt(_ project: KumihimoProject) {
        let savedDraft = ProjectDraft(project: project)
        currentProjectID = project.id
        currentCreatedAt = project.createdAt
        draft = savedDraft
        selectedThreadCount = savedDraft.threadCount
        baseline = savedDraft
        braidingProgress = project.braidingProgress
    }
}

/// One editor is another only if it is the same one: what a navigation stack tells the
/// project opened from a card by (Task 120).
extension ProjectEditorStore: Hashable {
    nonisolated static func == (lhs: ProjectEditorStore, rhs: ProjectEditorStore) -> Bool {
        lhs === rhs
    }

    nonisolated func hash(into hasher: inout Hasher) {
        hasher.combine(ObjectIdentifier(self))
    }
}
