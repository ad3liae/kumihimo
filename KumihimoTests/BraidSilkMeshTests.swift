import Foundation
import simd
import Testing
@testable import Kumihimo

/// Task 098: **the surface of a solved section** — a tube of the silk's own
/// thickness round every silk — and the colours painted on it.
struct BraidSilkMeshTests {
    private static let ids = BraidMethodCatalog.recipes.map(\.id)

    // MARK: The tubes

    @Test(arguments: ids)
    func everySilkIsATubeOfItsOwnThickness(id: String) throws {
        let section = try SharedMeshes.section(id)
        let mesh = try SharedMeshes.mesh(id)
        let sides = BraidSilkMesh.sides
        #expect(mesh.tubes.map(\.ringCount) == section.silks.map(\.points.count))
        #expect(mesh.positions.count == section.silks.reduce(0) { $0 + $1.points.count } * sides)
        #expect(mesh.indices.count / 3
                == section.silks.reduce(0) { $0 + ($1.points.count - 1) * 2 * sides })
        #expect(mesh.normals.count == mesh.positions.count)
        #expect(mesh.threadIndices.count == mesh.positions.count)
        #expect(mesh.openness.count == mesh.positions.count)
        #expect(mesh.openness.allSatisfy { (0...1).contains($0) })
        #expect(mesh.indices.allSatisfy { Int($0) < mesh.positions.count })

        let radius = Float(section.silkDiameter / 2)
        var worst: Float = 0
        for (silk, tube) in zip(section.silks, mesh.tubes) {
            for (ring, centre) in silk.points.enumerated() {
                for side in 0..<sides {
                    let vertex = tube.firstVertex + ring * sides + side
                    worst = max(worst, abs(simd_distance(mesh.positions[vertex], centre) - radius))
                }
            }
        }
        #expect(worst < 1e-5)
    }

    /// **Every triangle faces out of its silk.** RealityKit does not draw a face
    /// turned away, so one wound the wrong way is a hole.
    @Test(arguments: ids)
    func everyTriangleFacesOutOfItsSilk(id: String) throws {
        let mesh = try SharedMeshes.mesh(id)
        var wrong = 0
        for first in stride(from: 0, to: mesh.indices.count, by: 3) {
            let corners = (0..<3).map { Int(mesh.indices[first + $0]) }
            let p = corners.map { mesh.positions[$0] }
            let facing = cross(p[1] - p[0], p[2] - p[0])
            let outward = corners.reduce(SIMD3<Float>()) { $0 + mesh.normals[$1] }
            if simd_dot(facing, outward) <= 0 { wrong += 1 }
        }
        #expect(wrong == 0, "\(wrong) of \(mesh.indices.count / 3)")
    }

    /// **The last ring of a section is the first ring of the next one**, vertex on
    /// vertex: no gap and no step where they meet.
    @Test(arguments: ids)
    func theRingsMeetAcrossASeam(id: String) throws {
        let section = try SharedMeshes.section(id)
        let mesh = try SharedMeshes.mesh(id)
        let sides = BraidSilkMesh.sides
        func ring(_ first: Int) -> [SIMD3<Float>] { Array(mesh.positions[first..<(first + sides)]) }
        var worst = 0.0
        for (silk, tube) in zip(section.silks, mesh.tubes) {
            let end = ring(tube.firstVertex + (tube.ringCount - 1) * sides).map { SIMD3<Double>($0) }
            let start = ring(mesh.tubes[silk.next].firstVertex).map {
                section.placed(SIMD3<Double>($0), inSection: 1)
            }
            for corner in end {
                worst = max(worst, start.map { simd_distance($0, corner) }.min() ?? .infinity)
            }
        }
        #expect(worst < 2e-5, "\(worst) D")
    }

    // MARK: The colours

    /// **Every silk is one thread's, all along**, and the thread is its own: a
    /// colour goes by the thread number, so no silk is of two colours.
    @Test(arguments: ids)
    func everySilkIsOfOneThread(id: String) throws {
        let section = try SharedMeshes.section(id)
        let mesh = try SharedMeshes.mesh(id)
        for (silk, tube) in zip(section.silks, mesh.tubes) {
            let vertices = tube.firstVertex..<(tube.firstVertex + tube.ringCount * BraidSilkMesh.sides)
            let threads = Set(mesh.threadIndices[vertices])
            #expect(threads.count == 1)
            #expect(threads.map { section.threads[$0].number } == [silk.thread])
        }
    }

    /// **A thread is painted the colour chosen for its place, and keeps it from
    /// section to section**: with every place another colour, a silk followed over
    /// the seam is of the same colour on both sides.
    @Test(arguments: ids)
    func aThreadIsPaintedTheColourOfItsPlaceAndKeepsIt(id: String) throws {
        let section = try SharedMeshes.section(id)
        let assignments = Self.eachItsOwn(section)
        let painted = try BraidSilkColours.bySection(of: section, assignments: assignments)
        #expect(painted.count == section.threadsHomeAfter)
        let place = Dictionary(
            uniqueKeysWithValues: section.threads.enumerated().map { ($0.element.number, $0.offset) }
        )
        for (thread, colour) in zip(section.threads, painted[0]) {
            let chosen = try #require(assignments.first { $0.position == thread.number })
            #expect(colour == ThreadColorCatalog.color(for: chosen.colorID)?.renderColor.sRGB)
        }
        #expect(Set(painted[0]).count == section.threads.count)
        for index in painted.indices {
            let next = painted[(index + 1) % painted.count]
            for silk in section.silks {
                let here = try #require(place[silk.thread])
                let there = try #require(place[section.silks[silk.next].thread])
                #expect(painted[index][here] == next[there])
            }
        }
    }

    @Test func aPlaceWithNoColourIsNotPaintedAsSomethingElse() throws {
        let section = try SharedMeshes.section("maru-yotsu-4")
        let three = BraidMethodCatalog.maruYotsu4Recipe.colouring.filter { $0.position != 3 }
        #expect(throws: BraidSilkColours.ColourError.noColour(position: 3)) {
            try BraidSilkColours.bySection(of: section, assignments: three)
        }
        let unknown = three + [ThreadAssignment(position: 3, colorID: ThreadColorID(rawValue: "no-such-colour"))]
        #expect(throws: BraidSilkColours.ColourError.noColour(position: 3)) {
            try BraidSilkColours.bySection(of: section, assignments: unknown)
        }
    }

    private static func eachItsOwn(_ section: BraidSilkSection) -> [ThreadAssignment] {
        section.threads.map {
            ThreadAssignment(position: $0.number, colorID: ThreadColorCatalog.colors[$0.number - 1].id)
        }
    }

    // MARK: How it stands, and the card

    /// **A flat braid has its flat side to the camera**; every braid is as thick as
    /// the others, by the area across.
    @Test(arguments: ids)
    func aBraidStandsWithItsFrontToTheCamera(id: String) throws {
        let section = try SharedMeshes.section(id)
        let layout = BraidSolidLayout(section: section)
        let outline = section.outline
        #expect(abs(Double(layout.unitsPerD).magnitude * (outline.widest * outline.narrowest).squareRoot() / 2
                    - BraidSolidLayout.radius) < 1e-6)
        // The direction turned to the camera, which looks along the angles' z.
        let towards = Double.pi / 2 - Double(layout.frontTurn)
        let expected = id == "hira-genji-16" ? outline.narrowestAngle : outline.widestAngle
        #expect(abs((towards - expected).remainder(dividingBy: 2 * .pi)) < 1e-5)
    }

    /// **The card's picture runs off both its ends and cannot be seen through**: down
    /// every column there is braid from its top edge to its bottom edge.
    ///
    /// 平源氏組 has a pinhole in its top edge, once a section, where a loop of weft
    /// comes round, half a pixel across at this size. **It is the tube's eight
    /// sides'**, whose flats stand inside the silk: round tubes leave a thirtieth of
    /// it, and none at this size (`Scripts/task099/edge.py card`). Ten samples fall
    /// in it; with Task 097's shape, whose pinhole was a tenth larger, eight did.
    @Test(arguments: ids)
    func theCardsPictureHasNoEndAndCannotBeSeenThrough(id: String) throws {
        let section = try SharedMeshes.section(id)
        let picture = try #require(BraidSilkPicture(
            section: section, mesh: try SharedMeshes.mesh(id), width: 240, height: 80
        ))
        var holes = 0
        var widths = [Double]()
        for column in 0..<picture.sampleWidth {
            let rows = (0..<picture.sampleHeight).filter {
                picture.threads[$0 * picture.sampleWidth + column] != BraidSilkPicture.nothing
            }
            let (top, bottom) = (try #require(rows.first), try #require(rows.last))
            holes += bottom - top + 1 - rows.count
            widths.append(Double(bottom - top + 1))
        }
        #expect(holes <= (id == "hira-genji-16" ? 10 : 0), "\(holes)")
        // As much of the card's height as it is meant to take, and nowhere a neck.
        let tallest = Double(picture.sampleHeight) * BraidSilkPicture.fill
        let widest = try #require(widths.max()), narrowest = try #require(widths.min())
        #expect(widest <= tallest + 2 && widest >= tallest * 0.85, "\(widest) of \(tallest)")
        #expect(narrowest >= widest * 0.6, "\(narrowest) of \(widest)")
        let shown = Set(picture.threads).subtracting([BraidSilkPicture.nothing])
        #expect(shown.allSatisfy { Int($0) < section.threads.count } && shown.count > 1)
    }

    /// Painting gives each thread its own colour and leaves the rest clear; a colour
    /// missing gives nothing in its place.
    @Test func thePictureIsPaintedInTheColoursGiven() throws {
        let section = try SharedMeshes.section("maru-yotsu-4")
        let picture = try #require(BraidSilkPicture(
            section: section, mesh: try SharedMeshes.mesh("maru-yotsu-4"), width: 120, height: 60
        ))
        let image = try #require(picture.image(colours: [
            SIMD3(1, 0, 0), SIMD3(0, 1, 0), SIMD3(1, 0, 0), SIMD3(0, 1, 0),
        ]))
        #expect(image.width == 120 && image.height == 60)
        let data = try #require(image.dataProvider?.data as Data?)
        var (red, green, clear) = (0, 0, 0)
        for pixel in stride(from: 0, to: data.count, by: 4) {
            #expect(data[pixel + 2] == 0)
            if data[pixel + 3] == 0 { clear += 1 } else if data[pixel] > data[pixel + 1] { red += 1 } else { green += 1 }
        }
        #expect(red > 1_000 && green > 1_000 && clear > 500)
        #expect(BraidSilkPicture(
            section: section, mesh: try SharedMeshes.mesh("maru-yotsu-4"), width: 0, height: 60
        ) == nil)
    }
}
