import Foundation
import simd
import Testing
@testable import Kumihimo

/// Task 098: **the solved sections, read as `Scripts/task097/FORMAT.md` says.**
struct BraidSilkSectionTests {
    /// What the research's own tables say: of the five, FORMAT.md (Task 097), of
    /// 角八つ組, Task 101, of 十六金剛ねじり組, Task 105 (written out with its
    /// mirror, the S, by Task 110), of 八つ金剛返し組, Task 112, of 江戸八つ組,
    /// Task 123, of 八つ瀬組, Task 124, of 唐八つ組, Task 125, of 江戸源氏組, Task 126,
    /// of 十二平唐組, Task 127, of 綾杉組, Task 128, of 内記組, Task 131, of
    /// 鎖つなぎ組 and 八つ土筆組, Task 133, of 変わり唐八つ組, Task 134, and of 十六金剛組,
    /// 十二金剛組 (the Z the S's mirror in both) and 十六金剛返し組, Task 139.
    struct Expected: Sendable, CustomTestStringConvertible {
        let id: String
        let silksByThread: [Int: Int]
        let points: Int
        let homeAfter: Int
        var testDescription: String { id }
    }

    static let all: [Expected] = [
        Expected(id: "maru-yotsu-4", silksByThread: even(4, 19), points: 3_192, homeAfter: 2),
        Expected(id: "yatsu-kongo-s-8", silksByThread: even(8, 10), points: 6_064, homeAfter: 1),
        Expected(id: "yatsu-kongo-z-8", silksByThread: even(8, 10), points: 6_064, homeAfter: 1),
        Expected(id: "yatsu-kongo-gaeshi-8", silksByThread: even(8, 10), points: 18_199, homeAfter: 1),
        // The weft threads, 3 to 6 and 11 to 14, are of seven.
        Expected(
            id: "hira-genji-16",
            silksByThread: even(16, 10).merging(
                [3, 4, 5, 6, 11, 12, 13, 14].map { ($0, 7) }, uniquingKeysWith: { $1 }
            ),
            points: 4_917, homeAfter: 4
        ),
        Expected(id: "maru-genji-16", silksByThread: even(16, 10), points: 5_085, homeAfter: 4),
        Expected(id: "kaku-yatsu-8", silksByThread: even(8, 10), points: 1_852, homeAfter: 4),
        Expected(id: "edo-yatsu-8", silksByThread: even(8, 10), points: 2_546, homeAfter: 4),
        Expected(id: "yatsuse-8", silksByThread: even(8, 10), points: 3_129, homeAfter: 4),
        Expected(id: "kara-yatsu-8", silksByThread: even(8, 10), points: 2_542, homeAfter: 4),
        Expected(id: "kawari-kara-yatsu-8", silksByThread: even(8, 10), points: 2_649, homeAfter: 4),
        Expected(id: "kusari-tsunagi-8", silksByThread: even(8, 10), points: 3_637, homeAfter: 2),
        Expected(id: "yatsu-tsukushi-8", silksByThread: even(8, 10), points: 5_328, homeAfter: 2),
        // The threads of 1面 and 3面 are of four and a half times as many.
        Expected(
            id: "edo-genji-12",
            silksByThread: even(12, 6).merging([1, 2, 7, 8].map { ($0, 27) }, uniquingKeysWith: { $1 }),
            points: 6_403, homeAfter: 4
        ),
        Expected(id: "juni-hirakara-12", silksByThread: even(12, 10), points: 3_385, homeAfter: 6),
        Expected(id: "ayasugi-12", silksByThread: even(12, 10), points: 3_039, homeAfter: 6),
        Expected(id: "juni-kongo-s-12", silksByThread: even(12, 10), points: 3_296, homeAfter: 4),
        Expected(id: "juni-kongo-z-12", silksByThread: even(12, 10), points: 3_296, homeAfter: 4),
        Expected(id: "juni-kongo-gaeshi-12", silksByThread: even(12, 10), points: 37_566, homeAfter: 1),
        Expected(id: "juroku-kongo-s-16", silksByThread: even(16, 10), points: 5_273, homeAfter: 4),
        Expected(id: "juroku-kongo-z-16", silksByThread: even(16, 10), points: 5_273, homeAfter: 4),
        Expected(id: "juroku-kongo-gaeshi-16", silksByThread: even(16, 10), points: 63_108, homeAfter: 1),
        Expected(id: "jyuroku-kongo-nejiri-16", silksByThread: even(16, 10), points: 4_325, homeAfter: 4),
        Expected(id: "jyuroku-kongo-nejiri-s-16", silksByThread: even(16, 10), points: 4_325, homeAfter: 4),
        Expected(id: "naiki-16", silksByThread: even(16, 10), points: 5_537, homeAfter: 8),
        Expected(id: "marukara-16", silksByThread: even(16, 10), points: 3_744, homeAfter: 8),
        Expected(id: "hirakara-16", silksByThread: even(16, 10), points: 4_097, homeAfter: 8),
    ]

    private static func even(_ threads: Int, _ silks: Int) -> [Int: Int] {
        Dictionary(uniqueKeysWithValues: (1...threads).map { ($0, silks) })
    }

    private static let ids = all.map(\.id)

    /// Where the research writes them: `copy_sections.sh`'s own list.
    private static let sources = [
        "Scripts/task097/export", "Scripts/task101/export", "Scripts/task110/export",
        "Scripts/task112/export", "Scripts/task123/export", "Scripts/task124/export",
        "Scripts/task125/export", "Scripts/task126/export", "Scripts/task127/export",
        "Scripts/task128/export", "Scripts/task131/export", "Scripts/task133/export", "Scripts/task134/export", "Scripts/task135/export",
        "Scripts/task136/export", "Scripts/task139/export", "Scripts/task140/export",
    ]

    // MARK: The files

    @Test func everyBraidOfTheAppHasItsSection() {
        #expect(Set(BraidMethodCatalog.recipes.map(\.id)) == Set(Self.ids))
        #expect(Set(BraidPresetCatalog.presets.map(\.id.rawValue)) == Set(Self.ids))
        for recipe in BraidMethodCatalog.recipes {
            #expect(BraidSilkLibrary.section(for: recipe)?.id == recipe.id)
        }
    }

    @Test(arguments: all)
    func aFileHoldsTheThreadsAndSilksTheFormatSays(_ expected: Expected) throws {
        let section = try BraidSilkSectionFile.read(id: expected.id, from: .main)
        let recipe = try #require(BraidMethodCatalog.recipes.first { $0.id == expected.id })

        // A colouring's places are the threads' numbers.
        #expect(section.threads.map(\.number).sorted() == recipe.colouring.map(\.position).sorted())
        #expect(Dictionary(uniqueKeysWithValues: section.threads.map { ($0.number, $0.silkCount) })
                == expected.silksByThread)
        #expect(Dictionary(grouping: section.silks, by: \.thread).mapValues(\.count)
                == expected.silksByThread)
        #expect(section.silks.reduce(0) { $0 + $1.points.count } == expected.points)
        #expect(section.threadsHomeAfter == expected.homeAfter)
        #expect(section.silkDiameter > 0 && section.length > 0)
        #expect(section.outline.widest >= section.outline.narrowest)
        #expect(section.silks.allSatisfy { $0.points.allSatisfy { $0.x.isFinite && $0.y.isFinite && $0.z.isFinite } })
    }

    /// **The app's files are the research's, byte for byte**: the research's are the
    /// source of record, and `Scripts/task098/copy_sections.sh` is the only way they
    /// get here. Each is in one of its `sources` and no other.
    @Test(arguments: ids, ["json", "f32"])
    func theAppsFilesAreTheResearchs(id: String, kind: String) throws {
        let repository = URL(fileURLWithPath: #filePath)
            .deletingLastPathComponent().deletingLastPathComponent()
        let written = Self.sources.map { repository.appending(path: "\($0)/\(id).\(kind)") }
            .filter { FileManager.default.fileExists(atPath: $0.path) }
        #expect(written.count == 1)
        let source = try Data(contentsOf: try #require(written.first))
        let url = try #require(Bundle.main.url(forResource: id, withExtension: kind))
        #expect(try Data(contentsOf: url) == source)
    }

    // MARK: Sections joined up

    /// **Two sections laid end to end meet**: every silk ends where the one it goes
    /// on as begins, to a hundred-thousandth of D.
    @Test(arguments: ids)
    func twoSectionsMeetWithoutAGap(id: String) throws {
        let section = try SharedMeshes.section(id)
        #expect(section.seamGaps.count == section.silks.count)
        #expect(try #require(section.seamGaps.max()) <= 1e-5)
    }

    /// Joined, a silk is one line: no step along it is longer than the longest there
    /// is inside a section, and the shared point is there once.
    @Test(arguments: ids)
    func aStrandRunsThroughTheSectionsAsOneLine(id: String) throws {
        let section = try SharedMeshes.section(id)
        func longestStep(_ points: [SIMD3<Double>]) -> Double {
            zip(points, points.dropFirst()).map { simd_distance($0, $1) }.max() ?? 0
        }
        func shortestStep(_ points: [SIMD3<Double>]) -> Double {
            zip(points, points.dropFirst()).map { simd_distance($0, $1) }.min() ?? 0
        }
        let one = section.strands(through: 0..<1)
        let longest = one.map { longestStep($0.points) }.max() ?? 0
        let many = section.strands(through: -2..<3)
        #expect(many.count == section.silks.count)
        for strand in many {
            #expect(longestStep(strand.points) <= longest + 1e-5)
            #expect(shortestStep(strand.points) > 1e-4)
        }
        // Five sections' points, less the four shared.
        #expect(many.reduce(0) { $0 + $1.points.count }
                == 5 * section.silks.reduce(0) { $0 + $1.points.count } - 4 * section.silks.count)
    }

    /// **A colour stays with its thread across a seam**: a silk followed into the
    /// next section is of the thread whose colour it had.
    @Test(arguments: ids)
    func aThreadKeepsItsNumberFromSectionZero(id: String) throws {
        let section = try SharedMeshes.section(id)
        for index in -5...5 {
            let (here, next) = (
                section.threadsOfSectionZero(inSection: index),
                section.threadsOfSectionZero(inSection: index + 1)
            )
            #expect(Set(here.values) == Set(section.threads.map(\.number)))
            for silk in section.silks {
                #expect(here[silk.thread] == next[section.silks[silk.next].thread])
            }
        }
        // Home after as many sections as the file says, and not before.
        let home = section.threadsOfSectionZero(inSection: 0)
        #expect(home.allSatisfy { $0.key == $0.value })
        #expect(section.threadsOfSectionZero(inSection: section.threadsHomeAfter) == home)
        for index in 1..<max(section.threadsHomeAfter, 1) {
            #expect(section.threadsOfSectionZero(inSection: index) != home)
        }
    }

    // MARK: Files that are not right

    private func file(_ id: String = "maru-yotsu-4") throws -> (header: Data, points: Data) {
        func data(_ kind: String) throws -> Data {
            try Data(contentsOf: try #require(Bundle.main.url(forResource: id, withExtension: kind)))
        }
        return (try data("json"), try data("f32"))
    }

    private func edited(_ header: Data, _ edit: (inout [String: Any]) throws -> Void) throws -> Data {
        var object = try #require(try JSONSerialization.jsonObject(with: header) as? [String: Any])
        try edit(&object)
        return try JSONSerialization.data(withJSONObject: object)
    }

    @Test func aMissingFileSaysWhich() {
        #expect(throws: BraidSilkSectionFile.ReadError.missingFile("no-such-braid.json")) {
            try BraidSilkSectionFile.read(id: "no-such-braid", from: .main)
        }
    }

    @Test func anotherVersionIsNotReadAsThisOne() throws {
        let (header, points) = try file()
        let later = try edited(header) { $0["formatVersion"] = 2 }
        #expect(throws: BraidSilkSectionFile.ReadError.unknownFormat("kumihimo-section", version: 2)) {
            try BraidSilkSectionFile.section(header: later, points: points)
        }
    }

    /// Cut short, or one byte changed: not the points the header was written with.
    @Test func pointsThatAreNotTheHeadersAreRefused() throws {
        let (header, points) = try file()
        var changed = points
        changed[changed.startIndex + 5] ^= 1
        for wrong in [Data(points.dropLast(12)), changed, Data()] {
            #expect(throws: BraidSilkSectionFile.ReadError.pointsDoNotMatchHeader) {
                try BraidSilkSectionFile.section(header: header, points: wrong)
            }
        }
        #expect(try BraidSilkSectionFile.section(header: header, points: points).id == "maru-yotsu-4")
    }

    /// A silk that goes on as one that is not there, or as one of another thread, is
    /// refused rather than indexed.
    @Test func aHeaderThatDoesNotHoldTogetherIsRefused() throws {
        let (header, points) = try file()
        let offTheEnd = try edited(header) { object in
            var silks = try #require(object["silks"] as? [String: Any])
            var next = try #require(silks["next"] as? [Int])
            next[0] = 999
            silks["next"] = next
            object["silks"] = silks
        }
        #expect(throws: BraidSilkSectionFile.ReadError.inconsistentHeader("silks")) {
            try BraidSilkSectionFile.section(header: offTheEnd, points: points)
        }
        let anotherThreads = try edited(header) { object in
            var silks = try #require(object["silks"] as? [String: Any])
            var next = try #require(silks["next"] as? [Int])
            next.swapAt(0, next.count - 1)
            silks["next"] = next
            object["silks"] = silks
        }
        #expect(throws: BraidSilkSectionFile.ReadError.inconsistentHeader("next")) {
            try BraidSilkSectionFile.section(header: anotherThreads, points: points)
        }
    }
}
