import Foundation
import SwiftData
import Testing
@testable import Kumihimo

/// Task 116: **the editor of a project with its braid lays out every other braid** under
/// the stand, in the project's colours where they fit, and a card tapped is the braid.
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

    /// **Every braid but the one chosen, of every stand and thread count**, in the order of
    /// the list of braids.
    @Test(arguments: BraidPresetCatalog.presets)
    func theCardsAreEveryBraidButTheOneChosen(preset: BraidPreset) {
        let store = ProjectEditorStore(persistence: service, startingWith: preset.id)
        #expect(store.otherBraids == BraidPresetCatalog.fewestThreadsFirst.filter { $0 != preset })
        #expect(store.otherBraids.count == BraidPresetCatalog.presets.count - 1)
    }

    /// The project's colours on a braid of its stand and thread count; **its recipe's own on
    /// one of another**, which they cannot be set on.
    @Test func aCardIsInTheProjectsColoursOnlyWhereTheyFit() throws {
        let store = ProjectEditorStore(persistence: service, startingWith: .yatsuKongoS8)
        store.setColor(Self.blue, at: 3)
        var ofTheSame = 0
        for preset in store.otherBraids {
            let recipe = try #require(BraidMethodCatalog.recipe(for: preset.id))
            if preset.threadCount == 8 && preset.standKind == .round {
                ofTheSame += 1
                #expect(store.colouring(toDraw: preset) == store.draft.threadAssignments, "\(preset.id)")
            } else {
                #expect(store.colouring(toDraw: preset) == recipe.colouring, "\(preset.id)")
            }
        }
        #expect(ofTheSame == 3)
    }

    /// **A card of the same stand and thread count is chosen at once and the colours stay**;
    /// the braid left takes its place among the cards.
    @Test func aCardOfTheSameStandKeepsTheColours() throws {
        let store = ProjectEditorStore(persistence: service, startingWith: .yatsuKongoS8)
        store.setColor(Self.blue, at: 3)
        let colours = store.draft.threadAssignments
        let kaku = try #require(store.otherBraids.first { $0.id == .kakuYatsu8 })

        store.requestBraid(kaku)
        #expect(!store.showsBraidChangeConfirmation)
        #expect(store.selectedBraidPreset == kaku)
        #expect(store.draft.threadAssignments == colours)
        #expect(store.otherBraids == BraidPresetCatalog.fewestThreadsFirst.filter { $0 != kaku })
    }

    /// **A card of another thread count or stand asks first**, and then brings its own
    /// colours.
    @Test func aCardOfAnotherStandAsksAndBringsItsOwnColours() throws {
        let store = ProjectEditorStore(persistence: service, startingWith: .yatsuKongoS8)
        store.setColor(Self.blue, at: 3)
        let hira = try #require(store.otherBraids.first { $0.id == .hiraGenji16 })
        let recipe = try #require(BraidMethodCatalog.recipe(for: hira.id))

        store.requestBraid(hira)
        #expect(store.showsBraidChangeConfirmation && store.selectedBraidPreset == BraidPresetCatalog.yatsuKongoS)
        store.confirmBraidChange()
        #expect(store.selectedBraidPreset == hira)
        #expect(store.draft.threadAssignments == recipe.colouring.sorted { $0.position < $1.position })
        #expect(store.otherBraids.contains(BraidPresetCatalog.yatsuKongoS))
        #expect(!store.otherBraids.contains(hira))
    }
}
