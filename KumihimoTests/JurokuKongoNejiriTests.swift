import Foundation
import simd
import Testing
@testable import Kumihimo

/// Task 104: 十六金剛ねじり組 Z and S, the textbook's p.88 and p.89. Their solved
/// shapes, cards and turns to the camera are read with the other braids'
/// (`BraidSilkSectionTests`, `BraidSilkMeshTests`); here are their hands, their
/// numbers, and that S is Z's mirror.
@MainActor
struct JurokuKongoNejiriTests {
    nonisolated private static let z = BraidMethodCatalog.jurokuKongoNejiriZ16Recipe
    nonisolated private static let s = BraidMethodCatalog.jurokuKongoNejiriS16Recipe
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

    // MARK: The hands

    /// **The four figures as the step animation says and draws them**: a hand's two
    /// threads, the slits they go between, and 「1段目終了」 with every pair one slit
    /// back for Z and one on for S.
    @Test func theHandsAreTheBooksFigures() throws {
        let expected: [(BraidRecipe, [String], Set<Int>, Int)] = [
            (Self.z, [
                "場所14の糸を右回りに場所5の隣へ、場所6の糸を右回りに場所13の隣へ",
                "場所4の糸を右回りに場所7の隣へ、場所8の糸を左回りに場所3の隣へ",
                "場所2の糸を右回りに場所9の隣へ、場所10の糸を右回りに場所1の隣へ",
                "場所16の糸を左回りに場所11の隣へ、場所12の糸を右回りに場所15の隣へ",
            ], [31, 32, 4, 5, 7, 8, 10, 11, 15, 16, 20, 21, 23, 24, 26, 27], -1),
            (Self.s, [
                "場所5の糸を左回りに場所14の隣へ、場所13の糸を左回りに場所6の隣へ",
                "場所7の糸を左回りに場所4の隣へ、場所3の糸を右回りに場所8の隣へ",
                "場所9の糸を左回りに場所2の隣へ、場所1の糸を左回りに場所10の隣へ",
                "場所11の糸を右回りに場所16の隣へ、場所15の糸を左回りに場所12の隣へ",
            ], [1, 2, 6, 7, 9, 10, 12, 13, 17, 18, 22, 23, 25, 26, 28, 29], 1),
        ]
        for (recipe, sentences, finished, drift) in expected {
            let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
            #expect((0..<stage.handCount).map { stage.stations(ofHand: $0).sentence } == sentences)

            var slits = Set(try #require(recipe.startingSlits).placeOneOnward)
            for move in recipe.notation.bookSteps.flatMap(\.moves) {
                #expect(slits.remove(move.from) != nil && slits.insert(move.to).inserted, "\(recipe.id) \(move)")
            }
            #expect(slits == finished, "\(recipe.id)")

            // Set back once the dan is done, a notch against the way the slits went.
            let working = try working(recipe)
            let setting = try #require(working.hands.last?.setting)
            let notch = working.geometry.notchTurn(notches: 32)
            for (thread, to) in setting {
                let from = try #require(working.hands.last?.after[thread])
                #expect(abs(BraidBookWorking.between(from.turn, to.turn) + Double(drift) * notch) < 1e-9)
            }
        }
    }

    /// **The stand is drawn the way the figure is**: slits 4 and 5 either side of the
    /// top, so 32・1, places 13・14, are up and to the left.
    @Test(arguments: [z, s])
    func theStandIsDrawnAsTheFigureIs(recipe: BraidRecipe) throws {
        let homes = try working(recipe).homes
        for (place, slit) in try #require(recipe.startingSlits).placeOneOnward.enumerated() {
            let turn = try #require(homes[place + 1]).turn
            #expect(abs(BraidBookWorking.between(turn, (Double(slit) - 4.5) / 32)) < 1e-9, "slit \(slit)")
        }
    }

    // MARK: S is Z's mirror

    /// **p.89 is p.88 with every slit n at 33 − n**, hand by hand, each from its own
    /// page: the start, the four hands, and so the end.
    @Test func sIsZWithEverySlitTurnedOver() throws {
        func over(_ slit: Int) -> Int { (32 - slit) % 32 + 1 }
        #expect(Set(try #require(Self.z.startingSlits).placeOneOnward.map(over))
                == Set(try #require(Self.s.startingSlits).placeOneOnward))
        let (z, s) = (Self.z.notation.bookSteps, Self.s.notation.bookSteps)
        #expect(z.count == 4 && s.count == 4)
        for (mine, theirs) in zip(z, s) {
            #expect(Set(mine.moves.map { BraidMove(from: over($0.from), to: over($0.to)) }) == Set(theirs.moves))
        }
    }

    /// **The solid of S is Z's, seen in a mirror**: every point with its `y` turned
    /// over and nothing else, the thread at place n at 3 − n.
    @Test func theSolidOfSIsZsMirror() throws {
        let z = try SharedMeshes.section(Self.z.id), s = try SharedMeshes.section(Self.s.id)
        #expect(z.turn > 0 && s.turn == -z.turn && s.length == z.length)
        #expect(s.outline.widest == z.outline.widest && s.outline.narrowest == z.outline.narrowest)
        for thread in 1...16 {
            let mine = z.silks.filter { $0.thread == thread }.map { $0.points.map { SIMD3($0.x, -$0.y, $0.z) } }
            let theirs = s.silks.filter { $0.thread == (18 - thread) % 16 + 1 }.map(\.points)
            #expect(mine == theirs, "thread \(thread)")
        }
    }

    // MARK: The numbers

    /// **Every thread is home after four dan and none before**, by the book's hands
    /// and by the table alike.
    @Test(arguments: [z, s])
    func everyThreadIsHomeAfterFourDan(recipe: BraidRecipe) throws {
        let dan = try aDan(recipe)
        var at = Dictionary(uniqueKeysWithValues: (1...16).map { ($0, $0) })
        for done in 1...4 {
            for thread in 1...16 { at[thread] = dan[try #require(at[thread])] }
            #expect((1...16).filter { at[$0] == $0 } == (done == 4 ? Array(1...16) : []), "after \(done)")
        }
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.repeatCycleCount == 4)
        // The table's own moves, place for place.
        let table = (worked.method.steps + [worked.method.closing]).flatMap(\.moves)
        #expect(Dictionary(uniqueKeysWithValues: table.map { ($0.from, $0.to) }) == dan)
    }

    /// **The app's places are the solved section's thread numbers**: a dan takes the
    /// thread at a place where the next section has that thread begin.
    @Test(arguments: [z, s])
    func aDanGoesWhereTheNextSectionBegins(recipe: BraidRecipe) throws {
        let next = try SharedMeshes.section(recipe.id).threadsOfSectionZero(inSection: 1)
        for (from, to) in try aDan(recipe) { #expect(next[to] == from, "\(recipe.id) place \(from)") }
    }

    // MARK: The presets

    /// **Named as the recipe book names it, with both books cited**; the textbook's
    /// own name for the braid is nowhere on the screen (the author, 2026-12-16).
    @Test func theNameIsTheRecipeBooksAndBothBooksAreCited() throws {
        #expect(BraidPresetCatalog.availablePresets(threadCount: 16).map(\.displayName)
                == ["丸源氏", "平源氏", "丸唐", "平唐", "十六金剛S", "十六金剛Z", "十六金剛返し", "十六金剛ねじりZ", "十六金剛ねじりS", "内記"])
        for preset in [BraidPresetCatalog.jurokuKongoNejiriZ, BraidPresetCatalog.jurokuKongoNejiriS] {
            let recipe = try #require(BraidMethodCatalog.recipe(for: preset.id))
            #expect(recipe.name.hasPrefix("十六金剛ねじり組"))
            #expect(preset.prototypeNotice.contains("名前は『\(BraidBook.recipeBook.title)』p.65から。"))
            for shown in [preset.displayName, preset.prototypeNotice, recipe.name] {
                #expect(!shown.contains("凹凸"))
            }
        }
    }

    /// **The notice says what this braid's solid was solved for** (Task 110, the
    /// reviewer's words): the crossing threads pulled half as hard. Every other
    /// braid's silks were pulled alike, and their notices say the plain sum — but
    /// 江戸源氏組's, by its book's weights (Task 126, `EdoGenjiTests`), 内記組's, a tube
    /// pressed flat (Task 131, `NaikiTests`), and 丸唐組's, held round (Task 136, `MarukaraTests`).
    @Test func onlyThisBraidsNoticeSaysTheCrossingThreadsWerePulledHalf() {
        let half = "立体は、横の糸を他の糸の半分の力で引いたときに、絹糸の長さが最も短くなる形を計算で解いたものです。締め具合は実物と違うことがあります。"
        let alike = "立体は、絹糸の長さの和が最小になる形を計算で解いたものです。締め具合は実物と違うことがあります。"
        #expect(BraidPresetCatalog.jurokuKongoNejiriZ.prototypeNotice
                == "手順は『かわいい組ひもの教科書』p.88から。名前は『うつくしい組ひもと小物のレシピ』p.65から。" + half)
        #expect(BraidPresetCatalog.jurokuKongoNejiriS.prototypeNotice
                == "手順は『かわいい組ひもの教科書』p.89から。名前は『うつくしい組ひもと小物のレシピ』p.65から。" + half)
        let pulledApart = [Self.z.id, Self.s.id, BraidPresetID.edoGenji12.rawValue, BraidPresetID.naiki16.rawValue,
                           BraidPresetID.marukara16.rawValue]
        let others = BraidPresetCatalog.presets.filter { !pulledApart.contains($0.id.rawValue) }
        #expect(others.count == 21)
        // 十六金剛's three say one thing more, and no other braid does (Task 139).
        let fitted = "1段の長さとねじれの角は、『うつくしい組ひもと小物のレシピ』の写真に合わせています。"
        let byPhotographs: Set<BraidPresetID> = [.jurokuKongoS16, .jurokuKongoZ16, .jurokuKongoGaeshi16]
        for preset in others {
            let solid = byPhotographs.contains(preset.id) ? alike + fitted : alike
            #expect(preset.prototypeNotice.hasSuffix("から。" + solid), "\(preset.displayName)")
        }
    }
}
