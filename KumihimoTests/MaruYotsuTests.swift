import Foundation
import Testing
@testable import Kumihimo

/// Task 054: 丸四つ組, the first braid of four threads.
///
/// **It goes in as a table, a colouring and measured values and nothing else**,
/// and the working-out, the figure and the stacking take it without being touched
/// (Task 025-5). Its solid is the solved shape, with the other braids'
/// (`BraidSilkSectionTests`).
@MainActor
struct MaruYotsuTests {
    private var recipe: BraidRecipe { BraidMethodCatalog.maruYotsu4Recipe }
    private var stand: BraidStand { BraidMethodCatalog.stand4 }

    // MARK: - The table (025-5, 1)

    /// **Book A p.56's two steps run as one cycle of the four-place stand**: the
    /// upright pair swapped, then the flat pair, the threads carried 1, 3, 2, 4
    /// and nothing left for the closing.
    @Test func theTableIsACycleOfTheFourPlaceStand() throws {
        let worked = try #require(recipe.worked(on: stand))
        #expect(BraidMethodCatalog.stand(for: recipe) == stand)
        #expect(worked.method.steps.map { $0.moves.map { [$0.from, $0.to] } }
                == [[[1, 3], [3, 1]], [[2, 4], [4, 2]]])
        #expect(worked.method.closing.moves.isEmpty)
        #expect(BraidMethodCatalog.maruYotsu4.steps.map(\.name) == ["uprightPair", "flatPair"])
        #expect(BraidMethodCatalog.maruYotsuDisk.braidingMoves.allSatisfy {
            BraidMethodCatalog.maruYotsuDisk.notches($0) == 15
        })
    }

    /// **Every thread goes two places a cycle** — half the ring — so the stand
    /// comes round in two cycles. The eight-thread braids go two places too,
    /// of eight.
    @Test func everyThreadGoesTwoPlacesACycle() throws {
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.repeatCycleCount == 2)
        for course in worked.derivation.courses {
            for (from, to) in zip(course.slots, course.slots.dropFirst()) {
                #expect((to - from + 4) % 4 == 2, "thread \(course.threadPosition)")
            }
        }
    }

    // MARK: - Three things and nothing else (025-5, 6)

    @Test func nothingElseHadToBeDeclared() throws {
        #expect(recipe.orderRoundTheBraid == nil)
        #expect(recipe.crossSection(on: stand).source == .standRim)
        #expect(recipe.shape == BraidShapeValues())
        let worked = try #require(recipe.worked(on: stand))
        #expect(worked.derivation.fold == nil)
        let figure = try #require(BraidFigureBuilder.tube(
            from: worked.derivation, assignments: recipe.colouring
        ))
        #expect(figure.columns.count == 4)
        let stacking = try #require(BraidStacking.stacking(
            of: worked.method, on: stand, crossSection: worked.section,
            fold: worked.derivation.fold, cycles: 5
        ))
        #expect(stacking.pitchPerCycle.isDerived)
    }

    // MARK: - What the order and the way round reach

    /// **Which thread of a pair goes first does not reach the courses.** Book A
    /// prints the right hand and the left for a step and not their order.
    /// Swapped, or read one thread an instant either way round, every thread goes
    /// the same way; only the laying instants move.
    @Test func whichThreadOfAPairGoesFirstDoesNotReachTheCourses() throws {
        let asPrinted = BraidMethodCatalog.maruYotsuDisk
        let swapped = [(17, 32), (1, 16), (32, 1), (16, 17), (25, 10), (9, 26), (10, 9), (26, 25)]
        func variant(_ moves: [BraidMove], _ reading: BraidDiskNotation.StepReading) -> BraidRecipe {
            BraidRecipe(
                id: "maru-yotsu-variant", name: "丸四つ組",
                notation: BraidDiskNotation(
                    source: asPrinted.source, notchCount: 32,
                    standPositionByRestingNotch: asPrinted.standPositionByRestingNotch,
                    moves: moves, threadsPerStep: 2, stepReading: reading
                ),
                colouring: recipe.colouring, shape: BraidShapeValues()
            )
        }
        let reference = try #require(recipe.worked(on: stand))
        let swappedMoves = swapped.map(BraidMove.init(from:to:))
        for other in [
            variant(swappedMoves, .oneStepAnInstant),
            variant(asPrinted.moves, .oneThreadAnInstant),
            variant(swappedMoves, .oneThreadAnInstant),
        ] {
            let worked = try #require(other.worked(on: stand))
            #expect(worked.derivation.courses.map(\.slots) == reference.derivation.courses.map(\.slots))
        }
        #expect(reference.derivation.passingsWithinOneInstant.isEmpty)
    }

    /// **Step 1 goes clockwise and step 2 anticlockwise, as the textbook's
    /// p.52 works them** (Task 068 追補1), and **which way round reaches
    /// no table**: book A p.56 as read until then, step 1 anticlockwise, gives
    /// the same method and courses.
    @Test func theTableTurnsTheTextbooksWaysAndTheCoursesDoNotCare() throws {
        let table = BraidMethodCatalog.maruYotsuDisk
        let ways = table.braidingMoves.map { BraidStepWay.shortWay(forward: $0.to - $0.from, around: 32) }
        #expect(ways == [.clockwise, .clockwise, .anticlockwise, .anticlockwise])
        let asReadBefore = BraidRecipe(
            id: "maru-yotsu-as-read", name: "丸四つ組",
            notation: BraidDiskNotation(
                source: table.source, notchCount: 32,
                standPositionByRestingNotch: table.standPositionByRestingNotch,
                moves: [(1, 18), (17, 2), (18, 17), (2, 1), (9, 26), (25, 10), (26, 25), (10, 9)]
                    .map(BraidMove.init(from:to:)),
                threadsPerStep: 2, stepReading: table.stepReading
            ),
            colouring: recipe.colouring, shape: BraidShapeValues()
        )
        let now = try #require(recipe.worked(on: stand))
        let before = try #require(asReadBefore.worked(on: stand))
        #expect(now.method.steps == before.method.steps)
        #expect(now.derivation.courses.map(\.slots) == before.derivation.courses.map(\.slots))
    }

    // MARK: - The preset

    /// **Four threads offer 丸四つ**, and it is the recipe's own preset.
    @Test func fourThreadsOfferMaruYotsu() throws {
        #expect(BraidPresetCatalog.availablePresets(threadCount: 4) == [BraidPresetCatalog.maruYotsu])
        #expect(BraidMethodCatalog.recipe(for: .maruYotsu4) == recipe)
        #expect(BraidPresetCatalog.maruYotsu.displayName == "丸四つ")
        #expect(!BraidPresetCatalog.availablePresets(threadCount: 12).contains(BraidPresetCatalog.maruYotsu))
    }
}
