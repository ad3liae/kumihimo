import Foundation
import Testing
@testable import Kumihimo

/// Task 067, Task 068: **the step animation works every braid as its book
/// does, on one working** (`BraidBookWorking`): on a disk, a step that goes
/// over a thread is a hand and one that goes over none an adjustment; on a
/// round stand's faces, the book's two-handed carries. **Inside a dan no
/// thread moves but as the book moves it; once the dan is done, every thread is
/// set back in the starting form**, the islands matched the way that turns them
/// least. **What is shown is a round of dans told by places** (Task 068 追補1),
/// the same dan running shown once.
@MainActor
struct BraidBookWorkingTests {
    private func working(_ recipe: BraidRecipe) throws -> BraidBookWorking {
        let stand = try #require(BraidMethodCatalog.stand(for: recipe))
        return try #require(BraidBookWorking(recipe: recipe, stand: stand))
    }

    private func recipe(_ id: String) throws -> BraidRecipe {
        try #require(BraidMethodCatalog.recipes.first { $0.id == id })
    }

    /// The threads in order round the stand, as the seats put them.
    private func order(_ seats: [Int: BraidBookWorking.Seat]) -> [Int] {
        seats.sorted { $0.value.turn < $1.value.turn }.map(\.key)
    }

    /// The same order round, from wherever it is begun.
    private func sameRound(_ one: [Int], _ other: [Int]) -> Bool {
        guard one.count == other.count, let first = one.first, let start = other.firstIndex(of: first) else {
            return false
        }
        return one == Array(other[start...] + other[..<start])
    }

    /// Where the tables leave the threads after one pass, place by place.
    private func tablesPass(_ recipe: BraidRecipe) throws -> [Int: Int] {
        let stand = try #require(BraidMethodCatalog.stand(for: recipe))
        var state = BraidStandState.start(on: stand)
        for method in try #require(recipe.methods(on: stand)) {
            state = try #require(BraidWorking.cycle(of: method, from: state)).endState
        }
        return try #require(state.threadByPosition)
    }

    /// Where a hand leaves the threads for the next: set back, if it ends a dan.
    private func leaves(_ hand: BraidBookWorking.Hand) -> [Int: BraidBookWorking.Seat] {
        hand.setting ?? hand.after
    }

    /// **Half the least gap between two neighbouring islands of the start**, in
    /// turns: as far as a setting may move a thread.
    private func halfTheGap(_ working: BraidBookWorking) throws -> Double {
        let islands = working.islandsAtStart
        var gaps = [Double]()
        for (index, island) in islands.enumerated() {
            let next = islands[(index + 1) % islands.count]
            let last = try #require(island.last.flatMap { working.homes[$0] })
            let first = try #require(next.first.flatMap { working.homes[$0] })
            gaps.append(BraidBookWorking.unit(first.turn - last.turn))
        }
        return try #require(gaps.min()) / 2
    }

    // MARK: 1. Hands and adjustments

    /// **As many hands and adjustments a pass as the books have**: 八つ金剛 and 十六金剛組 8 and
    /// none, 十二金剛組 6 and none, 返し組 56 and none (six dan of four each way and two hand-overs of
    /// four, p.38–39), 十六金剛ねじり組 4 and none (p.88–89), 江戸八つ組 and 八つ瀬組 10
    /// and none (p.64, p.66, a figure a hand, Task 123, Task 124), 唐八つ組 and 変わり唐八つ組 7 and none (p.60–63, likewise,
    /// Task 125, Task 134), and on the round stand 丸四つ組 2 (p.52), 鎖つなぎ組 4 (p.54–55), 八つ土筆組 6 (p.56–57),
    /// 丸源氏 4, 平源氏 6, 角八つ組 4 (p.58–59), 江戸源氏組 4 (p.74–75) and 十二平唐組 4 (p.72–73),
    /// none with an adjustment. **綾杉組 6 (p.76–77), each with four** (Task 128): the other four
    /// threads of the group whose two it carries, moved on as the hand settles. 丸唐組 4 and none, 平唐組 4 and none (the recipe book's p.66 and p.67, Tasks 135 and 136). **内記組 8 and 12**
    /// (the recipe book's p.68–69, Task 131): the pairs close up after six of its hands.
    @Test(arguments: [
        ("yatsu-kongo-s-8", 8, 0), ("yatsu-kongo-z-8", 8, 0), ("yatsu-kongo-gaeshi-8", 56, 0), ("maru-yotsu-4", 2, 0),
        ("maru-genji-16", 4, 0), ("hira-genji-16", 6, 0), ("kaku-yatsu-8", 4, 0), ("edo-yatsu-8", 10, 0),
        ("yatsuse-8", 10, 0), ("kara-yatsu-8", 7, 0), ("kawari-kara-yatsu-8", 7, 0), ("kusari-tsunagi-8", 4, 0), ("yatsu-tsukushi-8", 6, 0),
        ("edo-genji-12", 4, 0), ("juni-hirakara-12", 4, 0),
        ("ayasugi-12", 6, 24), ("juni-kongo-s-12", 6, 0), ("juni-kongo-z-12", 6, 0), ("juni-kongo-gaeshi-12", 48, 0),
        ("juroku-kongo-s-16", 8, 0), ("juroku-kongo-z-16", 8, 0), ("juroku-kongo-gaeshi-16", 64, 0),
        ("jyuroku-kongo-nejiri-16", 4, 0), ("jyuroku-kongo-nejiri-s-16", 4, 0), ("marukara-16", 4, 0), ("hirakara-16", 4, 0), ("naiki-16", 8, 12),
    ])
    func handsAndAdjustmentsAPass(recipeID: String, hands: Int, adjustments: Int) throws {
        let pass = try working(try recipe(recipeID)).hands
        #expect(pass.count == hands, "\(recipeID)")
        #expect(pass.reduce(0) { $0 + $1.adjustments.count } == adjustments, "\(recipeID)")
    }

    /// **A dan as the books print it** (Task 068 1.2.1): 八つ金剛 S・Z 4 hands
    /// (p.36–37), 返し組 4, its hand-overs too (p.38), 丸四つ組 2 (p.52), 丸源氏 4
    /// (p.95), 平源氏 6 (p.96–97), 角八つ組 4 (p.58–59), 江戸八つ組 10 (p.64), 八つ瀬組 10 (p.66–67),
    /// 唐八つ組 7 (p.60–61), 変わり唐八つ組 7 (p.62–63), 鎖つなぎ組 4 (p.54–55), 八つ土筆組 6 (p.56–57), 江戸源氏組 4 (p.74–75), 十二平唐組 4 (p.72–73),
    /// 綾杉組 6 (p.76–77), 十二金剛組 S・Z 3 (p.40–41),
    /// 十六金剛組 S・Z 4 (p.44–45), 十六金剛ねじり組 Z・S 4 (p.88–89), 丸唐組 4 and 平唐組 4 (the recipe book's p.66 and p.67), 内記組 8 (the recipe book's p.68–69).
    @Test(arguments: [
        ("yatsu-kongo-s-8", 4), ("yatsu-kongo-z-8", 4), ("yatsu-kongo-gaeshi-8", 4), ("maru-yotsu-4", 2),
        ("maru-genji-16", 4), ("hira-genji-16", 6), ("kaku-yatsu-8", 4), ("edo-yatsu-8", 10), ("yatsuse-8", 10),
        ("kara-yatsu-8", 7), ("kawari-kara-yatsu-8", 7), ("kusari-tsunagi-8", 4), ("yatsu-tsukushi-8", 6),
        ("edo-genji-12", 4), ("juni-hirakara-12", 4), ("ayasugi-12", 6),
        ("juni-kongo-s-12", 3), ("juni-kongo-z-12", 3), ("juroku-kongo-s-16", 4), ("juroku-kongo-z-16", 4),
        ("juroku-kongo-gaeshi-16", 4), ("juni-kongo-gaeshi-12", 3),
        ("jyuroku-kongo-nejiri-16", 4), ("jyuroku-kongo-nejiri-s-16", 4), ("marukara-16", 4), ("hirakara-16", 4), ("naiki-16", 8),
    ])
    func handsADanAreTheBooks(recipeID: String, hands: Int) throws {
        let working = try working(try recipe(recipeID))
        #expect(working.handsADan == hands, "\(recipeID)")
        #expect(working.hands.count % hands == 0, "\(recipeID)")
    }

    /// **On a disk, every hand's carry goes over a thread and every adjustment
    /// over none.**
    @Test(arguments: [
        "yatsu-kongo-s-8", "yatsu-kongo-z-8", "yatsu-kongo-gaeshi-8", "juni-kongo-s-12", "juni-kongo-z-12", "juni-kongo-gaeshi-12",
        "juroku-kongo-s-16", "juroku-kongo-z-16", "juroku-kongo-gaeshi-16",
        "jyuroku-kongo-nejiri-16",
        "jyuroku-kongo-nejiri-s-16", "naiki-16",
    ])
    func aHandGoesOverAThreadAndAnAdjustmentOverNone(recipeID: String) throws {
        let working = try working(try recipe(recipeID))
        for hand in working.hands {
            #expect(hand.carries.allSatisfy { !$0.over.isEmpty }, "\(recipeID)")
            #expect(hand.adjustments.allSatisfy { $0.over.isEmpty }, "\(recipeID)")
        }
    }

    // MARK: 2. Nothing moves inside a dan

    /// **Inside a dan no thread moves but as the book moves it** (Task 068 3.1):
    /// a thread the hand neither carries nor adjusts stands where it stood,
    /// through the carry and the settle; and each hand begins where the one
    /// before left the threads.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func nothingMovesInsideADan(recipeID: String) throws {
        let working = try working(try recipe(recipeID))
        var leftAt = working.homes
        for (index, hand) in working.hands.enumerated() {
            #expect(hand.before == leftAt, "\(recipeID) hand \(index + 1)")
            let moved = Set((hand.carries + hand.adjustments).map(\.thread))
            for (thread, seat) in hand.before where !moved.contains(thread) {
                #expect(hand.afterCarrying[thread] == seat && hand.after[thread] == seat,
                        "\(recipeID) hand \(index + 1): thread \(thread)")
            }
            leftAt = leaves(hand)
        }
    }

    /// **八つ金剛 S keeps the book's slits through a dan**: after hand 1 the north
    /// island is three threads and the south one (p.37 figure 1), and they are
    /// only set back, two to each of north, east, south and west, once hand 4
    /// is done.
    @Test func kongoSKeepsTheBooksSlitsThroughADan() throws {
        let working = try working(try recipe("yatsu-kongo-s-8"))
        #expect(working.hands[0].islands.map(\.count) == [3, 2, 1, 2])
        #expect(working.hands[0].setting == nil)
        #expect(working.hands[3].endsADan && working.hands[3].setting != nil)
        let middles = working.islandsAtStart.compactMap { island -> Double? in
            let turns = island.compactMap { working.homes[$0]?.turn }
            guard let first = turns.first else { return nil }
            return BraidBookWorking.unit(first + turns.map { BraidBookWorking.between(first, $0) }.reduce(0, +) / Double(turns.count))
        }
        let quarters: [Double] = [0, 0.25, 0.5, 0.75]
        #expect(zip(middles, quarters).allSatisfy { abs(BraidBookWorking.between($0, $1)) < 1e-9 }, "\(middles)")
    }

    // MARK: 3. Setting back at the end of a dan

    /// **Only after a dan's last hand, and then every thread stands in the
    /// starting form** (Task 068 3.2): 八つ金剛 2/2/2/2, 丸源氏 4/4/4/4, each
    /// place taken once. **A hand-over is set back once, after all its hands** (Task 137).
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func setBackOnlyAtTheEndOfADan(recipeID: String) throws {
        let working = try working(try recipe(recipeID))
        let homes = Set(working.homes.values.map { [$0.turn, $0.radius] })
        var handsDone = 0
        for (index, hand) in working.hands.enumerated() {
            handsDone += 1
            let next = index + 1 < working.hands.count ? working.hands[index + 1] : nil
            #expect(hand.endsADan == (hand.isHandOver ? next?.isHandOver != true : handsDone == working.handsADan),
                    "\(recipeID) hand \(index + 1)")
            if hand.endsADan { handsDone = 0 }
            if !hand.endsADan {
                #expect(hand.setting == nil, "\(recipeID) hand \(index + 1)")
            } else {
                #expect(Set(leaves(hand).values.map { [$0.turn, $0.radius] }) == homes,
                        "\(recipeID) hand \(index + 1)")
            }
        }
    }

    /// **A setting turns the threads the least it can** (Task 068 2.1): no
    /// thread moves further than half the gap to the next island. 丸四つ組's
    /// threads already stand in the starting form after every dan, so it has
    /// none; 八つ金剛's moves each thread a drawn notch.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func aSettingMovesNoThreadPastHalfTheGap(recipeID: String) throws {
        let working = try working(try recipe(recipeID))
        let half = try halfTheGap(working)
        var most = 0.0
        for hand in working.hands {
            guard let setting = hand.setting else { continue }
            for (thread, to) in setting {
                let from = try #require(hand.after[thread])
                most = max(most, abs(BraidBookWorking.between(from.turn, to.turn)))
            }
        }
        #expect(most <= half + 1e-9, "\(recipeID): \(most) against \(half)")
    }

    @Test func maruYotsuHasNothingToSetBack() throws {
        #expect(try working(try recipe("maru-yotsu-4")).hands.allSatisfy { $0.setting == nil })
        let kongo = try working(try recipe("yatsu-kongo-s-8"))
        let notch = kongo.geometry.notchTurn(notches: BookDiskKongo.notchCount)
        for hand in kongo.hands {
            guard let setting = hand.setting else { continue }
            for (thread, to) in setting {
                let from = try #require(hand.after[thread])
                #expect(abs(abs(BraidBookWorking.between(from.turn, to.turn)) - notch) < 1e-9)
            }
        }
    }

    // MARK: 4. On the round stand's faces

    /// **A thread laid on a face goes between the two it is laid between**, and
    /// in towards the middle when there is no room there: 丸源氏's hand 1 lays
    /// 3面's two ends between 1面's two middle threads (p.94).
    @Test func aThreadLaidOnAFaceGoesBetweenItsNeighbours() throws {
        let working = try working(try recipe("maru-genji-16"))
        let first = working.hands[0]
        let left = try #require(first.before[16]).turn, right = try #require(first.before[1]).turn
        for carry in first.carries {
            let landing = try #require(first.afterCarrying[carry.thread])
            #expect(BraidBookWorking.between(left, landing.turn) > 0 && BraidBookWorking.between(landing.turn, right) > 0)
            #expect(landing.radius < 1)
        }
        // Every bobbin clear of every other, at the start and end of every hand.
        let apart = working.geometry.apartOnAFace
        for hand in working.hands {
            for seats in [hand.before, hand.after] {
                let all = Array(seats.values)
                for (index, one) in all.enumerated() {
                    for other in all[(index + 1)...] {
                        #expect(BraidBookWorking.distance(one, other) >= apart - 1e-9)
                    }
                }
            }
        }
    }

    /// **丸四つ組 is the textbook's** (p.52): 1面's thread to 3面 and 3面's to 1面
    /// clockwise, then 2面's to 4面 and 4面's to 2面 anticlockwise, each pair at
    /// once, each laid in the middle of the face its partner left.
    @Test func maruYotsuIsTheTextbooksRoundStand() throws {
        let working = try working(try recipe("maru-yotsu-4"))
        #expect(working.hands.count == 2)
        #expect(working.hands[0].carries.map(\.thread) == [1, 3])
        #expect(working.hands[0].carries.allSatisfy { $0.way == .clockwise })
        #expect(working.hands[1].carries.map(\.thread) == [4, 2])
        #expect(working.hands[1].carries.allSatisfy { $0.way == .anticlockwise })
        for hand in working.hands {
            #expect(Set(hand.after.values.map(\.turn)) == Set(working.homes.values.map(\.turn)))
        }
    }

    // MARK: 5. The same braid as the tables

    /// **After a pass the threads stand in the order the tables leave them**,
    /// round the stand, whatever the stand has been turned by — **the order
    /// only, not the way round they went**, which never reaches the tables'
    /// `BraidMethod` (Task 068 2.3).
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func aPassLeavesTheOrderTheTablesDo(recipeID: String) throws {
        let recipe = try recipe(recipeID)
        let working = try working(recipe)
        let last = try #require(working.hands.last)
        let tables = try tablesPass(recipe)
        let byTables = tables.keys.sorted().compactMap { tables[$0] }
        #expect(sameRound(order(leaves(last)), byTables), "\(recipeID): \(order(leaves(last))) \(byTables)")
    }

    /// **On the textbook's round stand, one dan leaves every thread in the very
    /// place the table leaves it after one cycle** — 丸源氏 (p.94–95 against book C
    /// Fig.32), 平源氏 (p.96–97 against Fig.20), and 角八つ組 (p.58–59), 江戸源氏組
    /// (p.74–75), 十二平唐組 (p.72–73), 綾杉組 (p.76–77), 鎖つなぎ組 (p.54–55) and 八つ土筆組 (p.56–57), 丸唐組 and 平唐組 (the recipe book's p.66 and p.67), the
    /// hands against the same figures set down as a table, place for place.
    @Test(arguments: [
        "maru-genji-16", "hira-genji-16", "kaku-yatsu-8", "edo-genji-12", "juni-hirakara-12", "ayasugi-12",
        "kusari-tsunagi-8", "yatsu-tsukushi-8", "marukara-16", "hirakara-16",
    ])
    func aDanOnTheRoundStandIsACycleOfBookC(recipeID: String) throws {
        let recipe = try recipe(recipeID)
        let working = try working(recipe)
        let last = try #require(working.hands.last)
        var byPlace = [Int: Int]()
        for (thread, seat) in leaves(last) {
            if let place = working.homes.first(where: { $0.value == seat })?.key { byPlace[place] = thread }
        }
        let tables = try tablesPass(recipe)
        #expect(byPlace == tables)
    }

    // MARK: 6. Islands

    /// **Islands as they stand**: 2/2/2/2 for 八つ金剛, 4/4/4/4 for 丸源氏 and
    /// 6/4/2/4 after its first hand, one by one for 丸四つ組, 2/4/2/4 for 江戸源氏組, whose
    /// first hand empties 3面, 4/2/4/2 for 十二平唐組, and 6/6 for 綾杉組, whose 2面 and 4面 have
    /// none.
    @Test func theIslandsAreReadOffTheArrangement() throws {
        #expect(try working(try recipe("yatsu-kongo-s-8")).islandsAtStart.map(\.count) == [2, 2, 2, 2])
        let maru = try working(try recipe("maru-genji-16"))
        #expect(maru.islandsAtStart.map(\.count) == [4, 4, 4, 4])
        #expect(maru.hands[0].islands.map(\.count) == [6, 4, 2, 4])
        #expect(try working(try recipe("maru-yotsu-4")).islandsAtStart.map(\.count) == [1, 1, 1, 1])
        let edoGenji = try working(try recipe("edo-genji-12"))
        #expect(edoGenji.islandsAtStart.map(\.count) == [2, 4, 2, 4])
        #expect(edoGenji.hands[0].islands.map(\.count) == [4, 4, 4])
        let hirakara = try working(try recipe("juni-hirakara-12"))
        #expect(hirakara.islandsAtStart.map(\.count) == [4, 2, 4, 2])
        #expect(hirakara.hands.map { $0.islands.map(\.count) } == [[2, 3, 4, 3], [2, 4, 2, 4], [4, 3, 2, 3], [4, 2, 4, 2]])
        let ayasugi = try working(try recipe("ayasugi-12"))
        #expect(([ayasugi.islandsAtStart] + ayasugi.hands.map(\.islands)).allSatisfy { $0.map(\.count) == [6, 6] })
    }

    /// **Six, two, six, two** on a made-up disk of sixteen threads and 32
    /// notches: the same rule finds them.
    @Test func sixTwoSixTwoIsFoundByTheSameRule() throws {
        let slits = [1, 2, 3, 4, 5, 6, 9, 10, 17, 18, 19, 20, 21, 22, 25, 26]
        let base = BraidMethodCatalog.maruGenjiDisk
        let table = BraidDiskNotation(
            source: "made up", notchCount: 32, standPositionByRestingNotch: base.standPositionByRestingNotch,
            moves: base.moves, threadsPerStep: base.threadsPerStep, stepReading: base.stepReading,
            bookSteps: [BraidBookStep(moves: [BraidMove(from: 26, to: 27)]),
                        BraidBookStep(moves: [BraidMove(from: 27, to: 26)])]
        )
        let recipe = BraidRecipe(
            id: "made-up", name: "作りもの", notation: table, colouring: [], shape: BraidShapeValues(),
            startingSlits: BraidStartingSlits(notchCount: 32, placeOneOnward: slits), handsADan: 1
        )
        let working = try #require(BraidBookWorking(recipe: recipe, stand: BraidMethodCatalog.stand16))
        #expect(working.islandsAtStart.map(\.count).sorted() == [2, 2, 6, 6])
        #expect(working.islandsAtStart.map(\.count) == [6, 2, 6, 2] || working.islandsAtStart.map(\.count) == [2, 6, 2, 6])
    }

    // MARK: 7. A round

    /// **A round is the hands until they come round again on the stand**
    /// (Task 068 追補1): the same dan running is shown once. 八つ金剛 S・Z 4
    /// hands (the book's 「【1】〜【4】をくり返す」), 丸四つ組 2, 丸源氏 4, 平源氏 6,
    /// 角八つ組 4, 江戸八つ組 and 八つ瀬組 10, 唐八つ組 and 変わり唐八つ組 7, 鎖つなぎ組 4, 八つ土筆組 6, 江戸源氏組 and 十二平唐組 4,
    /// 綾杉組 6, 十二金剛組 S・Z 3, 十六金剛組 S・Z and 十六金剛ねじり組 Z・S 4.
    @Test(arguments: [
        ("yatsu-kongo-s-8", 4), ("yatsu-kongo-z-8", 4), ("maru-yotsu-4", 2),
        ("maru-genji-16", 4), ("hira-genji-16", 6), ("kaku-yatsu-8", 4), ("edo-yatsu-8", 10), ("yatsuse-8", 10),
        ("kara-yatsu-8", 7), ("kawari-kara-yatsu-8", 7), ("kusari-tsunagi-8", 4), ("yatsu-tsukushi-8", 6),
        ("edo-genji-12", 4), ("juni-hirakara-12", 4), ("ayasugi-12", 6),
        ("juni-kongo-s-12", 3), ("juni-kongo-z-12", 3), ("juroku-kongo-s-16", 4), ("juroku-kongo-z-16", 4),
        ("jyuroku-kongo-nejiri-16", 4), ("jyuroku-kongo-nejiri-s-16", 4), ("marukara-16", 4), ("hirakara-16", 4), ("naiki-16", 8),
    ])
    func aRoundIsOneDan(recipeID: String, hands: Int) throws {
        let working = try working(try recipe(recipeID))
        #expect(working.round.map(\.hands.count) == [hands], "\(recipeID)")
        #expect(working.round.map(\.repeats) == [1], "\(recipeID)")
    }

    /// **八つ金剛 S's pass is two dans, the same from place to place**: the
    /// second is the first worked again, told by the places the threads stand
    /// at — the same hands, the same ways, the same words.
    @Test func kongoSsTwoDansAreOneOnTheStand() throws {
        let working = try working(try recipe("yatsu-kongo-s-8"))
        #expect(working.hands.count == 8)
        #expect(working.round.count == 1 && working.round[0].hands.count == 4)
        // The threads do not stand where they began: the next round goes on from them.
        let ends = try #require(working.round.first?.ends)
        #expect(ends.contains { $0.key != $0.value })
    }

    /// **A dan ends with every thread at a place**, and where each goes is a
    /// turning of the places: no two threads to one.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func aDanTurnsThePlaces(recipeID: String) throws {
        let working = try working(try recipe(recipeID))
        let places = Set(working.homes.keys)
        for dan in working.round {
            #expect(Set(dan.ends.keys) == places && Set(dan.ends.values) == places, "\(recipeID)")
        }
    }

    /// **The working reads no braid's name**, and **the tables' own moves and
    /// names do not reach the derivation**: without the book's hands the tables
    /// give the same methods.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func theBooksHandsDoNotReachTheDerivation(recipeID: String) throws {
        let recipe = try recipe(recipeID)
        let stand = try #require(BraidMethodCatalog.stand(for: recipe))
        let bare = recipe.rounds.map {
            BraidDiskNotation(
                source: $0.source, notchCount: $0.notchCount,
                standPositionByRestingNotch: $0.standPositionByRestingNotch, moves: $0.moves,
                threadsPerStep: $0.threadsPerStep, stepReading: $0.stepReading
            )
        }
        let stripped = BraidRecipe(
            id: recipe.id, name: recipe.name, rounds: bare, colouring: recipe.colouring,
            shape: recipe.shape, orderRoundTheBraid: recipe.orderRoundTheBraid
        )
        #expect(stripped.methods(on: stand) == recipe.methods(on: stand))
        let renamed = BraidRecipe(
            id: "renamed", name: "別の名前", rounds: recipe.rounds, colouring: [],
            shape: recipe.shape, orderRoundTheBraid: recipe.orderRoundTheBraid,
            startingSlits: recipe.startingSlits, standHands: recipe.standHands, handsADan: recipe.handsADan
        )
        #expect(BraidBookWorking(recipe: renamed, stand: stand) == BraidBookWorking(recipe: recipe, stand: stand))
    }
}
