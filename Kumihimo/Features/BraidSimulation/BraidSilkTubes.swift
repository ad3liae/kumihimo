import Foundation
import simd

/// The tubes round a section's silks, **a silk at a time**: where the corners of every
/// ring stand. The surface that is drawn is made of them (`BraidSilkMesh`), and so is the
/// little of it a finger may be on (`BraidThreadPicker`), so the two are the same tubes.
///
/// **The rings at a section's two ends fall on each other** when the next section
/// is put in its place. The direction a tube runs in is taken across the seam,
/// from the neighbouring section's points, and whatever a ring is left turned by
/// after its run is spread along the silk.
struct BraidSilkTubes: Sendable {
    let sides: Int
    /// D.
    let cornerRadius: Float
    private let section: BraidSilkSection
    /// The silk each one goes on from.
    private let silkBefore: [Int]

    /// How far out a tube's corners stand, in the silk's radius. **The flats touch
    /// the silk, not the corners**: with the corners on it the flats stood inside,
    /// and 平源氏組's top edge could be seen through (Task 099, results, 3).
    static func cornerReach(sides: Int) -> Double { 1 / cos(.pi / Double(sides)) }

    init(section: BraidSilkSection, sides: Int) {
        self.section = section
        self.sides = sides
        cornerRadius = Float(section.silkDiameter / 2 * Self.cornerReach(sides: sides))
        var silkBefore = [Int](repeating: 0, count: section.silks.count)
        for (index, silk) in section.silks.enumerated() { silkBefore[silk.next] = index }
        self.silkBefore = silkBefore
    }

    /// The way out from the silk at each corner, ring after ring along it, `sides` to a
    /// ring.
    func waysOut(ofSilk index: Int) -> [SIMD3<Float>] {
        let silk = section.silks[index]
        let points = silk.points.map { SIMD3<Double>($0) }
        let frames = frames(
            along: points,
            tangents: points.indices.map { tangent(ofSilk: index, at: $0) },
            startingAt: startDirection(ofSilk: index),
            endingAt: Self.turned(startDirection(ofSilk: silk.next), by: section.turn)
        )
        return frames.flatMap { frame in
            (0..<sides).map { side in
                let angle = 2 * Double.pi * Double(side) / Double(sides)
                return SIMD3<Float>(cos(angle) * frame.u + sin(angle) * frame.v)
            }
        }
    }

    // MARK: - The rings' directions

    private struct Frame {
        let u: SIMD3<Double>
        let v: SIMD3<Double>
    }

    /// The way a silk runs at one of its points: halfway between the way in and the way
    /// out.
    private func tangent(ofSilk index: Int, at place: Int) -> SIMD3<Double> {
        let silk = section.silks[index]
        let here = SIMD3<Double>(silk.points[place])
        let before: SIMD3<Double>
        if place > 0 {
            before = SIMD3<Double>(silk.points[place - 1])
        } else {
            let points = section.silks[silkBefore[index]].points
            before = section.placed(SIMD3<Double>(points[points.count - 2]), inSection: -1)
        }
        let after = place + 1 < silk.points.count
            ? SIMD3<Double>(silk.points[place + 1])
            : section.placed(SIMD3<Double>(section.silks[silk.next].points[1]), inSection: 1)
        return simd_normalize(simd_normalize(here - before) + simd_normalize(after - here))
    }

    /// Where the first ring starts round the silk: away from the braid's axis.
    private func startDirection(ofSilk index: Int) -> SIMD3<Double> {
        let first = SIMD3<Double>(section.silks[index].points[0])
        return Self.across(SIMD3(0, first.y, first.z), square: tangent(ofSilk: index, at: 0))
    }

    /// The rings' directions carried along the silk without turning about it, and
    /// then turned, a little at each ring, so that the last falls on the ring the
    /// next section begins with. A ring of `sides` is itself again after one side,
    /// so half a side is the most there ever is to make up.
    private func frames(
        along points: [SIMD3<Double>], tangents: [SIMD3<Double>],
        startingAt start: SIMD3<Double>, endingAt end: SIMD3<Double>
    ) -> [Frame] {
        var carried = [start]
        for tangent in tangents.dropFirst() {
            carried.append(Self.across(carried[carried.count - 1], square: tangent))
        }
        guard let last = carried.last, let lastTangent = tangents.last else { return [] }

        let side = 2 * Double.pi / Double(sides)
        let left = remainder(
            atan2(simd_dot(simd_cross(lastTangent, last), end), simd_dot(last, end)), side
        )
        var reached = [0.0]
        for (from, to) in zip(points, points.dropFirst()) {
            reached.append(reached[reached.count - 1] + simd_distance(from, to))
        }
        let length = max(reached[reached.count - 1], .leastNonzeroMagnitude)

        return zip(zip(carried, tangents), reached).map { pair, distance in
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
