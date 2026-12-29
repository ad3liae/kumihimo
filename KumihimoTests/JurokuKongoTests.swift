import Foundation
import simd
import SwiftData
import Testing
@testable import Kumihimo

/// Task 129: 十六金剛組 S and Z, the textbook's p.45 and p.44, taken out with the braids not yet
/// solved (Task 098) and back with their shape. Their solved shapes and cards are read with the
/// other braids' (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are their hands, their
/// numbers, that Z is S's mirror, and the projects saved before Task 098.
@MainActor
struct JurokuKongoTests {
    nonisolated private static let s = BraidMethodCatalog.jurokuKongoS16Recipe
    nonisolated private static let z = BraidMethodCatalog.jurokuKongoZ16Recipe
    private var stand: BraidStand { BraidMethodCatalog.stand16 }

    private func working(_ recipe: BraidRecipe) throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    /// Where a dan of the book's hands leaves the thread that stood at each place.
    private func aDan(_ recipe: BraidRecipe) throws -> [Int: Int] {
        let round = try working(recipe).round
        #expect(round.count == 1)
        return try #require(round.first).ends
    }

    /// A slit as the mirror shows it: 1 and 2 change over, 5 and 30, 6 and 29.
    private func over(_ slit: Int) -> Int { ((2 - slit) % 32 + 32) % 32 + 1 }

    /// A place likewise.
    private func placeOver(_ place: Int) -> Int { ((2 - place) % 16 + 16) % 16 + 1 }

    // MARK: The hands

    /// **The four figures as the step animation says and draws them**: a hand's two threads go
    /// fourteen slits the same way round, each into an empty slit beside one still there, and
    /// 「1段目終了」 has every pair one slit on for S and one back for Z, set back once the dan
    /// is done.
    @Test func theHandsAreTheBooksFigures() throws {
        let expected: [(BraidRecipe, [String], BraidStepWay, Int)] = [
            (Self.s, [
                "場所9の糸を左回りに場所2の隣へ、場所1の糸を左回りに場所10の隣へ",
                "場所7の糸を左回りに場所16の隣へ、場所15の糸を左回りに場所8の隣へ",
                "場所5の糸を左回りに場所14の隣へ、場所13の糸を左回りに場所6の隣へ",
                "場所3の糸を左回りに場所12の隣へ、場所11の糸を左回りに場所4の隣へ",
            ], .anticlockwise, 1),
            (Self.z, [
                "場所2の糸を右回りに場所9の隣へ、場所10の糸を右回りに場所1の隣へ",
                "場所4の糸を右回りに場所11の隣へ、場所12の糸を右回りに場所3の隣へ",
                "場所6の糸を右回りに場所13の隣へ、場所14の糸を右回りに場所5の隣へ",
                "場所8の糸を右回りに場所15の隣へ、場所16の糸を右回りに場所7の隣へ",
            ], .clockwise, -1),
        ]
        for (recipe, sentences, way, drift) in expected {
            let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
            #expect((0..<stage.handCount).map { stage.stations(ofHand: $0).sentence } == sentences)

            let start = try #require(recipe.startingSlits).placeOneOnward
            var slits = Set(start)
            for move in recipe.notation.bookSteps.prefix(4).flatMap(\.moves) {
                #expect(slits.remove(move.from) != nil && slits.insert(move.to).inserted, "\(recipe.id) \(move)")
                let forward = ((move.to - move.from) % 32 + 32) % 32
                #expect(forward == (way == .clockwise ? 14 : 18), "\(recipe.id) \(move)")
            }
            #expect(slits == Set(start.map { ($0 - 1 + drift + 32) % 32 + 1 }), "\(recipe.id)")

            let working = try working(recipe)
            let notch = working.geometry.notchTurn(notches: 32)
            for hand in working.hands {
                #expect(hand.carries.count == 2 && hand.carries.allSatisfy { $0.way == way && $0.over.count == 6 })
                for (thread, to) in hand.setting ?? [:] {
                    let from = try #require(hand.after[thread])
                    #expect(abs(BraidBookWorking.between(from.turn, to.turn) + Double(drift) * notch) < 1e-9)
                }
            }
            #expect(working.hands.map { $0.setting != nil } == [false, false, false, true, false, false, false, true])
        }
    }

    /// **The stand is drawn the way the figure is**: slits 4 and 5 either side of the top, so 1・2
    /// are up and to the left; eight pairs, evenly apart.
    @Test(arguments: [s, z])
    func theStandIsDrawnAsTheFigureIs(recipe: BraidRecipe) throws {
        let working = try working(recipe)
        for (place, slit) in try #require(recipe.startingSlits).placeOneOnward.enumerated() {
            let turn = try #require(working.homes[place + 1]).turn
            #expect(abs(BraidBookWorking.between(turn, (Double(slit) - 4.5) / 32)) < 1e-9, "slit \(slit)")
        }
        #expect(working.islandsAtStart.map(\.count) == Array(repeating: 2, count: 8))
    }

    // MARK: Z is S's mirror

    /// **p.44 is p.45 with every slit n at 3 − n**, hand by hand but for the order of the last
    /// three, which the page goes round the other way; each from its own page.
    @Test func zIsSWithEverySlitTurnedOver() throws {
        #expect(Set(try #require(Self.s.startingSlits).placeOneOnward.map(over))
                == Set(try #require(Self.z.startingSlits).placeOneOnward))
        let (s, z) = (Self.s.notation.bookSteps, Self.z.notation.bookSteps)
        #expect(s.count == 8 && z.count == 8)
        for (mine, theirs) in zip(s, z) {
            #expect(Set(mine.moves.map { BraidMove(from: over($0.from), to: over($0.to)) }) == Set(theirs.moves))
        }
    }

    /// **The solid of Z is S's, seen in the mirror that takes slit n to 3 − n**: the thread at
    /// place n at 3 − n.
    @Test func theSolidOfZIsSsMirror() throws {
        let s = try SharedMeshes.section(Self.s.id), z = try SharedMeshes.section(Self.z.id)
        #expect(s.turn < 0 && z.turn == -s.turn && z.length == s.length)
        #expect(z.outline.widest == s.outline.widest && z.outline.narrowest == s.outline.narrowest)
        // y over, and the whole turned by the eighth-and-a-half of a round that brings 1・2 back.
        let (c, k) = (cos(Float.pi * 3 / 8), sin(Float.pi * 3 / 8))
        for thread in 1...16 {
            let mine = s.silks.filter { $0.thread == thread }.flatMap(\.points)
                .map { SIMD3($0.x, -c * $0.y - k * $0.z, -k * $0.y + c * $0.z) }
            let theirs = z.silks.filter { $0.thread == placeOver(thread) }.flatMap(\.points)
            #expect(mine.count == theirs.count)
            #expect(zip(mine, theirs).allSatisfy { simd_distance($0, $1) < 1e-4 }, "thread \(thread)")
        }
    }

    // MARK: The numbers

    /// **Every thread is home after four dan and none before**: four go round together, 1 → 10 →
    /// 9 → 2 for S, the pair and the pair opposite — the book's four that make two spirals.
    @Test(arguments: [s, z])
    func everyThreadIsHomeAfterFourDan(recipe: BraidRecipe) throws {
        let dan = try aDan(recipe)
        var at = Dictionary(uniqueKeysWithValues: (1...16).map { ($0, $0) })
        for done in 1...4 {
            for thread in 1...16 {
                let from = try #require(at[thread])
                let to = try #require(dan[from])
                at[thread] = to
                #expect(recipe.colouring.first { $0.position == to }?.colorID
                        == recipe.colouring.first { $0.position == thread }?.colorID, "place \(thread)")
            }
            #expect((1...16).filter { at[$0] == $0 } == (done == 4 ? Array(1...16) : []), "after \(done)")
        }
    }

    /// **The app's places are the solved section's thread numbers**: a dan takes the thread at a
    /// place where the next section has that thread begin.
    @Test(arguments: [s, z])
    func aDanGoesWhereTheNextSectionBegins(recipe: BraidRecipe) throws {
        let next = try SharedMeshes.section(recipe.id).threadsOfSectionZero(inSection: 1)
        for (from, to) in try aDan(recipe) { #expect(next[to] == from, "\(recipe.id) place \(from)") }
    }

    // MARK: The presets

    @Test func theNoticesCiteTheTextbooksPages() {
        let solid = "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。"
        let fitted = "1段の長さとねじれの角は、『うつくしい組ひもと小物のレシピ』の写真に合わせています。"
        #expect(BraidPresetCatalog.jurokuKongoS.prototypeNotice == "手順は『かわいい組ひもの教科書』p.45から。" + solid + fitted)
        #expect(BraidPresetCatalog.jurokuKongoZ.prototypeNotice == "手順は『かわいい組ひもの教科書』p.44から。" + solid + fitted)
        #expect([Self.s.name, Self.z.name] == ["十六金剛組S", "十六金剛組Z"])
    }

    /// **Coloured as the figure is, S and Z alike**: a pair and the pair opposite one colour, four
    /// colours.
    @Test func bothAreColouredAsTheFigureIs() {
        #expect(Self.s.colouring == Self.z.colouring)
        let codes = Self.s.colouring.sorted { $0.position < $1.position }.map(\.colorID.rawValue)
        let pairs = ["522", "504", "505", "512", "522", "504", "505", "512"]
        #expect(codes == pairs.flatMap { [String](repeating: "amerry-f-\($0)", count: 2) })
    }

    // MARK: Projects saved before Task 098

    /// **A project saved as 「十六金剛S」 or 「十六金剛Z」 before Task 098 opens with that braid
    /// chosen**, its colours on the threads they were on: the identifier, the name and the places
    /// (1 to 16 at slits 1, 2, 5, 6 … 30) are the ones it was saved with. The colours are the
    /// sample colouring of the time, and stay.
    @Test(arguments: [("juroku-kongo-s-16", "十六金剛S"), ("juroku-kongo-z-16", "十六金剛Z")])
    func aProjectSavedBeforeOpensWithItsBraidChosen(key: String, name: String) throws {
        let pairs = ["501", "529", "504", "512", "501", "529", "504", "512"]
        let colours: [ThreadAssignment] = (1...16).map { place in
            ThreadAssignment(position: place, colorID: ThreadColorID(rawValue: "amerry-f-" + pairs[(place - 1) / 2]))
        }
        let container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        let id = UUID()
        container.mainContext.insert(KumihimoProject(
            id: id, name: "前の版の作品", braidTypeName: name, selectedBraidRecipeID: key,
            threadCount: 16, threadAssignments: colours
        ))
        try container.mainContext.save()
        let store = ProjectEditorStore(
            persistence: ProjectEditorPersistenceService(context: container.mainContext), projectID: id
        )
        #expect(!store.hasLoadError && !store.hasUnsavedChanges)
        #expect(store.draft.selectedBraidPresetID?.rawValue == key && store.draft.unhandledBraid == nil)
        #expect(store.selectedBraidPreset?.savedName == name)
        #expect(store.draft.threadAssignments == colours)
    }
}
