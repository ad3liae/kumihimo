import simd
import Testing
@testable import Kumihimo

/// **No end of the braid ever comes into sight** (Task 098): enough sections are
/// laid for the smallest the braid can be pinched to.
@MainActor
struct BraidViewportCoverageTests {
    private nonisolated static let viewports = [
        SIMD2<Float>(393, 420),
        SIMD2<Float>(744, 700),
        SIMD2<Float>(834, 720),
        SIMD2<Float>(1_194, 700),
    ]

    /// At the smallest, the sections still reach past both edges of the view, with
    /// a whole section to spare: a section's silks do not all begin at one cut.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id), viewports)
    func everyBraidRunsPastBothEdgesAtItsSmallest(id: String, viewport: SIMD2<Float>) throws {
        let section = try SharedMeshes.section(id)
        let length = Float(section.length) * BraidSolidLayout(section: section).unitsPerD
        let sections = try #require(Self.sections(viewport, sectionLength: length))
        let halfWidth = BraidSolidScene.cameraDistance * tan(BraidSolidScene.verticalFieldOfView / 2)
            * viewport.x / viewport.y
        let smallest = BraidViewerController.minimumScale

        #expect(Float(sections.upperBound - 1) * length * smallest >= halfWidth)
        #expect(Float(sections.lowerBound + 1) * length * smallest <= -halfWidth)
        #expect(sections.upperBound < BraidViewportCoverage.maximumSectionsEachSide / 2)
    }

    @Test func aWiderViewTakesNoFewerSections() throws {
        let narrow = try #require(Self.sections(SIMD2(393, 420), sectionLength: 1))
        let wide = try #require(Self.sections(SIMD2(1_194, 700), sectionLength: 1))
        #expect(wide.count >= narrow.count)
    }

    @Test(arguments: [
        SIMD2<Float>(0, 420),
        SIMD2<Float>(-1, 420),
        SIMD2<Float>(.nan, 420),
        SIMD2<Float>(393, .infinity),
    ])
    func aViewWithNoSizeGetsNothing(_ viewport: SIMD2<Float>) {
        #expect(Self.sections(viewport, sectionLength: 1) == nil)
    }

    @Test func numbersThatAreNoCamerasGetNothing() {
        let viewport = SIMD2<Float>(393, 420)
        #expect(Self.sections(viewport, sectionLength: 1, cameraDistance: 0) == nil)
        #expect(Self.sections(viewport, sectionLength: 1, verticalFieldOfView: -.pi / 3) == nil)
        #expect(Self.sections(viewport, sectionLength: 1, verticalFieldOfView: .pi) == nil)
        #expect(Self.sections(viewport, sectionLength: 1, minimumScale: 0) == nil)
        #expect(Self.sections(viewport, sectionLength: .infinity) == nil)
    }

    @Test func aMeasurementGoneWrongStopsAtTheLimit() throws {
        let sections = try #require(Self.sections(SIMD2(1_000_000, 1), sectionLength: 1))
        let limit = BraidViewportCoverage.maximumSectionsEachSide
        #expect(sections == -limit..<limit)
    }

    private static func sections(
        _ viewport: SIMD2<Float>,
        sectionLength: Float,
        cameraDistance: Float = BraidSolidScene.cameraDistance,
        verticalFieldOfView: Float = BraidSolidScene.verticalFieldOfView,
        minimumScale: Float = BraidViewerController.minimumScale
    ) -> Range<Int>? {
        BraidViewportCoverage.sections(
            filling: viewport, cameraDistance: cameraDistance,
            verticalFieldOfView: verticalFieldOfView, minimumScale: minimumScale,
            sectionLength: sectionLength
        )
    }
}
