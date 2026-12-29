import Foundation
import simd

/// One section of a solved braid as a surface, or some of its silks: **a tube round every
/// silk, its flats at the silk's own thickness** (Tasks 098 and 100, `BraidSilkTubes`).
///
/// Every section of the cord is the same surface, turned and moved, and the colours are not
/// in it — a vertex carries only which thread it is of.
///
/// **Nothing in the app keeps one** (Task 137 追補2). It is made to be handed over, to
/// RealityKit or to a card's picture, and goes once it has been: 十六金剛返し組's whole
/// section is 31 MB.
struct BraidSilkMesh: Sendable {
    static let sides = 8

    /// D, about the axis of section 0.
    let positions: [SIMD3<Float>]
    let normals: [SIMD3<Float>]
    let indices: [UInt32]
    /// The place in `BraidSilkSection.threads` of the thread each vertex is of.
    let threadIndices: [Int]
    /// How open to the light each vertex is (`BraidSilkOpenness`).
    let openness: [Float]

    /// A silk's tube: the rings along it, each `sides` vertices.
    struct Tube: Sendable {
        let firstVertex: Int
        let ringCount: Int
    }

    let tubes: [Tube]

    /// The whole section's surface.
    init(section: BraidSilkSection, sides: Int = BraidSilkMesh.sides) {
        self.init(
            section: section, silks: section.silks.indices,
            shade: BraidSilkOpenness(section: section), sides: sides
        )
    }

    /// The tubes of some of the silks. `shade` is the whole section's: the silks left out
    /// stand over these all the same.
    init(
        section: BraidSilkSection, silks: Range<Int>, shade: BraidSilkOpenness,
        sides: Int = BraidSilkMesh.sides
    ) {
        let rounds = BraidSilkTubes(section: section, sides: sides)
        let radius = Float(section.silkDiameter / 2)
        let threadIndex = Dictionary(
            uniqueKeysWithValues: section.threads.enumerated().map { ($0.element.number, $0.offset) }
        )

        var positions = [SIMD3<Float>]()
        var normals = [SIMD3<Float>]()
        var indices = [UInt32]()
        var threadIndices = [Int]()
        var openness = [Float]()
        var tubes = [Tube]()
        let ringCount = section.silks[silks].reduce(0) { $0 + $1.points.count }
        positions.reserveCapacity(ringCount * sides)
        normals.reserveCapacity(ringCount * sides)
        threadIndices.reserveCapacity(ringCount * sides)
        openness.reserveCapacity(ringCount * sides)
        indices.reserveCapacity(ringCount * sides * 6)

        for index in silks {
            let silk = section.silks[index]
            let waysOut = rounds.waysOut(ofSilk: index)
            let firstVertex = positions.count
            let thread = threadIndex[silk.thread] ?? 0
            for (number, centre) in silk.points.enumerated() {
                let ring = Array(waysOut[(number * sides)..<((number + 1) * sides)])
                positions.append(contentsOf: ring.map { centre + rounds.cornerRadius * $0 })
                normals.append(contentsOf: ring)
                threadIndices.append(contentsOf: repeatElement(thread, count: sides))
                // The light reaches the silk as it was solved, not the corners.
                openness.append(contentsOf: shade.values(
                    centre: centre, positions: ring.map { centre + radius * $0 }, normals: ring
                ))
            }
            for ring in 0..<(silk.points.count - 1) {
                for side in 0..<sides {
                    let a = UInt32(firstVertex + ring * sides + side)
                    let b = UInt32(firstVertex + ring * sides + (side + 1) % sides)
                    let (c, d) = (a + UInt32(sides), b + UInt32(sides))
                    indices.append(contentsOf: [a, b, c, b, d, c])
                }
            }
            tubes.append(Tube(firstVertex: firstVertex, ringCount: silk.points.count))
        }

        self.positions = positions
        self.normals = normals
        self.indices = indices
        self.threadIndices = threadIndices
        self.openness = openness
        self.tubes = tubes
    }

    // MARK: - Parts

    /// **The section's silks cut into as few runs as keep each one's surface to about
    /// `most` vertices**, near enough the same size, in order (Task 113 追補1). A
    /// part ends with the first silk that takes it to its share or past, so it is no
    /// larger than its share and one tube. A tube's triangles join only its own
    /// vertices, so a part is a surface by itself.
    static func parts(
        of section: BraidSilkSection, ofAbout most: Int, sides: Int = BraidSilkMesh.sides
    ) -> [Range<Int>] {
        let vertices = section.silks.reduce(0) { $0 + $1.points.count } * sides
        let count = max(1, (vertices + most - 1) / max(most, 1))
        var parts = [Range<Int>]()
        var (first, reached) = (0, 0)
        for (index, silk) in section.silks.enumerated() {
            reached += silk.points.count * sides
            if parts.count + 1 < count, reached * count >= vertices * (parts.count + 1) {
                parts.append(first..<(index + 1))
                first = index + 1
            }
        }
        if first < section.silks.count { parts.append(first..<section.silks.count) }
        return parts
    }
}
