import Foundation
import simd
import SwiftData
import Testing
@testable import Kumihimo

/// Task 130: 十二金剛組 S and Z, the textbook's p.41 and p.40, the last of the braids taken out
/// in Task 098 to come back with their shape. Their solved shapes and cards are read with the
/// other braids' (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are their hands, their
/// numbers, that Z is S's mirror, and the projects saved before Task 098.
@MainActor
struct JuniKongoTests {
    nonisolated private static let s = BraidMethodCatalog.juniKongoS12Recipe
    nonisolated private static let z = BraidMethodCatalog.juniKongoZ12Recipe
    private var stand: BraidStand { BraidMethodCatalog.stand12 }

    private func working(_ recipe: BraidRecipe) throws -> BraidBookWorking {
        try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    /// Where a dan of the book's hands leaves the thread that stood at each place.
    private func aDan(_ recipe: BraidRecipe) throws -> [Int: Int] {
        let round = try working(recipe).round
        #expect(round.count == 1)
        return try #require(round.first).ends
    }

    /// A slit as the mirror shows it: 1 and 2 change over, 6 and 29, 7 and 28.
    private func over(_ slit: Int) -> Int { ((2 - slit) % 32 + 32) % 32 + 1 }

    /// A place likewise.
    private func placeOver(_ place: Int) -> Int { ((2 - place) % 12 + 12) % 12 + 1 }

    // MARK: The hands

    /// **The three figures as the step animation says and draws them**: a hand's two threads go
    /// fourteen slits the same way round, each into an empty slit beside one still there, and
    /// 「1段目終了」 has every pair one slit on for S and one back for Z, set back once the dan
    /// is done.
    @Test func theHandsAreTheBooksFigures() throws {
        let expected: [(BraidRecipe, [String], BraidStepWay, Int)] = [
            (Self.s, [
                "場所7の糸を左回りに場所2の隣へ、場所1の糸を左回りに場所8の隣へ",
                "場所5の糸を左回りに場所12の隣へ、場所11の糸を左回りに場所6の隣へ",
                "場所9の糸を左回りに場所4の隣へ、場所3の糸を左回りに場所10の隣へ",
            ], .anticlockwise, 1),
            (Self.z, [
                "場所2の糸を右回りに場所7の隣へ、場所8の糸を右回りに場所1の隣へ",
                "場所4の糸を右回りに場所9の隣へ、場所10の糸を右回りに場所3の隣へ",
                "場所12の糸を右回りに場所5の隣へ、場所6の糸を右回りに場所11の隣へ",
            ], .clockwise, -1),
        ]
        for (recipe, sentences, way, drift) in expected {
            let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
            #expect((0..<stage.handCount).map { stage.stations(ofHand: $0).sentence } == sentences)

            let start = try #require(recipe.startingSlits).placeOneOnward
            var slits = Set(start)
            for move in recipe.notation.bookSteps.prefix(3).flatMap(\.moves) {
                #expect(slits.remove(move.from) != nil && slits.insert(move.to).inserted, "\(recipe.id) \(move)")
                let forward = ((move.to - move.from) % 32 + 32) % 32
                #expect(forward == (way == .clockwise ? 14 : 18), "\(recipe.id) \(move)")
            }
            #expect(slits == Set(start.map { ($0 - 1 + drift + 32) % 32 + 1 }), "\(recipe.id)")

            let working = try working(recipe)
            let notch = working.geometry.notchTurn(notches: 32)
            for hand in working.hands {
                #expect(hand.carries.count == 2 && hand.carries.allSatisfy { $0.way == way && $0.over.count == 4 })
                for (thread, to) in hand.setting ?? [:] {
                    let from = try #require(hand.after[thread])
                    #expect(abs(BraidBookWorking.between(from.turn, to.turn) + Double(drift) * notch) < 1e-9)
                }
            }
            #expect(working.hands.map { $0.setting != nil } == [false, false, true, false, false, true])
        }
    }

    /// **The stand is drawn the way the figure is**: slits 4 and 5 either side of the top, so 1・2
    /// are up and to the left; six pairs, and **no more evenly apart than the book has them** —
    /// 5, 6, 5, 5, 6 and 5 slits from one to the next, for thirty-two do not go into six.
    @Test(arguments: [s, z])
    func theStandIsDrawnAsTheFigureIs(recipe: BraidRecipe) throws {
        let working = try working(recipe)
        let slits = try #require(recipe.startingSlits).placeOneOnward
        for (place, slit) in slits.enumerated() {
            let turn = try #require(working.homes[place + 1]).turn
            #expect(abs(BraidBookWorking.between(turn, (Double(slit) - 4.5) / 32)) < 1e-9, "slit \(slit)")
        }
        #expect(working.islandsAtStart.map(\.count) == Array(repeating: 2, count: 6))
        let firsts = stride(from: 0, to: 12, by: 2).map { slits[$0] }
        #expect(firsts.indices.map { (firsts[($0 + 1) % 6] - firsts[$0] + 32) % 32 } == [5, 6, 5, 5, 6, 5])
    }

    // MARK: Z is S's mirror

    /// **p.40 is p.41 with every slit n at 3 − n**, hand by hand; each from its own page.
    @Test func zIsSWithEverySlitTurnedOver() throws {
        #expect(Set(try #require(Self.s.startingSlits).placeOneOnward.map(over))
                == Set(try #require(Self.z.startingSlits).placeOneOnward))
        let (s, z) = (Self.s.notation.bookSteps, Self.z.notation.bookSteps)
        #expect(s.count == 6 && z.count == 6)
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
        // y over, and the whole turned by the three sixteenths of a round that bring 1・2 back.
        let (c, k) = (cos(Float.pi * 3 / 8), sin(Float.pi * 3 / 8))
        for thread in 1...12 {
            let mine = s.silks.filter { $0.thread == thread }.flatMap(\.points)
                .map { SIMD3($0.x, -c * $0.y - k * $0.z, -k * $0.y + c * $0.z) }
            let theirs = z.silks.filter { $0.thread == placeOver(thread) }.flatMap(\.points)
            #expect(mine.count == theirs.count)
            #expect(zip(mine, theirs).allSatisfy { simd_distance($0, $1) < 1e-4 }, "thread \(thread)")
        }
    }

    // MARK: The numbers

    /// **Every thread is home after four dan and none before**: four go round together, 1 → 8 →
    /// 7 → 2 for S, the pair and the pair opposite — the book's four that make two spirals.
    @Test(arguments: [s, z])
    func everyThreadIsHomeAfterFourDan(recipe: BraidRecipe) throws {
        let dan = try aDan(recipe)
        var at = Dictionary(uniqueKeysWithValues: (1...12).map { ($0, $0) })
        for done in 1...4 {
            for thread in 1...12 {
                let from = try #require(at[thread])
                let to = try #require(dan[from])
                at[thread] = to
                #expect(recipe.colouring.first { $0.position == to }?.colorID
                        == recipe.colouring.first { $0.position == thread }?.colorID, "place \(thread)")
            }
            #expect((1...12).filter { at[$0] == $0 } == (done == 4 ? Array(1...12) : []), "after \(done)")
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
        #expect(BraidPresetCatalog.juniKongoS.prototypeNotice == "手順は『かわいい組ひもの教科書』p.41から。" + solid)
        #expect(BraidPresetCatalog.juniKongoZ.prototypeNotice == "手順は『かわいい組ひもの教科書』p.40から。" + solid)
        #expect([Self.s.name, Self.z.name] == ["十二金剛組S", "十二金剛組Z"])
    }

    /// **Coloured as the figure is, S and Z alike**: a pair and the pair opposite one colour,
    /// three colours.
    @Test func bothAreColouredAsTheFigureIs() {
        #expect(Self.s.colouring == Self.z.colouring)
        let codes = Self.s.colouring.sorted { $0.position < $1.position }.map(\.colorID.rawValue)
        let pairs = ["506", "504", "522", "506", "504", "522"]
        #expect(codes == pairs.flatMap { [String](repeating: "amerry-f-\($0)", count: 2) })
    }

    // MARK: Projects saved before Task 098

    /// **A project saved as 「十二金剛S」 or 「十二金剛Z」 before Task 098 opens with that braid
    /// chosen**, its colours on the threads they were on: the identifier, the name and the places
    /// (1 to 12 at slits 1, 2, 6, 7 … 29) are the ones it was saved with. The colours are the
    /// sample colouring of the time, and stay.
    @Test(arguments: [("juni-kongo-s-12", "十二金剛S"), ("juni-kongo-z-12", "十二金剛Z")])
    func aProjectSavedBeforeOpensWithItsBraidChosen(key: String, name: String) throws {
        let pairs = ["506", "504", "529", "506", "504", "529"]
        let colours: [ThreadAssignment] = (1...12).map { place in
            ThreadAssignment(position: place, colorID: ThreadColorID(rawValue: "amerry-f-" + pairs[(place - 1) / 2]))
        }
        let container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        let id = UUID()
        container.mainContext.insert(KumihimoProject(
            id: id, name: "前の版の作品", braidTypeName: name, selectedBraidRecipeID: key,
            threadCount: 12, threadAssignments: colours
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
