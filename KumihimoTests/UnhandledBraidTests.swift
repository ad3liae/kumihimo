import Foundation
import SwiftData
import Testing
@testable import Kumihimo

/// Task 098: **a project saved with a braid the app has let go of** — 十二金剛組 S
/// and Z, 十六金剛組 S and Z — opens, says so, and loses nothing until another
/// choice is made. 返し組 was one of them until Task 113 brought it back
/// (`YatsuKongoGaeshiTests`), and 江戸八つ組 until Task 123 (`EdoYatsuTests`).
@MainActor
struct UnhandledBraidTests {
    struct LetGo: Sendable, CustomTestStringConvertible {
        let key: String
        let name: String
        let threadCount: Int
        var testDescription: String { key }
    }

    /// The keys and names the app saved until Task 098.
    nonisolated static let letGo = [
        LetGo(key: "juni-kongo-s-12", name: "十二金剛S", threadCount: 12),
        LetGo(key: "juni-kongo-z-12", name: "十二金剛Z", threadCount: 12),
        LetGo(key: "juroku-kongo-s-16", name: "十六金剛S", threadCount: 16),
        LetGo(key: "juroku-kongo-z-16", name: "十六金剛Z", threadCount: 16),
    ]

    private static func colours(_ count: Int) -> [ThreadAssignment] {
        (1...count).map { ThreadAssignment(position: $0, colorID: ThreadColorCatalog.colors[$0].id) }
    }

    /// A project opened in the editor, and the store it was saved in — **held for as
    /// long as the editor is**: a context does not keep its container.
    private struct Opened {
        let container: ModelContainer
        let editor: ProjectEditorStore
        let id: UUID

        @MainActor func saved() throws -> KumihimoProject {
            container.mainContext.rollback()
            return try #require(
                try ProjectEditorPersistenceService(context: container.mainContext).load(id: id)
            )
        }
    }

    private func open(_ braid: LetGo) throws -> Opened {
        let container = try ModelContainer(
            for: KumihimoProject.self,
            configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        let id = UUID()
        container.mainContext.insert(KumihimoProject(
            id: id, name: "前の版の作品", braidTypeName: braid.name, selectedBraidRecipeID: braid.key,
            threadCount: braid.threadCount, threadAssignments: Self.colours(braid.threadCount)
        ))
        try container.mainContext.save()
        let service = ProjectEditorPersistenceService(context: container.mainContext)
        return Opened(
            container: container, editor: ProjectEditorStore(persistence: service, projectID: id), id: id
        )
    }

    @Test(arguments: letGo)
    func itOpensAndSaysWhichBraidItWas(_ braid: LetGo) throws {
        let opened = try open(braid)
        let store = opened.editor
        #expect(!store.hasLoadError)
        #expect(store.draft.unhandledBraid == .init(key: braid.key, name: braid.name))
        #expect(store.draft.selectedBraidPresetID == nil)
        // The card for no braid is not the one chosen.
        #expect(!store.draft.hasNoBraid)
        #expect(store.draft.threadAssignments == Self.colours(braid.threadCount))
        #expect(!store.hasUnsavedChanges)
        #expect(try opened.saved().braidDisplayName == braid.name)
        // Nothing shows it as a braid the app has.
        #expect(!store.availableBraidPresets.contains { $0.id.rawValue == braid.key })
    }

    /// **Saved again with a colour changed, it is still that braid.**
    @Test(arguments: letGo)
    func savingAgainKeepsTheBraid(_ braid: LetGo) throws {
        let opened = try open(braid)
        let store = opened.editor
        store.selectedThreadPosition = 1
        store.selectColor(ThreadColorID(rawValue: "amerry-f-513"))
        #expect(store.canOverwrite)
        store.overwrite()
        #expect(!store.showsSaveError && !store.hasUnsavedChanges)
        let project = try opened.saved()
        #expect(project.selectedBraidRecipeID == braid.key)
        #expect(project.braidTypeName == braid.name)
        #expect(project.threadCount == braid.threadCount)
        #expect(project.threadAssignments.first?.colorID.rawValue == "amerry-f-513")
        #expect(store.draft.unhandledBraid?.key == braid.key)
    }

    /// Choosing another braid, or none, lets go of it; so does changing the stand or
    /// the thread count. **Worked on 十六金剛組 S**, of as many threads as braids the
    /// app has: until Task 123 on 江戸八つ組.
    @Test func anotherChoiceLetsGoOfIt() throws {
        let sixteen = Self.letGo[2]
        #expect(sixteen.threadCount == 16)
        let choices: [(ProjectEditorStore) -> Void] = [
            { $0.selectBraidPreset(.maruGenji16) },
            { $0.selectBraidPreset(nil) },
            { $0.selectStandKind(.square) },
            { $0.requestThreadCount(8); $0.confirmThreadCountReduction() },
            { $0.requestThreadCount(4); $0.confirmThreadCountReduction() },
        ]
        for (index, choose) in choices.enumerated() {
            let opened = try open(sixteen)
            let store = opened.editor
            choose(store)
            #expect(store.draft.unhandledBraid == nil, "\(index)")
            store.overwrite()
            let project = try opened.saved()
            #expect(project.selectedBraidRecipeID == (index == 0 ? "maru-genji-16" : nil), "\(index)")
            #expect(project.braidTypeName == (index == 0 ? "丸源氏" : KumihimoProject.undecidedBraidName))
        }
        // Asked to reduce and thought better of it: nothing changes.
        let opened = try open(sixteen)
        let store = opened.editor
        store.requestThreadCount(4)
        store.cancelThreadCountReduction()
        #expect(try opened.saved().selectedBraidRecipeID == sixteen.key)
        #expect(store.draft.unhandledBraid?.key == sixteen.key && !store.hasUnsavedChanges)
    }

    // MARK: Twelve threads

    /// **4, 8, 12 and 16 are offered** — the counts there are braids for, twelve again since
    /// 江戸源氏組 (Task 126) — and no other can be asked for.
    @Test func theCountsOfferedAreTheOnesWithBraids() throws {
        #expect(ProjectDraft.supportedThreadCounts == [4, 8, 12, 16])
        for count in ProjectDraft.supportedThreadCounts {
            #expect(!BraidPresetCatalog.availablePresets(threadCount: count).isEmpty)
        }
        let container = try ModelContainer(
            for: KumihimoProject.self,
            configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        let store = ProjectEditorStore(
            persistence: ProjectEditorPersistenceService(context: container.mainContext)
        )
        #expect(store.threadCountChoices == [4, 8, 12, 16])
        store.requestThreadCount(10)
        #expect(store.draft.threadCount == 4 && store.selectedThreadCount == 4)
        store.requestThreadCount(12)
        #expect(store.draft.threadCount == 12 && store.selectedThreadCount == 12)
    }

    /// **A project of twelve saved with a braid let go of is offered the three of twelve and has
    /// chosen none** (Task 126, Task 127, Task 128); changed to another count, it is saved with that.
    @Test func aProjectOfTwelveIsOfferedTheBraidsOfTwelveAndHasChosenNone() throws {
        let opened = try open(Self.letGo[0])
        let store = opened.editor
        #expect(store.threadCountChoices == [4, 8, 12, 16])
        #expect(store.selectedThreadCount == 12)
        #expect(store.availableBraidPresets.map(\.id) == [.edoGenji12, .juniHirakara12, .ayasugi12])
        #expect(store.draft.selectedBraidPresetID == nil && store.draft.unhandledBraid?.key == Self.letGo[0].key)
        store.requestThreadCount(16)
        #expect(store.draft.threadCount == 16)
        store.overwrite()
        #expect(try opened.saved().threadCount == 16)
    }

    @Test func theCardSaysItIsNotHandledNow() {
        #expect(ProjectEditorStrings.unhandledBraidMessage.hasPrefix("この組みは今は扱っていません。"))
    }
}
