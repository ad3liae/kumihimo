import Foundation
import SwiftData
import Testing
@testable import Kumihimo

/// Task 119: the colours used, how many threads of each and where, under the stand.
struct ThreadColorUseTests {
    private static func stand(_ codes: String...) -> [ThreadAssignment] {
        codes.enumerated().map {
            ThreadAssignment(position: $0.offset + 1, colorID: ThreadColorID(rawValue: "amerry-f-" + $0.element))
        }
    }

    /// **A row a colour, the one of most threads first, and of as many the one nearest
    /// place 1**, whatever their numbers.
    @Test func theColoursAreGatheredMostThreadsFirst() {
        let uses = ThreadColorUse.uses(in: Self.stand("524", "505", "505", "501", "505", "501", "505", "524"))
        #expect(uses.map(\.color.code) == ["505", "524", "501"])
        #expect(uses.map(\.places) == [[2, 3, 5, 7], [1, 8], [4, 6]])
    }

    /// A project saved with a former ID has it in the row of the colour it is drawn in.
    @Test func aFormerColourIsCountedAsTheOneItBecame() {
        var stand = Self.stand("505", "501")
        stand.append(ThreadAssignment(position: 3, colorID: ThreadColorID(rawValue: "pink")))
        #expect(ThreadColorUse.uses(in: stand).map(\.places) == [[1, 3], [2]])
    }

    /// Three places or more that follow one another are taken together; two are not.
    @Test(arguments: [
        ([1, 4, 13, 16], [1...1, 4...4, 13...13, 16...16]),
        ([5, 6, 7, 8], [5...8]),
        ([1, 2, 5, 6, 7, 16], [1...1, 2...2, 5...7, 16...16]),
    ])
    func placesThatFollowOneAnotherAreTakenTogether(places: [Int], runs: [ClosedRange<Int>]) {
        #expect(ThreadColorUse(color: ThreadColorCatalog.defaultColor, places: places).runs == runs)
    }

    // MARK: The words

    private static let mixed = stand(
        "505", "501", "501", "505", "512", "512", "512", "512",
        "501", "501", "501", "501", "505", "501", "501", "505"
    )

    private static var words: [[String]] {
        ThreadColorUse.uses(in: mixed).map {
            [ProjectEditorStrings.colorUsePlaces($0), ProjectEditorStrings.colorUseAccessibilityLabel($0)]
        }
    }

    @Test(.enabled(if: Bundle.main.preferredLocalizations.first == "ja"))
    func aRowReadsInJapanese() {
        #expect(Self.words == [
            ["場所 2・3・9〜12・14・15", "501 オフホワイト、8本、場所 2、3、9から12、14、15"],
            ["場所 1・4・13・16", "505 ローズ、4本、場所 1、4、13、16"],
            ["場所 5〜8", "512 水色、4本、場所 5から8"],
        ])
    }

    /// Run with `-testLanguage en -testRegion US`, as `EnglishWordsTests`' moves are.
    @Test(.enabled(if: Bundle.main.preferredLocalizations.first == "en"))
    func aRowReadsInEnglish() {
        #expect(Self.words == [
            ["2, 3, 9–12, 14, 15", "501 Off-White, 8 threads at 2, 3, 9 to 12, 14, 15"],
            ["1, 4, 13, 16", "505 Rose, 4 threads at 1, 4, 13, 16"],
            ["5–8", "512 Light Blue, 4 threads at 5 to 8"],
        ])
    }

    // MARK: A row tapped

    /// **A row tapped shows its colour's places, and tapped again no longer does; nor does
    /// it once a thread's colours are opened or the project is changed.** Nothing of the
    /// project is changed by it.
    @MainActor
    @Test func aRowTappedShowsItsPlacesUntilSomethingElseIsDone() throws {
        let container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        let store = ProjectEditorStore(
            persistence: ProjectEditorPersistenceService(context: container.mainContext),
            startingWith: .maruGenji16
        )
        let draft = store.draft
        let (first, second) = (store.colorUses[0], store.colorUses[1])
        #expect(store.highlightedPlaces.isEmpty)

        store.toggleHighlight(of: first.id)
        #expect(store.highlightedPlaces == Set(first.places))
        store.toggleHighlight(of: second.id)
        #expect(store.highlightedPlaces == Set(second.places))
        store.toggleHighlight(of: second.id)
        #expect(store.highlightedPlaces.isEmpty)
        #expect(store.draft == draft)
        #expect(store.selectedThreadPosition == nil)

        store.toggleHighlight(of: first.id)
        store.selectedThreadPosition = 1
        #expect(store.highlightedPlaces.isEmpty)
        store.selectedThreadPosition = nil

        store.toggleHighlight(of: first.id)
        store.selectBraidPreset(.hiraGenji16)
        #expect(store.highlightedPlaces.isEmpty)
    }

    /// **All the threads of the colour keep it on the solid, and the rest are set back.**
    @Test func everyThreadSelectedKeepsItsColourOnTheSolid() throws {
        let section = try SharedMeshes.section("yatsu-kongo-s-8")
        let stand = Self.stand("505", "501", "501", "505", "512", "512", "501", "501")
        let plain = try BraidSilkColours.bySection(of: section, assignments: stand)[0]
        let shown = try BraidSilkColours.bySection(of: section, assignments: stand, selected: [1, 4])[0]
        for (index, thread) in section.threads.enumerated() {
            #expect((shown[index] == plain[index]) == [1, 4].contains(thread.number), "\(thread.number)")
        }
    }
}
