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
    }
}
