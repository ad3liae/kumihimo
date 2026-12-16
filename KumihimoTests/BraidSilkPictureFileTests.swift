import Foundation
import Testing
@testable import Kumihimo

/// Task 107: **the pictures the app carries are its sections', and come back as they
/// were drawn.** `Scripts/task107/draw_pictures.sh --check` draws all of them again
/// and compares; here only one is, which is enough to see that the drawing has changed.
struct BraidSilkPictureFileTests {
    private static let ids = BraidMethodCatalog.recipes.map(\.id)

    /// When this fails, the sections or their list have changed: run
    /// `Scripts/task107/draw_pictures.sh`.
    @Test(arguments: ids, BraidSilkPictureFile.heights)
    func everyBraidsPictureIsOfTheSectionTheAppHas(id: String, height: Int) throws {
        let header = try BraidSilkPictureFile.header(
            of: BraidSilkPictureFile.data(id: id, height: height, from: .main)
        )
        func file(_ kind: String) throws -> Data {
            try Data(contentsOf: #require(Bundle.main.url(forResource: id, withExtension: kind)))
        }
        #expect(header.id == id)
        #expect(header.width == BraidSilkPictureFile.width && header.height == height)
        #expect(header.section == BraidSilkPictureFile.sectionHash(
            header: try file("json"), points: try file("f32")
        ))
    }

    @Test func thereIsAPictureOfNothingElse() throws {
        let carried = Bundle.main.urls(
            forResourcesWithExtension: BraidSilkPictureFile.fileExtension, subdirectory: nil
        )
        #expect(Set(try #require(carried).map { $0.deletingPathExtension().lastPathComponent })
                == Set(Self.ids.flatMap { id in
                    BraidSilkPictureFile.heights.map { BraidSilkPictureFile.name(id: id, height: $0) }
                }))
    }

    /// **What is read back is what was drawn**, from the file the app carries and from
    /// one written here. When the first fails and the test above does not, the drawing
    /// has changed: run the same script.
    @Test func aPictureReadBackIsTheOneDrawn() throws {
        let (id, height) = ("maru-yotsu-4", BraidSilkPictureFile.heights[0])
        let drawn = try #require(BraidSilkPicture(
            section: SharedMeshes.section(id), mesh: SharedMeshes.mesh(id),
            width: BraidSilkPictureFile.width, height: height
        ))
        let carried = try BraidSilkPictureFile.read(id: id, height: height, from: .main)
        let written = try BraidSilkPictureFile.picture(
            from: BraidSilkPictureFile.data(of: drawn, id: id, sectionHash: "")
        )
        for read in [carried, written] {
            #expect(read.width == drawn.width && read.height == drawn.height)
            #expect(read.threads == drawn.threads)
            #expect(read.lights == drawn.lights)
        }
    }

    /// **A narrower card shows the middle of it, as large.**
    @Test func theMiddleIsCutOutOfEveryRow() throws {
        // Two pixels high and six wide: twelve samples a row, each its own column.
        let columns = [UInt8](0..<12)
        let picture = try #require(BraidSilkPicture(
            width: 6, height: 2, threads: columns + columns + columns + columns,
            lights: (0..<4).flatMap { row in columns.map { $0 + 12 * UInt8(row) } }
        ))
        let middle = try #require(picture.middle(ofWidth: 2))
        #expect(middle.width == 2 && middle.height == 2)
        #expect(middle.threads == [4, 5, 6, 7, 4, 5, 6, 7, 4, 5, 6, 7, 4, 5, 6, 7])
        #expect(middle.lights == [4, 5, 6, 7, 16, 17, 18, 19, 28, 29, 30, 31, 40, 41, 42, 43])
        #expect(picture.middle(ofWidth: 7) == nil)
        #expect(BraidSilkPictures.carried(id: "maru-yotsu-4", width: 100, height: 100) == nil)
    }

    @Test func aFileCutShortIsRefused() throws {
        let data = try BraidSilkPictureFile.data(
            id: "maru-yotsu-4", height: BraidSilkPictureFile.heights[0], from: .main
        )
        #expect(throws: BraidSilkPictureFile.ReadError.samplesDoNotMatchHeader) {
            try BraidSilkPictureFile.picture(from: data.prefix(data.count / 2))
        }
        #expect(throws: BraidSilkPictureFile.ReadError.samplesDoNotMatchHeader) {
            try BraidSilkPictureFile.picture(from: Data())
        }
    }
}
