import Foundation
import SwiftData
import Testing
@testable import Kumihimo

/// Task 116: **the editor of a project with its braid lays out the other braids of its
/// stand and thread count** under the stand, in the project's colours. A card tapped opens a
/// new project of that braid, and this one stays as it is (Task 120).
@MainActor
struct OtherBraidsTests {
    private let container: ModelContainer
    private var service: ProjectEditorPersistenceService {
        ProjectEditorPersistenceService(context: container.mainContext)
    }

    private static let blue = ThreadColorID(rawValue: "amerry-f-513")

    init() throws {
        container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
    }

    /// **Every braid the project can be braided as with nothing changed, but the one
    /// chosen**, in the order of the list of braids; and none of another stand or thread
    /// count.
    @Test(arguments: BraidPresetCatalog.presets)
    func theCardsAreTheOtherBraidsOfTheSameStandAndThreadCount(preset: BraidPreset) {
        let store = ProjectEditorStore(persistence: service, startingWith: preset.id)
        #expect(store.otherBraids == BraidPresetCatalog.fewestThreadsFirst.filter {
            $0 != preset && $0.threadCount == preset.threadCount && $0.standKind == preset.standKind
        })
    }

    /// How many there are beside a braid: nine of eight threads, seven of sixteen, four of
    /// twelve, and **none of four**, where the editor leaves the section out.
    @Test func theOnlyBraidOfItsThreadCountHasNoOthers() {
        func others(of id: BraidPresetID) -> Int {
            ProjectEditorStore(persistence: service, startingWith: id).otherBraids.count
        }
        #expect(others(of: .maruYotsu4) == 0)
        #expect(others(of: .edoGenji12) == 4)
        #expect(others(of: .yatsuKongoS8) == 9)
        #expect(others(of: .maruGenji16) == 7)
    }

    /// **A card tapped leaves the project as it was**, never saved or saved, and opens a new
    /// one of the card's braid in its colours.
    @Test(arguments: [false, true])
    func aCardOpensANewProjectAndLeavesThisOne(isSaved: Bool) throws {
        let store = ProjectEditorStore(persistence: service, startingWith: .yatsuKongoS8)
        store.setColor(Self.blue, at: 3)
        if isSaved { save(store, as: "もと") }
        // Not yet written over the saved one, and to stay so.
        store.setColor(Self.blue, at: 5)
        store.toggleHighlight(of: Self.blue)
        let draft = store.draft
        let saved = try projects()
        let kaku = try #require(store.otherBraids.first { $0.id == .kakuYatsu8 })

        store.openNewProject(of: kaku)
        let opened = try #require(store.openedProject)
        #expect(opened.selectedBraidPreset == kaku)
        #expect(opened.draft.threadAssignments == draft.threadAssignments)
        #expect(!opened.isExistingProject)
        #expect(opened.navigationTitle == ProjectEditorStrings.newProjectTitle)

        #expect(store.draft == draft)
        #expect(store.highlightedPlaces == [3, 5])
        #expect(store.isExistingProject == isSaved)
        #expect(try projects() == saved)
    }

    /// **In this project's colours where the braid is of its stand and as many threads**, and
    /// in its recipe's own where it is not. No card is of another stand or count now.
    @Test(arguments: BraidPresetCatalog.presets)
    func theNewProjectIsInTheseColoursWhereTheyFit(preset: BraidPreset) {
        var draft = ProjectDraft(startingWith: BraidPresetCatalog.yatsuKongoS)
        draft.setColor(Self.blue, at: 3)
        let fits = preset.threadCount == draft.threadCount && preset.standKind == draft.standKind

        let new = ProjectDraft(startingWith: preset, inColorsOf: draft)
        #expect(new.selectedBraidPresetID == preset.id)
        #expect(new.standKind == preset.standKind)
        #expect(new.threadCount == preset.threadCount)
        #expect(new.threadAssignments == (
            fits ? draft : ProjectDraft(startingWith: preset)
        ).threadAssignments)
    }

    /// **Saved, the new one is another project**, and the one it was opened from is as it was
    /// saved.
    @Test func theNewProjectIsSavedAsAnother() throws {
        let store = ProjectEditorStore(persistence: service, startingWith: .yatsuKongoS8)
        save(store, as: "もと")
        let original = try #require(try projects().first)
        let kaku = try #require(store.otherBraids.first { $0.id == .kakuYatsu8 })
        store.openNewProject(of: kaku)
        let opened = try #require(store.openedProject)

        opened.setColor(Self.blue, at: 1)
        save(opened, as: "ためし")
        let saved = try projects()
        #expect(saved.count == 2)
        #expect(saved.contains(original))
        #expect(saved.contains { $0.draft == opened.draft && $0.draft.name == "ためし" })
        #expect(store.draft == original.draft)
    }

    private struct Saved: Equatable {
        let id: UUID
        let updatedAt: Date
        let draft: ProjectDraft
    }

    private func projects() throws -> [Saved] {
        try container.mainContext.fetch(FetchDescriptor<KumihimoProject>())
            .map { Saved(id: $0.id, updatedAt: $0.updatedAt, draft: ProjectDraft(project: $0)) }
            .sorted { $0.id.uuidString < $1.id.uuidString }
    }

    private func save(_ store: ProjectEditorStore, as name: String) {
        store.presentNewSaveSheet()
        store.proposedName = name
        store.submitNameSheet()
    }
}
