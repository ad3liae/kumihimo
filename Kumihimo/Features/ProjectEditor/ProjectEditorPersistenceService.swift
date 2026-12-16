import Foundation
import SwiftData

@MainActor
struct ProjectEditorPersistenceService {
    typealias DateProvider = @MainActor () -> Date
    typealias IdentifierProvider = @MainActor () -> UUID

    private let context: ModelContext
    private let now: DateProvider
    private let makeIdentifier: IdentifierProvider

    init(
        context: ModelContext,
        now: @escaping DateProvider = { .now },
        makeIdentifier: @escaping IdentifierProvider = { UUID() }
    ) {
        self.context = context
        self.now = now
        self.makeIdentifier = makeIdentifier
    }

    func load(id: UUID) throws -> KumihimoProject? {
        var descriptor = FetchDescriptor<KumihimoProject>(
            predicate: #Predicate { project in
                project.id == id
            }
        )
        descriptor.fetchLimit = 1
        guard let project = try context.fetch(descriptor).first else {
            return nil
        }
        try validate(project)
        return project
    }

    func create(from draft: ProjectDraft, name: String) throws -> KumihimoProject {
        try validate(draft)
        let timestamp = now()
        let project = KumihimoProject(
            id: makeIdentifier(),
            name: name,
            braidTypeName: draft.braidTypeName,
            selectedBraidRecipeID: draft.savedBraidKey,
            threadCount: draft.threadCount,
            standKind: draft.standKind,
            threadAssignments: draft.threadAssignments,
            thumbnailData: thumbnail(of: draft),
            createdAt: timestamp,
            updatedAt: timestamp
        )
        context.insert(project)
        try saveOrRollback()
        return project
    }

    func overwrite(id: UUID, from draft: ProjectDraft) throws -> KumihimoProject {
        try validate(draft)
        guard let project = try load(id: id) else {
            throw ProjectEditorPersistenceError.projectNotFound
        }

        // What was braided was the other braid.
        if project.braidPresetID != draft.selectedBraidPresetID {
            project.braidingProgress = .none
        }
        project.name = draft.trimmedName
        project.braidTypeName = draft.braidTypeName
        project.selectedBraidRecipeID = draft.savedBraidKey
        project.threadCount = draft.threadCount
        project.standKind = draft.standKind
        project.threadAssignments = draft.threadAssignments
        project.thumbnailData = thumbnail(of: draft)
        project.updatedAt = now()
        try saveOrRollback()
        return project
    }

    /// **Only how far it has been braided** (Task 108): the project is as it was, so its
    /// `updatedAt`, which the home screen lists it by, stays.
    func keep(_ progress: BraidingProgress, of id: UUID) throws {
        guard let project = try load(id: id) else {
            throw ProjectEditorPersistenceError.projectNotFound
        }
        project.braidingProgress = progress
        try saveOrRollback()
    }

    private func thumbnail(of draft: ProjectDraft) -> Data? {
        ProjectThumbnail.data(
            braid: draft.selectedBraidPresetID, assignments: draft.threadAssignments
        )
    }

    private func validate(_ project: KumihimoProject) throws {
        guard ProjectDraft.savableThreadCounts.contains(project.threadCount) else {
            throw ProjectEditorPersistenceError.invalidProjectData
        }
        // **A braid this build does not carry does not make the project invalid.**
        // The project opens, and the screen says the braid is not handled now.
        // Only a braid this build *does* carry has to agree with what was saved
        // beside it.
        if let presetID = project.braidPresetID {
            guard
                let preset = BraidPresetCatalog.preset(for: presetID),
                preset.supports(threadCount: project.threadCount),
                preset.supports(standKind: project.standKind),
                project.braidTypeName == preset.displayName
            else {
                throw ProjectEditorPersistenceError.invalidProjectData
            }
        }
        do {
            _ = try project.validatedThreadAssignments()
        } catch {
            throw ProjectEditorPersistenceError.invalidProjectData
        }
    }

    private func validate(_ draft: ProjectDraft) throws {
        guard
            ProjectDraft.savableThreadCounts.contains(draft.threadCount),
            draft.hasValidAssignments
        else {
            throw ProjectEditorPersistenceError.invalidProjectData
        }
    }

    private func saveOrRollback() throws {
        do {
            try context.save()
        } catch {
            context.rollback()
            throw error
        }
    }
}

enum ProjectEditorPersistenceError: Error, Equatable {
    case projectNotFound
    case invalidProjectData
}
