import Foundation
import simd

/// One section of a solved braid as a surface: **a tube round every silk, its flats
/// at the silk's own thickness** (Tasks 098 and 100).
///
/// Built once a braid and never again: every section of the cord is this one,
/// turned and moved, and the colours are not in it — a vertex carries only which
/// thread it is of.
///
/// **The rings at a section's two ends fall on each other** when the next section
/// is put in its place. The direction a tube runs in is taken across the seam,
/// from the neighbouring section's points, and whatever a ring is left turned by
/// after its run is spread along the silk.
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

    /// How far out a tube's corners stand, in the silk's radius. **The flats touch
    /// the silk, not the corners**: with the corners on it the flats stood inside,
    /// and 平源氏組's top edge could be seen through (Task 099, results, 3).
    static func cornerReach(sides: Int) -> Double { 1 / cos(.pi / Double(sides)) }

    init(section: BraidSilkSection, sides: Int = BraidSilkMesh.sides) {
        let runs = Self.runs(through: section)
        let radius = Float(section.silkDiameter / 2)
        let cornerRadius = Float(section.silkDiameter / 2 * Self.cornerReach(sides: sides))
        let threadIndex = Dictionary(
            uniqueKeysWithValues: section.threads.enumerated().map { ($0.element.number, $0.offset) }
        )

        var positions = [SIMD3<Float>]()
        var normals = [SIMD3<Float>]()
        var indices = [UInt32]()
        var threadIndices = [Int]()
        var openness = [Float]()
        var tubes = [Tube]()
        let shade = BraidSilkOpenness(section: section)
        let ringCount = runs.reduce(0) { $0 + $1.points.count }
        positions.reserveCapacity(ringCount * sides)
        normals.reserveCapacity(ringCount * sides)
        threadIndices.reserveCapacity(ringCount * sides)
        openness.reserveCapacity(ringCount * sides)
        indices.reserveCapacity(ringCount * sides * 6)

        for (silk, run) in zip(section.silks, runs) {
            let next = runs[silk.next]
            let frames = Self.frames(
                along: run,
                endingAt: Self.turned(next.startDirection, by: section.turn),
                sides: sides
            )
            let firstVertex = positions.count
            let thread = threadIndex[silk.thread] ?? 0
            for (point, frame) in zip(run.points, frames) {
                let centre = SIMD3<Float>(point)
                let ring = (0..<sides).map { side in
                    let angle = 2 * Double.pi * Double(side) / Double(sides)
                    return SIMD3<Float>(cos(angle) * frame.u + sin(angle) * frame.v)
                }
                positions.append(contentsOf: ring.map { centre + cornerRadius * $0 })
                normals.append(contentsOf: ring)
                threadIndices.append(contentsOf: repeatElement(thread, count: sides))
                // The light reaches the silk as it was solved, not the corners.
                openness.append(contentsOf: shade.values(
                    centre: centre, positions: ring.map { centre + radius * $0 }, normals: ring
                ))
            }
            for ring in 0..<(run.points.count - 1) {
                for side in 0..<sides {
                    let a = UInt32(firstVertex + ring * sides + side)
                    let b = UInt32(firstVertex + ring * sides + (side + 1) % sides)
                    let (c, d) = (a + UInt32(sides), b + UInt32(sides))
                    indices.append(contentsOf: [a, b, c, b, d, c])
                }
            }
            tubes.append(Tube(firstVertex: firstVertex, ringCount: run.points.count))
        }

        self.positions = positions
        self.normals = normals
        self.indices = indices
        self.threadIndices = threadIndices
        self.openness = openness
        self.tubes = tubes
    }

    // MARK: - Parts

    /// Some of the surface: whole tubes, their vertices and their triangles' indices.
    struct Part: Equatable, Sendable {
        let vertices: Range<Int>
        let indices: Range<Int>
    }

    /// **The surface cut between its tubes into as few parts as keep each to about
    /// `most` vertices**, near enough the same size, in order (Task 113 追補1). A
    /// part ends with the first tube that takes it to its share or past, so it is no
    /// larger than its share and one tube. A tube's triangles join only its own
    /// vertices, so a part is a surface by itself.
    func parts(ofAbout most: Int) -> [Part] {
        let count = max(1, (positions.count + most - 1) / max(most, 1))
        var parts = [Part]()
        var start = (vertex: 0, index: 0)
        var end = start
        for (number, tube) in tubes.enumerated() {
            let next = number + 1 < tubes.count ? tubes[number + 1].firstVertex : positions.count
            let sides = (next - tube.firstVertex) / max(tube.ringCount, 1)
            end = (next, end.index + max(tube.ringCount - 1, 0) * sides * 6)
            if parts.count + 1 < count, end.vertex * count >= positions.count * (parts.count + 1) {
                parts.append(Part(vertices: start.vertex..<end.vertex, indices: start.index..<end.index))
                start = end
            }
        }
        if end.vertex > start.vertex {
            parts.append(Part(vertices: start.vertex..<end.vertex, indices: start.index..<end.index))
        }
        return parts
    }

    // MARK: - The rings' directions

    /// A silk's points, and the way it runs at each of them.
    private struct Run {
        let points: [SIMD3<Double>]
        let tangents: [SIMD3<Double>]
        /// Where the first ring starts round the silk: away from the braid's axis.
        let startDirection: SIMD3<Double>
    }

    private struct Frame {
        let u: SIMD3<Double>
        let v: SIMD3<Double>
    }

    private static func runs(through section: BraidSilkSection) -> [Run] {
        var silkBefore = [Int](repeating: 0, count: section.silks.count)
        for (index, silk) in section.silks.enumerated() { silkBefore[silk.next] = index }

        return section.silks.enumerated().map { index, silk in
            let points = silk.points.map { SIMD3<Double>($0) }
            let before = section.silks[silkBefore[index]].points
            let after = section.silks[silk.next].points
            let line = [section.placed(SIMD3<Double>(before[before.count - 2]), inSection: -1)]
                + points
                + [section.placed(SIMD3<Double>(after[1]), inSection: 1)]
            let tangents = points.indices.map { place in
                // Halfway between the way in and the way out.
                simd_normalize(
                    simd_normalize(line[place + 1] - line[place])
                        + simd_normalize(line[place + 2] - line[place + 1])
                )
            }
            return Run(
                points: points,
                tangents: tangents,
                startDirection: across(
                    SIMD3(0, points[0].y, points[0].z), square: tangents[0]
                )
            )
        }
    }

    /// The rings' directions carried along the silk without turning about it, and
    /// then turned, a little at each ring, so that the last falls on the ring the
    /// next section begins with. A ring of `sides` is itself again after one side,
    /// so half a side is the most there ever is to make up.
    private static func frames(
        along run: Run, endingAt end: SIMD3<Double>, sides: Int
    ) -> [Frame] {
        var carried = [run.startDirection]
        for tangent in run.tangents.dropFirst() {
            carried.append(across(carried[carried.count - 1], square: tangent))
        }
        guard let last = carried.last, let lastTangent = run.tangents.last else { return [] }

        let side = 2 * Double.pi / Double(sides)
        let left = remainder(
            atan2(simd_dot(simd_cross(lastTangent, last), end), simd_dot(last, end)), side
        )
        var reached = [0.0]
        for (from, to) in zip(run.points, run.points.dropFirst()) {
            reached.append(reached[reached.count - 1] + simd_distance(from, to))
        }
        let length = max(reached[reached.count - 1], .leastNonzeroMagnitude)

        return zip(zip(carried, run.tangents), reached).map { pair, distance in
            let (u, tangent) = pair
            let v = simd_cross(tangent, u)
            let angle = left * distance / length
            return Frame(u: cos(angle) * u + sin(angle) * v, v: cos(angle) * v - sin(angle) * u)
        }
    }

    /// The part of `direction` square to `tangent`, or any direction square to it
    /// when there is none.
    private static func across(
        _ direction: SIMD3<Double>, square tangent: SIMD3<Double>
    ) -> SIMD3<Double> {
        let part = direction - simd_dot(direction, tangent) * tangent
        if simd_length(part) > 1e-6 { return simd_normalize(part) }
        let axis: SIMD3<Double> = abs(tangent.y) < 0.9 ? SIMD3(0, 1, 0) : SIMD3(0, 0, 1)
        return simd_normalize(axis - simd_dot(axis, tangent) * tangent)
    }

    private static func turned(_ direction: SIMD3<Double>, by angle: Double) -> SIMD3<Double> {
        SIMD3(
            direction.x,
            cos(angle) * direction.y - sin(angle) * direction.z,
            sin(angle) * direction.y + cos(angle) * direction.z
        )
    }
}
