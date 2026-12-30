import Foundation
import simd
import Testing
@testable import Kumihimo

/// Tasks 098 and 100: **the surface of a solved section** — a tube round every silk,
/// its flats on the silk — and the colours painted on it.
struct BraidSilkMeshTests {
    private static let ids = BraidMethodCatalog.recipes.map(\.id)

    // MARK: The tubes

    @Test(arguments: ids)
    func everySilkIsATube(id: String) throws {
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
    }

    /// **The tube's flats touch the silk's own thickness, and its corners stand out
    /// of it**: `r / cos(π / sides)` from the middle. With the corners at `r` the
    /// flats are inside the silk and the braid can be seen through (Task 100).
    @Test(arguments: ids)
    func aRingsCornersStandOutSoThatItsFlatsTouchTheSilk(id: String) throws {
        let section = try SharedMeshes.section(id)
        let mesh = try SharedMeshes.mesh(id)
        let sides = BraidSilkMesh.sides
        let radius = section.silkDiameter / 2
        let corner = Float(radius / cos(.pi / Double(sides)))
        var (worstCorner, worstFlat): (Float, Float) = (0, 0)
        for (silk, tube) in zip(section.silks, mesh.tubes) {
            for (ring, centre) in silk.points.enumerated() {
                let first = tube.firstVertex + ring * sides
                for side in 0..<sides {
                    let here = mesh.positions[first + side]
                    let next = mesh.positions[first + (side + 1) % sides]
                    worstCorner = max(worstCorner, abs(simd_distance(here, centre) - corner))
                    worstFlat = max(
                        worstFlat, abs(simd_distance((here + next) / 2, centre) - Float(radius))
                    )
                }
            }
        }
        #expect(worstCorner < 1e-5, "\(worstCorner) D")
        #expect(worstFlat < 1e-5, "\(worstFlat) D")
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

    /// **The solid is handed to RealityKit a run of silks at a time** (Task 113 追補1):
    /// every silk once, in order, and as few runs as keep each one's surface to about the
    /// size.
    @Test(arguments: ids)
    func thePartsAreEverySilkOnceInAsFewRunsAsKeepToTheSize(id: String) throws {
        let section = try SharedMeshes.section(id)
        let most = BraidSolidScene.verticesADescriptor
        let vertices = section.silks.map { $0.points.count * BraidSilkMesh.sides }
        let all = vertices.reduce(0, +)
        let parts = BraidSilkMesh.parts(of: section, ofAbout: most)
        #expect(parts.count == (all + most - 1) / most)
        #expect(parts.flatMap { Array($0) } == Array(section.silks.indices))
        let longestTube = try #require(vertices.max())
        for part in parts {
            #expect(vertices[part].reduce(0, +) <= all / parts.count + longestTube)
        }
        let expected = [
            "yatsu-kongo-gaeshi-8": 4, "yatsu-kongo-s-8": 2, "yatsu-kongo-z-8": 2, "maru-genji-16": 2, "edo-genji-12": 2,
            "juroku-kongo-s-16": 2, "juroku-kongo-z-16": 2, "naiki-16": 2,
            "yatsu-tsukushi-8": 2, "juroku-kongo-gaeshi-16": 13, "juni-kongo-gaeshi-12": 8,
        ]
        #expect(parts.count == expected[id, default: 1])
    }

    /// **The parts, each made by itself, are the whole surface** (Task 137 追補2): the same
    /// vertices to the bit, as lit, and the same triangles, on a braid that turns from
    /// section to section and on one that does not.
    @Test(arguments: ["yatsu-kongo-s-8", "yatsu-tsukushi-8"])
    func thePartsMadeOneByOneAreTheWholeSurface(id: String) throws {
        let section = try SharedMeshes.section(id)
        let whole = try SharedMeshes.mesh(id)
        let shade = BraidSilkOpenness(section: section)
        let runs = BraidSilkMesh.parts(of: section, ofAbout: BraidSolidScene.verticesADescriptor)
        #expect(runs.count > 1)
        let parts = runs.map { BraidSilkMesh(section: section, silks: $0, shade: shade) }
        #expect(parts.flatMap(\.positions) == whole.positions)
        #expect(parts.flatMap(\.normals) == whole.normals)
        #expect(parts.flatMap(\.threadIndices) == whole.threadIndices)
        #expect(parts.flatMap(\.openness) == whole.openness)
        var before: UInt32 = 0
        var indices = [UInt32]()
        for part in parts {
            indices.append(contentsOf: part.indices.map { $0 + before })
            before += UInt32(part.positions.count)
        }
        #expect(indices == whole.indices)
    }

    // MARK: How it stands, and the card

    /// **A flat braid has its flat side to the camera, and any other its widest**, unless
    /// its header chooses (返し組, Task 113 追補1: 20° on from its widest, where the card
    /// cannot be seen through as it turns back; 江戸源氏組, Task 126: its broad face
    /// square, for the like reason; 綾杉組, Task 128 追補1: the corner between 1面 and 4面,
    /// as the book photographs it; 鎖つなぎ組 and 八つ土筆組, Task 133: the pink line, 1面 of the
    /// one and the border of 4面 and 1面 of the other, as the book photographs them; 変わり唐八つ組,
    /// Task 134: of its two broad faces, which are not alike, the one the book photographs; 丸唐組,
    /// Task 136: the side whose colours lie as on the book's photograph); every
    /// braid is as thick as the others, by the area across.
    @Test(arguments: ids)
    func aBraidStandsWithItsFrontToTheCamera(id: String) throws {
        let section = try SharedMeshes.section(id)
        let layout = BraidSolidLayout(section: section)
        let outline = section.outline
        #expect(abs(Double(layout.unitsPerD).magnitude * (outline.widest * outline.narrowest).squareRoot() / 2
                    - BraidSolidLayout.radius) < 1e-6)
        // The direction turned to the camera, which looks along the angles' z.
        let towards = Double.pi / 2 - Double(layout.frontTurn)
        let flat = [
            "hira-genji-16", "yatsuse-8", "kara-yatsu-8", "kawari-kara-yatsu-8", "edo-genji-12", "juni-hirakara-12",
            "jyuroku-kongo-nejiri-16", "jyuroku-kongo-nejiri-s-16", "naiki-16", "hirakara-16",
        ]
        let rule = flat.contains(id) ? outline.narrowestAngle : outline.widestAngle
        let chosen: [String: Double] = [
            "yatsu-kongo-gaeshi-8": outline.widestAngle + 20 * .pi / 180, "edo-genji-12": .pi / 2, "ayasugi-12": .pi / 4,
            "kawari-kara-yatsu-8": 3 * .pi / 2, "kusari-tsunagi-8": .pi / 2, "yatsu-tsukushi-8": .pi / 4,
            "hirakara-16": 3 * .pi / 2, "marukara-16": 172 * .pi / 180,
        ]
        let expected = chosen[id] ?? rule
        #expect(abs((towards - expected).remainder(dividingBy: 2 * .pi)) < 1e-4)
        #expect((section.front != nil) == (chosen[id] != nil))
    }

    /// **The card's picture runs off both its ends and cannot be seen through**: down
    /// every column there is braid from its top edge to its bottom edge. 返し組 could,
    /// looking down its widest, where it turns back (a gap 0.01 D across); its front is
    /// turned from there (Task 113 追補1). 江戸源氏組 could, 4° off its broad face, between
    /// an edge and the hearts (Task 126).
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
        #expect(holes == 0, "\(holes)")
        // As much of the card's height as it is meant to take, and nowhere a neck.
        let tallest = Double(picture.sampleHeight) * BraidSilkPicture.fill
        let widest = try #require(widths.max()), narrowest = try #require(widths.min())
        #expect(widest <= tallest + 2 && widest >= tallest * 0.85, "\(widest) of \(tallest)")
        // A flat braid that goes round along its length shows its edge in turn, so
        // it is no narrower than it is thick (十六金剛ねじり組, Task 110: 0.44).
        let outline = section.outline
        let neck = section.turn == 0 ? 0.6 : min(0.6, 0.95 * outline.narrowest / outline.widest)
        #expect(narrowest >= widest * neck, "\(narrowest) of \(widest)")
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
