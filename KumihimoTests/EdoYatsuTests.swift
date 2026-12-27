import Foundation
import SwiftData
import Testing
@testable import Kumihimo

/// Task 123: **江戸八つ組**, the textbook's p.64–65 — ten figures, one thread each, and
/// 「1段目終了」. Its solved shape and its card are read with the other braids'
/// (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are its hands, its numbers,
/// and a project saved with it before Task 098.
@MainActor
struct EdoYatsuTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.edoYatsu8Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand8 }

    private func working() throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    // MARK: The ten figures

    /// **The book's ten moves, slit to slit, and after them every slit of the start
    /// holds a thread again** (「スリット番号は【組みはじめ】と同じです」): worked on the
    /// book's own disk, the thread at place 1 is at place 3, and so on — two places
    /// on for the odd, two back for the even.
    @Test func oneDanOfTheTenFiguresComesBackToTheStartingSlits() throws {
        let starts = try #require(recipe.startingSlits).placeOneOnward
        #expect(starts == [4, 5, 12, 13, 20, 21, 28, 29])
        let steps = recipe.notation.bookSteps
        #expect(steps.map(\.moves) == [
            (4, 11), (28, 4), (20, 28), (12, 20), (11, 12), (5, 30), (13, 5), (21, 13), (29, 21), (30, 29),
        ].map { [BraidMove(from: $0.0, to: $0.1)] })
        #expect(steps.allSatisfy { $0.isAHand && !$0.isHandOver })
        var slits = Dictionary(uniqueKeysWithValues: starts.enumerated().map { ($0.element, $0.offset + 1) })
        for move in steps.flatMap(\.moves) {
            #expect(slits[move.to] == nil)
            slits[move.to] = slits.removeValue(forKey: move.from)
        }
        let placeOf = Dictionary(uniqueKeysWithValues: starts.enumerated().map { ($0.element, $0.offset + 1) })
        var goes = [Int: Int]()
        for (slit, thread) in slits { goes[thread] = placeOf[slit] }
        #expect(goes == [1: 3, 2: 8, 3: 5, 4: 2, 5: 7, 6: 4, 7: 1, 8: 6])
    }

    /// **Ten hands a dan, a figure a hand** (Task 123): 【1】〜【5】 clockwise and
    /// 【6】〜【10】 anticlockwise, each over the one thread the figure crosses, and
    /// 【5】 and 【10】 — the thread 【1】 or 【6】 laid, one slit on — over none.
    @Test func tenHandsADanAndFiveAndTenGoOverNone() throws {
        let working = try working()
        #expect(working.handsADan == 10)
        #expect(working.round.map(\.hands.count) == [10] && working.round.map(\.repeats) == [1])
        let hands = working.hands
        #expect(hands.count == 10 && hands.allSatisfy { $0.adjustments.isEmpty && $0.carries.count == 1 })
        let carries = hands.compactMap(\.carries.first)
        #expect(carries.map(\.thread) == [1, 7, 5, 3, 1, 2, 4, 6, 8, 2])
        #expect(carries.map(\.over) == [[2], [8], [6], [4], [], [7], [1], [3], [5], []])
        #expect(carries.prefix(5).allSatisfy { $0.way == .clockwise })
        #expect(carries.suffix(5).allSatisfy { $0.way == .anticlockwise })
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        #expect(stage.handCount == 10 && stage.fastForwardSteps.isEmpty)
    }

    /// **The stand is drawn as 八つ金剛 S's**, whose starting slits it has: the pair
    /// 4・5, places 1・2, either side of the top.
    @Test func theStandIsDrawnAsYatsuKongoSs() throws {
        let homes = try working().homes
        let kongo = try #require(BraidBookWorking(recipe: BraidMethodCatalog.yatsuKongoS8Recipe, stand: stand)).homes
        #expect(homes == kongo)
        let (one, two) = (try #require(homes[1]).turn, try #require(homes[2]).turn)
        #expect(abs(BraidBookWorking.between(0, one) + BraidBookWorking.between(0, two)) < 1e-9)
        #expect(BraidBookWorking.between(0, one) < 0)
    }

    /// **【5】 and 【10】 are slides, said by how far** (Task 124 追補1) and by the number on
    /// the ball (Task 125), and the rest by where to.
    @Test func theHandsAreSaidByTheirPlaces() throws {
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        #expect((0..<10).map { stage.stations(ofHand: $0).sentence } == [
            "場所1の糸を、右回りに場所3の隣へ",
            "場所7の糸を、右回りに場所1へ",
            "場所5の糸を、右回りに場所7へ",
            "場所3の糸を、右回りに場所5へ",
            "場所1の糸を、右回りに1\u{2060}つ寄せる",
            "場所2の糸を、左回りに場所8の隣へ",
            "場所4の糸を、左回りに場所2へ",
            "場所6の糸を、左回りに場所4へ",
            "場所8の糸を、左回りに場所6へ",
            "場所2の糸を、左回りに1\u{2060}つ寄せる",
        ])
    }

    /// **No other braid has a slide, and every slide is one slit of the book's disk**, as
    /// its sentence says (Task 124 追補1).
    @Test func onlyTheHandsOverNoneSlideAndByOneSlit() throws {
        var slides = [String: [Int]]()
        for recipe in BraidMethodCatalog.recipes {
            let stand = try #require(BraidMethodCatalog.stand(for: recipe))
            let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
            let slid = (0..<stage.handCount).filter { stage.stations(ofHand: $0).sentence.contains("1\u{2060}つ寄せる") }
            guard !slid.isEmpty else { continue }
            slides[recipe.id] = slid.map { $0 + 1 }
            #expect(stage.handCount == recipe.notation.bookSteps.count)
            for move in slid.flatMap({ recipe.notation.bookSteps[$0].moves }) {
                #expect(abs(move.to - move.from) == 1, "\(recipe.id) \(move)")
            }
        }
        #expect(slides == ["edo-yatsu-8": [5, 10], "yatsuse-8": [1, 6], "kara-yatsu-8": [7], "kawari-kara-yatsu-8": [7]])
    }

    /// **A slide calls its threads by the numbers beside their balls on the stand** (Task
    /// 125): read off the picture as the hand begins, one number at each ball it moves.
    @Test(arguments: [("edo-yatsu-8", [5, 10]), ("yatsuse-8", [1, 6]), ("kara-yatsu-8", [7]), ("kawari-kara-yatsu-8", [7])])
    func aSlideSaysTheNumbersOnTheStand(braid: String, hands: [Int]) throws {
        let recipe = try #require(BraidMethodCatalog.recipes.first { $0.id == braid })
        let stand = try #require(BraidMethodCatalog.stand(for: recipe))
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        #expect(stage.stepCount == stage.handCount)
        // The round after as well, whose threads are others under the same numbers.
        for step in hands.flatMap({ [$0 - 1, $0 - 1 + stage.stepCount] }) {
            let stations = stage.stations(ofStep: step)
            let labels = stage.picture(atStep: step, time: 0, reduceMotion: false).labels
            let onTheStand = try stations.carried.map { thread in
                let turn = try #require(stations.before[thread]).turn
                let beside = labels.filter { abs(BraidBookWorking.between($0.turn, turn)) < 1e-6 }
                #expect(beside.count == 1 && beside.first?.opacity == 1, "\(braid) step \(step)")
                return try #require(beside.first).text
            }
            let said = stations.sentence.components(separatedBy: "場所").dropFirst().map { String($0.prefix { $0.isNumber }) }
            #expect(said.sorted() == onTheStand.sorted(), "\(braid) step \(step): \(stations.sentence)")
            #expect(!stations.sentence.contains("隣"))
        }
    }

    // MARK: The numbers

    /// **Every thread is home after four dan and none before**, by the book's hands
    /// and by the table alike; and **a dan takes the thread at a place where the next
    /// solved section has it begin** — the app's places are the section's numbers.
    @Test func everyThreadIsHomeAfterFourDanAndADanIsASection() throws {
        let dan = try #require(try working().round.first).ends
        var at = Dictionary(uniqueKeysWithValues: (1...8).map { ($0, $0) })
        for done in 1...4 {
            for thread in 1...8 { at[thread] = dan[try #require(at[thread])] }
            #expect((1...8).filter { at[$0] == $0 } == (done == 4 ? Array(1...8) : []), "after \(done)")
        }
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.repeatCycleCount == 4)
        let table = (worked.method.steps + [worked.method.closing]).flatMap(\.moves)
        #expect(Dictionary(uniqueKeysWithValues: table.map { ($0.from, $0.to) }) == dan)

        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 4 && section.turn == 0)
        let next = section.threadsOfSectionZero(inSection: 1)
        for (from, to) in dan { #expect(next[to] == from, "place \(from)") }
    }

    // MARK: The colours and a project from before

    /// **The starting figure's four** (p.64): 4・20 rose, 5・21 off-white, 12・28
    /// turquoise, 13・29 pale yellow-green.
    @Test func itsColouringIsTheStartingFigures() {
        let byPosition = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID.rawValue) })
        #expect((1...8).map { byPosition[$0] } == [
            "amerry-f-505", "amerry-f-501", "amerry-f-528", "amerry-f-530",
            "amerry-f-505", "amerry-f-501", "amerry-f-528", "amerry-f-530",
        ])
    }

    /// **A project saved with it before Task 098 opens with it again**, its colours
    /// on the places they were chosen for.
    @Test func aProjectOfTheFormerBraidOpensWithThisOne() throws {
        let container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        let colours = (1...8).map { ThreadAssignment(position: $0, colorID: ThreadColorCatalog.colors[$0].id) }
        let id = UUID()
        container.mainContext.insert(KumihimoProject(
            id: id, name: "前の版の作品", braidTypeName: "江戸八つ",
            selectedBraidRecipeID: "edo-yatsu-8", threadCount: 8, threadAssignments: colours
        ))
        try container.mainContext.save()
        let store = ProjectEditorStore(
            persistence: ProjectEditorPersistenceService(context: container.mainContext), projectID: id
        )
        #expect(!store.hasLoadError && store.draft.unhandledBraid == nil)
        #expect(store.draft.selectedBraidPresetID == .edoYatsu8)
        #expect(store.draft.threadAssignments == colours && !store.hasUnsavedChanges)
    }
}
