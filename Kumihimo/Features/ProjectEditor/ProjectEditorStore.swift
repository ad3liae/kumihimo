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

    private(set) var draft: ProjectDraft
    private(set) var currentProjectID: UUID?
    private(set) var currentCreatedAt: Date?
    private(set) var isLoading = false
    private(set) var hasLoadError = false
    private(set) var isSaving = false
    private(set) var baseline: ProjectDraft?
    private(set) var selectedThreadCount: Int

    var nameSheetPurpose: NameSheetPurpose?
    var proposedName = ""
    var selectedThreadPosition: Int?
    var pendingThreadCount: Int?
    var showsThreadCountReductionConfirmation = false
    /// A braid of another thread count or stand, waiting to be confirmed: it takes the
    /// colours there are with it (Task 107).
    private(set) var pendingBraid: BraidPreset?
    var showsBraidChangeConfirmation = false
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

    private let persistence: ProjectEditorPersistenceService
    private var pendingSave: PendingSave?

    init(
        persistence: ProjectEditorPersistenceService,
        projectID: UUID? = nil,
        startingWith presetID: BraidPresetID? = nil,
        simulationResultsState: SimulationResultsState = .available
    ) {
        let initialDraft = presetID.flatMap(BraidPresetCatalog.preset(for:))
            .map(ProjectDraft.init(startingWith:)) ?? ProjectDraft()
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

    /// **Every other braid there is**, as the list of braids orders them (Task 116): the
    /// cards under the stand, to find the colours and the pattern by. The one chosen now
    /// is not among them; the one chosen before it is.
    var otherBraids: [BraidPreset] {
        BraidPresetCatalog.fewestThreadsFirst.filter { $0.id != draft.selectedBraidPresetID }
    }

    /// The colours a braid's card is drawn in: **the project's, where the braid takes
    /// them** — the same stand and thread count —, and its recipe's own where it does not.
    func colouring(toDraw preset: BraidPreset) -> [ThreadAssignment] {
        guard !draft.takes(preset), let recipe = BraidMethodCatalog.recipe(for: preset.id) else {
            return draft.threadAssignments
        }
        return recipe.colouring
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

    /// Chooses any braid there is (Task 107). **The colours stay with one of the same
    /// stand and thread count**; another has to be confirmed first, because it brings its
    /// own in their place.
    func requestBraid(_ preset: BraidPreset) {
        if draft.takes(preset) {
            selectBraidPreset(preset.id)
        } else {
            pendingBraid = preset
            showsBraidChangeConfirmation = true
        }
    }

    func confirmBraidChange() {
        if let pendingBraid {
            draft.startAgain(with: pendingBraid)
            selectedThreadCount = draft.threadCount
            selectedThreadPosition = nil
        }
        cancelBraidChange()
    }

    func cancelBraidChange() {
        pendingBraid = nil
        showsBraidChangeConfirmation = false
    }

    // MARK: Braiding

    /// Braids the project. **One never saved is braided at once, its name not asked**
    /// (Task 116), and how far it comes is not kept: closed, it begins again. A saved one
    /// that has changed since is saved first, so that its dans are kept with what is braided.
    func requestBraiding() {
        guard selectedBraidPreset != nil else { return }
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
