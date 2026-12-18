import Foundation
import SwiftData
import Testing
@testable import Kumihimo

/// Task 116: **the editor of a project with its braid lays out the other braids of its
/// stand and thread count** under the stand, in the project's colours, and a card tapped
/// is the braid.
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

    /// How many there are beside a braid: three of eight threads and of sixteen, and
    /// **none of four**, where the editor says so in place of the cards.
    @Test func theOneBraidOfFourThreadsHasNoOthers() {
        func others(of id: BraidPresetID) -> Int {
            ProjectEditorStore(persistence: service, startingWith: id).otherBraids.count
        }
        #expect(others(of: .maruYotsu4) == 0)
        #expect(others(of: .yatsuKongoS8) == 3)
        #expect(others(of: .maruGenji16) == 3)
    }

    /// **A card is chosen at once and the colours stay**; the braid left takes its place
    /// among the cards.
    @Test func aCardKeepsTheColours() throws {
        let store = ProjectEditorStore(persistence: service, startingWith: .yatsuKongoS8)
        store.setColor(Self.blue, at: 3)
        let colours = store.draft.threadAssignments
        let kaku = try #require(store.otherBraids.first { $0.id == .kakuYatsu8 })

        store.selectBraidPreset(kaku.id)
        #expect(!store.showsBraidChangeConfirmation)
        #expect(store.selectedBraidPreset == kaku)
        #expect(store.draft.threadAssignments == colours)
        #expect(store.otherBraids.contains(BraidPresetCatalog.yatsuKongoS))
        #expect(!store.otherBraids.contains(kaku))
    }

    /// **A braid of another thread count, from the list of every braid, brings the cards of
    /// its own stand and thread count.**
    @Test func aBraidOfAnotherThreadCountBringsItsOwnCards() {
        let store = ProjectEditorStore(persistence: service, startingWith: .yatsuKongoS8)
        store.requestBraid(BraidPresetCatalog.hiraGenji)
        #expect(store.showsBraidChangeConfirmation)
        store.confirmBraidChange()
        #expect(store.selectedBraidPreset == BraidPresetCatalog.hiraGenji)
        #expect(store.otherBraids.contains(BraidPresetCatalog.maruGenji))
        #expect(store.otherBraids.allSatisfy { $0.threadCount == 16 })
    }
}
