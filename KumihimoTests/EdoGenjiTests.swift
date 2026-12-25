import Foundation
import SwiftData
import Testing
@testable import Kumihimo

/// Task 126: **江戸源氏組**, the textbook's p.74–75 — twelve threads, two, four, two and four
/// to a face, four hands a dan. Its solved shape and its card are read with the other braids'
/// (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are its stand, its hands and its
/// numbers, and what an older project of twelve threads opens as.
@MainActor
struct EdoGenjiTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.edoGenji12Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand12 }

    private func working() throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    private func stage() throws -> BraidStepStage {
        try #require(BraidStepStage(recipe: recipe, stand: stand))
    }

    // MARK: The stand

    /// **組みはじめ stands two, four, two and four to a face** (p.74), 1面 at the top, and
    /// the places run clockwise from 1面's left. Seen from above.
    @Test func theThreadsStandTwoAndFourToAFace() throws {
        #expect(stand.positionCount == 12 && stand.isWellFormed && stand.kind == .round)
        #expect(BraidMethodCatalog.stand(for: recipe) == stand)
        let homes = try working().homes
        func onFace(at middle: Double) -> [Int] {
            homes.filter { abs(($0.value.turn - middle).remainder(dividingBy: 1)) < 0.125 }
                .sorted {
                    ($0.value.turn - middle).remainder(dividingBy: 1) < ($1.value.turn - middle).remainder(dividingBy: 1)
                }
                .map(\.key)
        }
        #expect(onFace(at: 0) == [1, 2])
        #expect(onFace(at: 0.25) == [3, 4, 5, 6])
        #expect(onFace(at: 0.5) == [7, 8])
        #expect(onFace(at: 0.75) == [9, 10, 11, 12])
    }

    // MARK: The hands

    /// **The four hands take the threads the book's figures circle**, two at once, straight
    /// over the mirror, and say it in the book's words.
    @Test func theHandsAreTheBooksFigures() throws {
        let stage = try stage()
        #expect(stage.handCount == 4)
        let hands = (0..<stage.handCount).map { stage.stations(ofHand: $0) }
        #expect(hands.map(\.sentence) == [
            "3面の左端と右端の糸を、1面の中央へ（左手・右手）",
            "1面の左端と右端の糸を、3面の左端と右端へ（左手・右手）",
            "4面の奥と手前の糸を、2面の中央へ（右手・左手）",
            "2面の奥と手前の糸を、4面の中央へ（右手・左手）",
        ])
        #expect(hands.map(\.carried) == [[8, 7], [1, 2], [3, 6], [12, 9]])
        #expect(hands.allSatisfy { $0.ways.values.allSatisfy { $0 == .across } })
        #expect(stage.labels.map(\.text) == ["1面", "4面", "3面", "2面"])
    }

    /// **The second hand lays its two on the face the first has emptied, one each side of its
    /// middle**, where 3面's own two stood: the book's figure [2].
    @Test func theSecondHandFillsTheEmptiedFaceEvenly() throws {
        let working = try working()
        let hand = working.hands[1]
        for (thread, stoodThere) in [(1, 8), (2, 7)] {
            let laid = try #require(hand.after[thread]), home = try #require(working.homes[stoodThere])
            #expect(BraidBookWorking.isTheSame(laid, home), "thread \(thread)")
        }
    }

    /// **The table is 十六平源氏組's without the outer threads of 1面 and 3面**: every move of
    /// it is one of book C Fig.20's.
    @Test func everyMoveIsOneOfHiraGenjis() {
        let hira = BraidMethodCatalog.hiraGenjiDisk
        let own = recipe.notation
        #expect(own.moves.allSatisfy(hira.moves.contains))
        #expect(own.braidingMoves.count == 8 && hira.braidingMoves.count == 12)
        #expect(Set(own.repositioningMoves.map(\.from)) == Set(hira.repositioningMoves.map(\.from)).subtracting([2, 5]))
        // The same notches in the same order, four of hira-genji's left empty.
        #expect(Set(hira.standPositionByRestingNotch.keys).subtracting(own.standPositionByRestingNotch.keys)
                == [1, 6, 17, 22])
    }

    // MARK: The numbers

    /// **The thick threads, 1, 2, 7 and 8, are home after two dan** (「3本取りの糸束の色は2段
    /// ごとに戻ります」) **and the thin ones after four**, by the book's hands and by the table
    /// alike; and a dan takes the thread at a place where the next solved section has it
    /// begin — the app's places are the section's numbers.
    @Test func theThickThreadsAreHomeAfterTwoDanAndTheThinAfterFour() throws {
        let round = try working().round
        #expect(round.count == 1)
        let dan = try #require(round.first).ends
        #expect(dan == [1: 8, 2: 7, 3: 11, 4: 3, 5: 6, 6: 10, 7: 2, 8: 1, 9: 5, 10: 9, 11: 12, 12: 4])
        var at = Dictionary(uniqueKeysWithValues: (1...12).map { ($0, $0) })
        for done in 1...4 {
            for thread in 1...12 { at[thread] = dan[try #require(at[thread])] }
            let home = (1...12).filter { at[$0] == $0 }
            #expect(home == [1: [], 2: [1, 2, 7, 8], 3: [], 4: Array(1...12)][done], "after \(done)")
        }
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.repeatCycleCount == 4)

        let section = try SharedMeshes.section(recipe.id)
        #expect(section.threadsHomeAfter == 4 && section.turn == 0)
        let next = section.threadsOfSectionZero(inSection: 1)
        for (from, to) in dan { #expect(next[to] == from, "place \(from)") }
    }

    /// **The thick threads are the solid's four thick ones**, and lie nearer the middle of
    /// its width than the thin, which are its two edges: the textbook's 「1・3面の糸がひもの
    /// 内側、2・4面の糸が外側」.
    @Test func theThickThreadsLieInTheMiddleOfTheWidth() throws {
        let section = try SharedMeshes.section(recipe.id)
        let many = Dictionary(grouping: section.silks, by: \.thread).mapValues(\.count)
        let most = try #require(many.values.max())
        #expect(many.filter { $0.value == most }.keys.sorted() == [1, 2, 7, 8])
        #expect(Double(most) / Double(try #require(many.values.min())) == 4.5)

        let wide = section.outline.widestAngle
        func across(_ thread: Int) -> [Double] {
            section.silks.filter { $0.thread == thread }.flatMap(\.points)
                .map { Double($0.y) * cos(wide) + Double($0.z) * sin(wide) }
        }
        let thick = [1, 2, 7, 8].flatMap(across), thin = [3, 4, 5, 6, 9, 10, 11, 12].flatMap(across)
        let thickReach = try #require(thick.map(abs).max()), thinReach = try #require(thin.map(abs).max())
        #expect(thinReach > thickReach)
        #expect(thin.min() ?? 0 < thick.min() ?? 0 && thin.max() ?? 0 > thick.max() ?? 0)
    }

    // MARK: The colours and the preset

    /// **The starting figure's three** (p.74): 1面 yellow, 3面 violet, 2面 and 4面 teal.
    @Test func itsColouringIsTheStartingFigures() {
        let byPosition = Dictionary(uniqueKeysWithValues: recipe.colouring.map { ($0.position, $0.colorID.rawValue) })
        let teal = Array(repeating: "amerry-f-528", count: 4)
        #expect((1...12).map { byPosition[$0] }
                == ["amerry-f-503", "amerry-f-503"] + teal + ["amerry-f-511", "amerry-f-511"] + teal)
    }

    @Test func twelveThreadsOfferIt() {
        #expect(BraidPresetCatalog.availablePresets(threadCount: 12).map(\.displayName).first == "江戸源氏")
        #expect(ProjectDraft.supportedThreadCounts == [4, 8, 12, 16])
        #expect(BraidMethodCatalog.recipe(for: .edoGenji12) == recipe)
    }

    /// **The notice says what the solid was solved for**: the recipe book's threads and
    /// weights, which are not alike.
    @Test func theNoticeSaysTheThreadsAndTheWeights() {
        #expect(BraidPresetCatalog.edoGenji.prototypeNotice
                == "手順は『かわいい組ひもの教科書』p.74–75から。"
                + "糸とおもりは『うつくしい組ひもと小物のレシピ』p.59から。"
                + "立体は、1面と3面の糸を2面と4面の糸の4.5倍の太さにし、240gと100gのおもりで引いたときに、"
                + "絹糸の長さが最も短くなる形を計算で解いたものです。締め具合は実物と違うことがあります。")
    }

    // MARK: Projects of twelve threads

    /// **A project of twelve threads saved with a braid the app does not have opens as it did**
    /// (十二金剛組 S until Task 130 brought it back; a key no braid has since): its braid's name kept, none of the app's chosen for it, its colours as they
    /// were, and saved again as it was.
    @Test func anOlderProjectOfTwelveThreadsOpensAsItWas() throws {
        let container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        let service = ProjectEditorPersistenceService(context: container.mainContext)
        let colours = (1...12).map {
            ThreadAssignment(position: $0, colorID: ThreadColorID(rawValue: $0 % 3 == 0 ? "amerry-f-513" : "amerry-f-501"))
        }
        let old = KumihimoProject(
            id: UUID(), name: "前の版の作品", braidTypeName: "もう無い組み", selectedBraidRecipeID: "no-such-braid-12",
            threadCount: 12, threadAssignments: colours, thumbnailData: nil, createdAt: .now, updatedAt: .now
        )
        container.mainContext.insert(old)
        try container.mainContext.save()

        let store = ProjectEditorStore(persistence: service, projectID: old.id)
        #expect(!store.hasLoadError)
        #expect(store.draft.selectedBraidPresetID == nil)
        #expect(store.draft.unhandledBraid == .init(key: "no-such-braid-12", name: "もう無い組み"))
        #expect(store.draft.threadAssignments == colours)
        store.overwrite()
        let saved = try #require(try service.load(id: old.id))
        #expect(saved.selectedBraidRecipeID == "no-such-braid-12" && saved.braidTypeName == "もう無い組み")
        #expect(saved.threadCount == 12)
        #expect(ProjectRow.summary(of: saved) == "もう無い組み ・ 丸台 ・ 糸 12本")
    }
}
