import Foundation
import SwiftData
import Testing
@testable import Kumihimo

/// Task 098: **a project saved with a braid the app does not have** opens, says so, and
/// loses nothing until another choice is made.
///
/// **Every braid Task 098 let go of is back** (十二金剛組 S and Z the last, Task 130), and this
/// stays for the next one: worked on keys no braid has or had. That the braids that came back
/// open as themselves is `YatsuKongoGaeshiTests`, `EdoYatsuTests`, `JurokuKongoTests` and
/// `JuniKongoTests`.
@MainActor
struct UnhandledBraidTests {
    struct LetGo: Sendable, CustomTestStringConvertible {
        let key: String
        let name: String
        let threadCount: Int
        var testDescription: String { key }
    }

    /// Keys and names of no braid, as a version with more braids would have saved them.
    nonisolated static let letGo = [
        LetGo(key: "no-such-braid-12", name: "もう無い組み", threadCount: 12),
        LetGo(key: "no-such-braid-16", name: "もう無い組みZ", threadCount: 16),
    ]

    /// **The examples are of what they stand for**: no braid the app has is read from them.
    @Test(arguments: letGo)
    func theExampleIsNoBraidOfTheApps(_ braid: LetGo) {
        #expect(BraidSavedBraid.recipe(fromSaved: braid.key) == nil)
        #expect(!BraidPresetCatalog.presets.contains { $0.id.rawValue == braid.key || $0.savedName == braid.name })
    }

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
    /// the thread count. **Worked on the one of twelve threads**, as many as
    /// braids the app has.
    @Test func anotherChoiceLetsGoOfIt() throws {
        let twelve = Self.letGo[0]
        #expect(twelve.threadCount == 12)
        let choices: [(ProjectEditorStore) -> Void] = [
            { $0.selectBraidPreset(.edoGenji12) },
            { $0.selectBraidPreset(nil) },
            { $0.selectStandKind(.square) },
            { $0.requestThreadCount(8); $0.confirmThreadCountReduction() },
            { $0.requestThreadCount(4); $0.confirmThreadCountReduction() },
        ]
        for (index, choose) in choices.enumerated() {
            let opened = try open(twelve)
            let store = opened.editor
            choose(store)
            #expect(store.draft.unhandledBraid == nil, "\(index)")
            store.overwrite()
            let project = try opened.saved()
            #expect(project.selectedBraidRecipeID == (index == 0 ? "edo-genji-12" : nil), "\(index)")
            #expect(project.braidTypeName == (index == 0 ? "江戸源氏" : KumihimoProject.undecidedBraidName))
        }
        // Asked to reduce and thought better of it: nothing changes.
        let opened = try open(twelve)
        let store = opened.editor
        store.requestThreadCount(4)
        store.cancelThreadCountReduction()
        #expect(try opened.saved().selectedBraidRecipeID == twelve.key)
        #expect(store.draft.unhandledBraid?.key == twelve.key && !store.hasUnsavedChanges)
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

    /// **A project of twelve saved with a braid let go of is offered the five of twelve and has
    /// chosen none** (Task 126, Task 127, Task 128, Task 130); changed to another count, it is saved with that.
    @Test func aProjectOfTwelveIsOfferedTheBraidsOfTwelveAndHasChosenNone() throws {
        let opened = try open(Self.letGo[0])
        let store = opened.editor
        #expect(store.threadCountChoices == [4, 8, 12, 16])
        #expect(store.selectedThreadCount == 12)
        #expect(store.availableBraidPresets.map(\.id) == [.edoGenji12, .juniHirakara12, .ayasugi12, .juniKongoS12, .juniKongoZ12, .juniKongoGaeshi12])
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
