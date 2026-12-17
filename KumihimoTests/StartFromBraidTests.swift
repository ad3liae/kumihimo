import Foundation
import ImageIO
import SwiftData
import Testing
@testable import Kumihimo

/// Task 107: **a new project starts from a braid**, changing the braid keeps the
/// colours only where they fit, and a project is saved with its picture.
@MainActor
struct StartFromBraidTests {
    private let container: ModelContainer
    private var service: ProjectEditorPersistenceService {
        ProjectEditorPersistenceService(context: container.mainContext)
    }

    init() throws {
        container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
    }

    // MARK: The list

    @Test func theListHasEveryBraidOfTheCatalogueFewestThreadsFirst() throws {
        let listed = BraidPresetCatalog.fewestThreadsFirst
        #expect(listed.map(\.id.rawValue).sorted() == BraidMethodCatalog.recipes.map(\.id).sorted())
        let counts = try listed.map { try #require($0.threadCount) }
        #expect(counts == counts.sorted())
        // Those of as many threads stay in the catalogue's order.
        for count in Set(counts) {
            #expect(listed.filter { $0.threadCount == count }
                    == BraidPresetCatalog.presets.filter { $0.supports(threadCount: count) })
        }
    }

    @Test func aBraidSaysWhatCordItMakes() {
        let shapes = Dictionary(uniqueKeysWithValues: BraidPresetCatalog.presets.map {
            ($0.id.rawValue, $0.cordShape)
        })
        #expect(shapes == [
            "maru-yotsu-4": .round, "yatsu-kongo-s-8": .round, "yatsu-kongo-z-8": .round,
            "yatsu-kongo-gaeshi-8": .round,
            "kaku-yatsu-8": .square, "maru-genji-16": .round, "hira-genji-16": .flat,
            "jyuroku-kongo-nejiri-16": .twistedFlat, "jyuroku-kongo-nejiri-s-16": .twistedFlat,
        ])
    }

    // MARK: Starting

    @Test(arguments: BraidPresetCatalog.presets)
    func aBraidChosenGivesADraftWithItsStandItsThreadsAndItsColours(preset: BraidPreset) throws {
        let recipe = try #require(BraidMethodCatalog.recipe(for: preset.id))
        let store = ProjectEditorStore(persistence: service, startingWith: preset.id)
        #expect(store.draft.selectedBraidPresetID == preset.id)
        #expect(store.draft.braidTypeName == preset.displayName)
        #expect(store.draft.standKind == preset.standKind)
        #expect(store.draft.threadCount == recipe.colouring.count)
        #expect(store.selectedThreadCount == recipe.colouring.count)
        #expect(store.draft.threadAssignments
                == recipe.colouring.sorted { $0.position < $1.position })
        #expect(store.canSave && !store.isExistingProject)
    }

    @Test func startingWithNoBraidIsAsItWas() throws {
        let store = ProjectEditorStore(persistence: service)
        #expect(store.draft == ProjectDraft())
        #expect(store.selectedBraidPreset == nil)
    }

    // MARK: Another braid

    @Test func aBraidOfAsManyThreadsKeepsTheColoursAndDoesNotAsk() throws {
        let store = ProjectEditorStore(persistence: service, startingWith: .yatsuKongoS8)
        store.setColor(Self.blue, at: 3)
        let colours = store.draft.threadAssignments
        store.requestBraid(BraidPresetCatalog.kakuYatsu)
        #expect(store.pendingBraid == nil && !store.showsBraidChangeConfirmation)
        #expect(store.draft.selectedBraidPresetID == .kakuYatsu8)
        #expect(store.draft.threadAssignments == colours)
    }

    @Test func aBraidOfAnotherThreadCountAsksAndThenBringsItsOwnColours() throws {
        let store = ProjectEditorStore(persistence: service, startingWith: .yatsuKongoS8)
        store.setColor(Self.blue, at: 3)
        let before = store.draft
        let sixteen = BraidPresetCatalog.hiraGenji

        store.requestBraid(sixteen)
        #expect(store.showsBraidChangeConfirmation && store.pendingBraid == sixteen)
        #expect(store.draft == before)
        store.cancelBraidChange()
        #expect(!store.showsBraidChangeConfirmation && store.pendingBraid == nil)
        #expect(store.draft == before)

        store.requestBraid(sixteen)
        store.confirmBraidChange()
        #expect(!store.showsBraidChangeConfirmation && store.pendingBraid == nil)
        #expect(store.draft == ProjectDraft(startingWith: sixteen))
        #expect(store.selectedThreadCount == 16)
    }

    // MARK: The saved project

    @Test func savingPutsThePictureOfTheProjectsColoursInIt() throws {
        var draft = ProjectDraft(startingWith: BraidPresetCatalog.maruGenji)
        let project = try service.create(from: draft, name: "見本の配色")
        let first = try #require(project.thumbnailData)
        #expect(try size(of: first) == [ProjectThumbnail.side, ProjectThumbnail.side])

        draft = ProjectDraft(project: project)
        for position in 1...16 { draft.setColor(Self.blue, at: position) }
        let second = try #require(try service.overwrite(id: project.id, from: draft).thumbnailData)
        #expect(second != first)
    }

    /// The stand of its colours for a project with no braid, and for one whose braid
    /// the app does not handle.
    @Test func aProjectWithoutABraidToDrawIsSavedWithItsStand() throws {
        var draft = ProjectDraft(threadCount: 8)
        let plain = try #require(service.create(from: draft, name: "白").thumbnailData)
        draft.setColor(Self.blue, at: 1)
        let coloured = try #require(service.create(from: draft, name: "青").thumbnailData)
        #expect(try size(of: plain) == [ProjectThumbnail.side, ProjectThumbnail.side])
        #expect(plain != coloured)

        let unhandled = KumihimoProject(
            name: "昔の組み方", braidTypeName: "江戸八つ組", selectedBraidRecipeID: "edo-yatsu-8",
            threadCount: 8, threadAssignments: draft.threadAssignments
        )
        let saved = try service.create(from: ProjectDraft(project: unhandled), name: "昔の組み方")
        #expect(saved.thumbnailData == coloured)
        #expect(saved.selectedBraidRecipeID == "edo-yatsu-8")
    }

    /// **Projects saved before Task 107 have no picture**, and some no braid. They
    /// open as they were, and opening one writes nothing.
    @Test(arguments: [nil, "yatsu-kongo-s-8"])
    func aProjectSavedWithoutAPictureOpensAsItWas(recipeID: String?) throws {
        var colours = (1...8).map { ThreadAssignment(position: $0, colorID: ThreadColorCatalog.defaultColor.id) }
        colours[4].colorID = Self.blue
        let name = try recipeID.map { id in
            try #require(BraidPresetCatalog.presets.first { $0.id.rawValue == id }).displayName
        }
        let saved = KumihimoProject(
            name: "前の版の作品", braidTypeName: name ?? KumihimoProject.undecidedBraidName,
            selectedBraidRecipeID: recipeID, threadCount: 8, threadAssignments: colours,
            updatedAt: Date(timeIntervalSince1970: 1_000)
        )
        container.mainContext.insert(saved)
        try container.mainContext.save()

        let store = ProjectEditorStore(persistence: service, projectID: saved.id)
        #expect(!store.hasLoadError && !store.hasUnsavedChanges)
        #expect(store.draft.name == "前の版の作品")
        #expect(store.draft.threadAssignments == colours)
        #expect(store.draft.hasNoBraid == (recipeID == nil))
        #expect(store.selectedBraidPreset?.id.rawValue == recipeID)
        #expect(saved.thumbnailData == nil && !container.mainContext.hasChanges)
    }

    /// **Its picture is painted in the colours it was saved with**, those of the
    /// earlier lists too: each is read as the colour it became (Task 065).
    @Test(arguments: ["maru-genji-16", nil])
    func thePictureOfAnOldProjectIsInItsOwnColours(recipeID: String?) throws {
        func picture(_ even: String, _ odd: String) throws -> Data {
            try #require(ProjectThumbnail.data(
                braid: recipeID.map(BraidPresetID.init(rawValue:)),
                assignments: (1...16).map {
                    ThreadAssignment(
                        position: $0,
                        colorID: ThreadColorID(rawValue: $0.isMultiple(of: 2) ? even : odd)
                    )
                }
            ))
        }
        let blueAndWhite = try picture("amerry-f-513", "amerry-f-501")
        #expect(try picture("blue", "amerry-f-501") == blueAndWhite)
        #expect(try picture("amerry-f-501", "amerry-f-501") != blueAndWhite)
    }

    // MARK: -

    private static let blue = ThreadColorID(rawValue: "amerry-f-513")

    private func size(of png: Data) throws -> [Int] {
        let source = try #require(CGImageSourceCreateWithData(png as CFData, nil))
        let image = try #require(CGImageSourceCreateImageAtIndex(source, 0, nil))
        return [image.width, image.height]
    }
}
