import Foundation
import simd
import Testing
@testable import Kumihimo

/// **Which way round, at each of the four places a braid passes through on its
/// way to the screen** (the author's ruling of 2026-09-11, Task 032 (1)).
///
/// "Seen from above" means what it means at the stand: from the braiding point,
/// looking down the braid, where the braider stands. Every sign here is said that
/// one way, so that a mirror anywhere in the chain shows as one place that
/// disagrees with the others rather than as a picture that looks wrong at the end.
@MainActor
struct BraidOrientationTests {
    private var stand: BraidStand { BraidMethodCatalog.stand8 }

    /// The turn from `a` to `b` round the origin, as the plane's own viewer sees
    /// it: positive is anticlockwise.
    private static func turn(_ a: SIMD2<Double>, _ b: SIMD2<Double>) -> Double {
        a.x * b.y - a.y * b.x
    }

    /// Slots from one to another the shorter way round; half the ring is positive.
    private static func shortestWayRound(from: Int, to: Int, around count: Int) -> Int {
        let forward = ((to - from) % count + count) % count
        return forward * 2 <= count ? forward : forward - count
    }

    // MARK: - 1. The table

    /// **The table carries S anticlockwise and Z clockwise, seen from above** —
    /// what book A's text says of the two. The stand's own drawing is seen from
    /// above, north up and east to the right, and numbers its positions clockwise
    /// (`docs/architecture.md`: 位置番号は上から見て時計回り).
    @Test func theTableCarriesSAnticlockwiseAndZClockwiseSeenFromAbove() throws {
        let one = try #require(stand.position(withID: 1)).point
        let two = try #require(stand.position(withID: 2)).point
        #expect(Self.turn(one, two) < 0, "the stand numbers clockwise seen from above")

        for (recipe, anticlockwise) in [
            (BraidMethodCatalog.yatsuKongoS8Recipe, true),
            (BraidMethodCatalog.yatsuKongoZ8Recipe, false),
        ] {
            let worked = try #require(recipe.worked(on: stand))
            for step in worked.method.steps {
                for move in step.moves {
                    let from = try #require(stand.position(withID: move.from)).point
                    let to = try #require(stand.position(withID: move.to)).point
                    #expect((Self.turn(from, to) > 0) == anticlockwise, "\(recipe.id): \(move)")
                }
            }
        }
    }

    // MARK: - 2. The occupancy history

    /// **The ring is the stand's rim, taken the same way round, and a thread goes
    /// round it the way the table sends it**: two slots back a cycle (three under
    /// book A p.54's table, before Task 053), which is
    /// anticlockwise seen from above. Nothing here turns the ring over.
    @Test func theOccupancyKeepsTheRimAndTheTablesWayRound() throws {
        let worked = try #require(BraidMethodCatalog.yatsuKongoS8Recipe.worked(on: stand))
        #expect(worked.section.order == stand.positionIDs)
        let derivation = try #require(BraidDerivation.derive(
            stand: stand, method: worked.method, crossSection: worked.section
        ))
        for course in derivation.courses {
            for row in 0..<derivation.repeatCycleCount {
                let step = Self.shortestWayRound(
                    from: course.slots[row], to: course.slots[row + 1], around: 8
                )
                #expect(step == -2, "thread \(course.threadPosition), cycle \(row)")
            }
        }
    }

    // MARK: - 3. The solid

    /// **The solved shape has the threads round it the way the stand has the
    /// places: clockwise seen from 天** (Task 098). Where a section begins, each
    /// thread is named by the place it stands at; `x` grows towards 天, so seen from
    /// there `y` is to the right and `z` is up.
    ///
    /// 平源氏組 and 十二平唐組 are not asked: their threads stand one behind another — 3 and 4
    /// of the one, 2 and 3 and four more pairs of the other (Task 127) — and have no order
    /// round it; `theSolidStandsAsTheStandDoesAndNotItsMirror` asks them. Of 唐八つ組 and 変わり唐八つ組 six are asked: 1 and 2, about to cross over
    /// the hole, stand in the middle of the cord, less than a thread from its axis (Task
    /// 125, Task 134), and the six go once round without them. All of 江戸源氏組's twelve are asked,
    /// though 12 and 1 are only a tenth of a degree apart, the thick one within the thin
    /// (Task 126).
    @Test(arguments: [
        "maru-yotsu-4", "yatsu-kongo-s-8", "yatsu-kongo-z-8", "yatsu-kongo-gaeshi-8", "maru-genji-16", "kaku-yatsu-8",
        "edo-yatsu-8", "yatsuse-8", "kara-yatsu-8", "kawari-kara-yatsu-8", "kusari-tsunagi-8", "yatsu-tsukushi-8", "edo-genji-12", "jyuroku-kongo-nejiri-16", "jyuroku-kongo-nejiri-s-16",
    ])
    func theSolidHasTheThreadsRoundItTheWayTheStandDoes(id: String) throws {
        let section = try SharedMeshes.section(id)
        let inTheMiddle: Set<Int> = ["kara-yatsu-8", "kawari-kara-yatsu-8"].contains(id) ? [1, 2] : []
        let angles = section.threads.sorted { $0.number < $1.number }.compactMap { thread -> Double? in
            let starts = section.silks.filter { $0.thread == thread.number }.compactMap(\.points.first)
            let middle = starts.reduce(SIMD3<Float>(), +) / Float(starts.count)
            guard inTheMiddle.contains(thread.number) else { return Double(atan2(middle.z, middle.y)) }
            #expect(hypot(middle.y, middle.z) < 0.7, "\(id): \(thread.number) is not in the middle")
            return nil
        }
        var once = 0.0
        for (angle, next) in zip(angles, angles.dropFirst() + angles.prefix(1)) {
            let step = (next - angle).remainder(dividingBy: 2 * .pi)
            #expect(step < 0, "\(id): \(step)")
            once += step
        }
        #expect(abs(once + 2 * .pi) < 1e-9, "\(id): once round and no more")
    }

    /// **Taken all together, every solved shape's threads stand as the stand's places do, and
    /// not as their mirror** (Task 127): how well where they stand agrees with places set
    /// clockwise, turned to suit, against the same places set the other way. It needs no order
    /// from one thread to the next, and so is asked of the flat braids too. 変わり唐八つ組 agrees
    /// 0.68 (its mirror 0.18), two of its eight in the middle of the cord as 唐八つ組's are
    /// (0.74, its mirror 0.25), and is asked a little less than the others (Task 134).
    @Test(arguments: BraidPresetCatalog.presets.map(\.id.rawValue))
    func theSolidStandsAsTheStandDoesAndNotItsMirror(id: String) throws {
        let section = try SharedMeshes.section(id)
        var clockwise = SIMD2<Double>.zero, mirrored = SIMD2<Double>.zero
        var size = 0.0
        for thread in section.threads {
            let starts = section.silks.filter { $0.thread == thread.number }.compactMap(\.points.first)
            let middle = starts.reduce(SIMD3<Float>(), +) / Float(starts.count)
            let (y, z) = (Double(middle.y), Double(middle.z))
            let angle = 2 * Double.pi * Double(thread.number) / Double(section.threads.count)
            // Turned back by its place's angle, a thread that agrees points the way they all do.
            clockwise += SIMD2(y * cos(angle) - z * sin(angle), y * sin(angle) + z * cos(angle))
            mirrored += SIMD2(y * cos(angle) + z * sin(angle), z * cos(angle) - y * sin(angle))
            size += y * y + z * z
        }
        let whole = (size * Double(section.threads.count)).squareRoot()
        let (fit, reversed) = (simd_length(clockwise) / whole, simd_length(mirrored) / whole)
        #expect(fit > (id == "kawari-kara-yatsu-8" ? 0.65 : 0.7) && fit > reversed + 0.2, "\(id): \(fit), and its mirror \(reversed)")
    }

    /// **S leans one way and Z the other**: a section of S turns clockwise seen
    /// from 天 — up the braid the threads go round like the middle stroke of an S —
    /// and Z's is its mirror, as thick and as long.
    @Test func theSolidsOfSAndZTurnOppositeWays() throws {
        let s = try SharedMeshes.section("yatsu-kongo-s-8")
        let z = try SharedMeshes.section("yatsu-kongo-z-8")
        #expect(s.turn < 0 && s.turn == -z.turn)
        #expect(s.length == z.length)
        #expect(s.outline.widest == z.outline.widest && s.outline.narrowest == z.outline.narrowest)
    }

    // MARK: - 4. The scene

    /// **The scene is not a mirror.** RealityKit is right-handed and the camera
    /// stands on `+z` looking at the origin with `+y` up, so `+x`, which is towards
    /// 天, is to the right.
    @Test func theSceneIsNotAMirror() {
        let eye = SIMD3<Float>(0, 0, BraidSolidScene.cameraDistance)
        let forward = simd_normalize(-eye)
        let right = cross(forward, SIMD3<Float>(0, 1, 0))
        #expect(simd_distance(right, SIMD3(1, 0, 0)) < 1e-6)
    }

    // MARK: - Maru-genji at the stand

    /// **Maru-genji sends its threads both ways round the stand** (the author,
    /// 2026-09-11): of the steps the threads take in one repeat, sixteen each are
    /// -6, -1, +1 and +6 slots. There is no one way round to compare with S and Z.
    @Test func maruGenjiGoesBothWaysRoundTheStand() throws {
        let stand = BraidMethodCatalog.stand16
        let worked = try #require(BraidMethodCatalog.maruGenji16Recipe.worked(on: stand))
        var steps = [Int: Int]()
        for course in worked.derivation.courses {
            for row in 0..<worked.derivation.repeatCycleCount {
                let step = Self.shortestWayRound(
                    from: course.slots[row], to: course.slots[row + 1], around: 16
                )
                steps[step, default: 0] += 1
            }
        }
        #expect(steps == [-6: 16, -1: 16, 1: 16, 6: 16])
        #expect(worked.section.order == stand.positionIDs)
    }

    // MARK: - Maru-genji's mirror, settled by arithmetic and not by a photograph

    /// **A mirror of maru-genji is maru-genji** (Task 034, 2026-09-12). So "which of
    /// the two the drawer shows" was never a question about the braid, and the
    /// source from outside that Task 032 stopped for is not needed.
    ///
    /// Task 032 found the drawn face holding the occupancy history's columns the
    /// other way round, recorded it and stopped: **which of the two is the real
    /// braid wanted a source from outside.** It does not. Reflect the history's
    /// ring and it comes back to itself.
    ///
    /// **The ring is all sixteen slots, not the eight columns of the face.** A
    /// mirror of a tube carries a slot to a slot; folding the ring into the
    /// closing's pairs first would have to argue the fold survives the mirror.
    ///
    /// **Free: where round the ring the reading starts and which cycle it starts
    /// on.** A tube has no origin and no mark (`BraidTubeFigure`). **Free too: which
    /// thread is called which.** A thread is named by the slot it starts at, and
    /// that is a name; what the braid is made of is which cells hold one thread. So
    /// a match is a match up to a bijection of the names — one bijection, the same
    /// for all sixty-four cells.
    ///
    /// **Not free: which end the braiding point is.** Rows are cycles in time and a
    /// braid grows one way. **That the reading turned end for end never fits is what
    /// shows this check can tell a difference where there is one** — the freedoms
    /// above do not let everything through.
    @Test func maruGenjiIsCarriedOntoItselfByAMirrorOfTheRing() throws {
        let stand = BraidMethodCatalog.stand16
        let worked = try #require(BraidMethodCatalog.maruGenji16Recipe.worked(on: stand))
        let ring = stand.positionCount
        let rows = worked.derivation.repeatCycleCount
        #expect(rows == 4)
        #expect(worked.section.order == stand.positionIDs)
        let occupancy = try #require(BraidOccupancy.history(
            of: worked.method, on: stand, crossSection: worked.section, cycles: rows
        ))
        let grid = try #require(occupancy.grid(atColumns: Array(0..<ring), rows: rows))

        /// The history read from `axis` round the ring — the other way round when
        /// mirrored — and from cycle `shift` along it.
        func read(mirrored: Bool, from axis: Int, withTheCycles: Bool, startingAt shift: Int) -> [[Int]] {
            (0..<rows).map { row in
                let cycle = ((shift + (withTheCycles ? row : -row)) % rows + rows) % rows
                return (0..<ring).map { slot in
                    grid[cycle][((axis + (mirrored ? -slot : slot)) % ring + ring) % ring]
                }
            }
        }

        /// The one bijection of thread names carrying `reading` onto the history,
        /// or `nil` when no single one does.
        func names(carrying reading: [[Int]]) -> [Int: Int]? {
            var forward = [Int: Int]()
            var backward = [Int: Int]()
            for row in 0..<rows {
                for slot in 0..<ring {
                    let from = reading[row][slot]
                    let to = grid[row][slot]
                    if let already = forward[from], already != to { return nil }
                    if let already = backward[to], already != from { return nil }
                    forward[from] = to
                    backward[to] = from
                }
            }
            return forward
        }

        /// Every axis and offset a reading of this kind fits at, axis by axis.
        func fits(mirrored: Bool, withTheCycles: Bool) -> [[Int]] {
            (0..<ring).flatMap { axis in
                (0..<rows).filter {
                    names(carrying: read(mirrored: mirrored, from: axis,
                                         withTheCycles: withTheCycles, startingAt: $0)) != nil
                }.map { [axis, $0] }
            }
        }
        func every(_ axes: [Int]) -> [[Int]] { axes.flatMap { axis in (0..<rows).map { [axis, $0] } } }

        // **The mirror fits**, on four axes, at every offset along the braid.
        #expect(fits(mirrored: true, withTheCycles: true) == every([3, 7, 11, 15]))
        // Without a mirror, the turns that fit are the braid's own four-fold
        // symmetry — so the axes above are not the ring coming back by a turn.
        #expect(fits(mirrored: false, withTheCycles: true) == every([0, 4, 8, 12]))
        // Turned end for end, nothing fits either way round.
        #expect(fits(mirrored: true, withTheCycles: false).isEmpty)
        #expect(fits(mirrored: false, withTheCycles: false).isEmpty)

        // **The names the mirror needs are not the search's doing.** On the axis
        // through the gap between slots 1 and 2, read from the first cycle, the
        // bijection is that same mirror: the thread starting at a slot goes to the
        // thread starting at the slot's own reflection.
        let across = try #require(names(carrying: read(mirrored: true, from: 3,
                                                       withTheCycles: true, startingAt: 0)))
        for thread in 1...ring {
            #expect(across[thread] == ((3 - (thread - 1)) % ring + ring) % ring + 1, "thread \(thread)")
        }
        // Each of the four axes runs through a gap between slots and holds none of
        // them still, which is why 3, 7, 11 and 15 are odd and 1, 5, 9, 13 are not
        // among them.
        for axis in [3, 7, 11, 15] {
            #expect(!(0..<ring).contains { ((axis - $0) % ring + ring) % ring == $0 }, "axis \(axis)")
        }
    }

    /// **Book A's own colouring agrees through the mirror too, and that is the
    /// weaker of the two statements** (Task 034, 2026-09-12).
    ///
    /// The one above is about which cells hold one thread. This one is about what
    /// a particular colouring paints, and **a colouring symmetric enough would
    /// match through a mirror whether the threads did or not.** It decides nothing
    /// on its own; it is fixed here because it is what the app draws, and so that
    /// the two are not taken for the same fact.
    ///
    /// It fits on two of the four axes rather than all four, and one of those needs
    /// an offset of two cycles: **the colouring is less symmetric than the braid**,
    /// not more.
    @Test func bookAsColouringOfMaruGenjiAgreesThroughTheMirrorAsWeakerEvidence() throws {
        let stand = BraidMethodCatalog.stand16
        let recipe = BraidMethodCatalog.maruGenji16Recipe
        let worked = try #require(recipe.worked(on: stand))
        let ring = stand.positionCount
        let rows = worked.derivation.repeatCycleCount
        let occupancy = try #require(BraidOccupancy.history(
            of: worked.method, on: stand, crossSection: worked.section, cycles: rows
        ))
        let grid = try #require(occupancy.grid(atColumns: Array(0..<ring), rows: rows))

        var colourOfThread = [Int: ThreadColorID]()
        for assignment in recipe.colouring { colourOfThread[assignment.position] = assignment.colorID }
        let painted = try grid.map { row in
            try row.map { try #require(colourOfThread[$0]) }
        }

        // Colours are not names to be permuted: a mirror that needed the colours
        // renamed would be a different braid painted alike.
        var found = [[Int]]()
        for axis in 0..<ring {
            for shift in 0..<rows {
                let reading = (0..<rows).map { row in
                    (0..<ring).map { slot in
                        painted[(shift + row) % rows][((axis - slot) % ring + ring) % ring]
                    }
                }
                if reading == painted { found.append([axis, shift]) }
            }
        }
        #expect(found == [[7, 2], [15, 0]])
    }
}
