import CoreGraphics
import Foundation
import simd

/// Which thread is under a finger on the solid (Task 106): **the thread seen
/// there**, named by its place on the stand.
///
/// The line from the camera through the point is carried back into a section —
/// every section is the same surface, turned and moved — and met with its
/// triangles. The nearest one's thread is followed back to the number it had in
/// section 0, which is its place on the stand (`BraidSilkColours`). No braid's name
/// is read.
///
/// **The surface is not kept for the purpose** (Task 137 追補2). A ball round the piece
/// of tube between two rings says whether the line may meet it, and how near. The pieces
/// are taken from the nearest on, and only the silks come to before the thread is found
/// have their tubes made, on the spot (`BraidSilkTubes`).
struct BraidThreadPicker: Sendable {
    /// Where a line starts and the way it goes, D.
    private struct Line {
        let start: SIMD3<Float>
        let way: SIMD3<Float>
    }

    private let section: BraidSilkSection
    private let tubes: BraidSilkTubes
    private let layout: BraidSolidLayout
    /// What the surface reaches along the axis, and out from it.
    private let lowest: Float
    private let highest: Float
    private let reach: Float

    init(section: BraidSilkSection) {
        self.section = section
        tubes = BraidSilkTubes(section: section, sides: BraidSilkMesh.sides)
        layout = BraidSolidLayout(section: section)

        var (lowest, highest, reach) = (Float.infinity, -Float.infinity, Float(0))
        for silk in section.silks {
            for point in silk.points {
                lowest = min(lowest, point.x - tubes.cornerRadius)
                highest = max(highest, point.x + tubes.cornerRadius)
                reach = max(reach, simd_length(SIMD2(point.y, point.z)) + tubes.cornerRadius)
            }
        }
        (self.lowest, self.highest, self.reach) = (lowest, highest, reach)
    }

    /// The place on the stand of the thread seen at `point` of a view this big,
    /// the braid turned by `roll` and zoomed by `scale` (`BraidViewerController`).
    /// `nil` where there is no braid.
    func place(at point: CGPoint, in viewportSize: CGSize, roll: Float, scale: Float) -> Int? {
        guard viewportSize.width > 0, viewportSize.height > 0, scale > 0 else { return nil }
        // The camera of `BraidSolidScene`: on +z, looking at the middle, its field
        // of view from the top of the view to the bottom.
        let halfHeight = Float(viewportSize.height / 2)
        let across = tan(BraidSolidScene.verticalFieldOfView / 2) / halfHeight
        let way = SIMD3<Float>(
            Float(point.x - viewportSize.width / 2) * across,
            Float(viewportSize.height / 2 - point.y) * across,
            -1
        )
        // Into the braid, in D: both its own turn and the viewer's are about x.
        let turn = -(roll + layout.frontTurn)
        return place(along: Line(
            start: Self.turned(SIMD3(0, 0, BraidSolidScene.cameraDistance), by: turn)
                / (scale * layout.unitsPerD),
            way: Self.turned(way, by: turn)
        ))
    }

    private func place(along line: Line) -> Int? {
        var nearest: (distance: Float, section: Int, thread: Int)?
        for index in sections(crossedBy: line) {
            let turn = -Float((Double(index) * section.turn).remainder(dividingBy: 2 * .pi))
            var start = Self.turned(line.start, by: turn)
            start.x -= Float(Double(index) * section.length)
            let here = Line(start: start, way: Self.turned(line.way, by: turn))
            if let met = meet(here, nearerThan: nearest?.distance ?? .infinity) {
                nearest = (met.distance, index, met.thread)
            }
        }
        guard let nearest else { return nil }
        return section.threadsOfSectionZero(inSection: nearest.section)[nearest.thread]
    }

    /// The sections with any of their surface where the line is inside the cylinder
    /// the braid fills.
    private func sections(crossedBy line: Line) -> Range<Int> {
        let (start, way) = (SIMD2(line.start.y, line.start.z), SIMD2(line.way.y, line.way.z))
        let a = simd_length_squared(way), b = simd_dot(start, way)
        let inside = b * b - a * (simd_length_squared(start) - reach * reach)
        guard a > 0, inside >= 0 else { return 0..<0 }
        let ends = [-1, 1].map { line.start.x + line.way.x * (-b + $0 * inside.squareRoot()) / a }
        let length = Float(section.length)
        let first = Int(((min(ends[0], ends[1]) - highest) / length).rounded(.up))
        let last = Int(((max(ends[0], ends[1]) - lowest) / length).rounded(.down))
        return first..<max(first, last + 1)
    }

    /// The thread, by its number in the section, whose surface the line meets first.
    private func meet(_ line: Line, nearerThan limit: Float) -> (distance: Float, thread: Int)? {
        let squared = simd_length_squared(line.way)
        // The pieces of tube the line may meet, and the nearest that each could be met.
        var pieces = [(from: Float, silk: Int, ring: Int)]()
        for (index, silk) in section.silks.enumerated() {
            for ring in 0..<(silk.points.count - 1) {
                let (start, end) = (silk.points[ring], silk.points[ring + 1])
                let radius = simd_distance(start, end) / 2 + tubes.cornerRadius
                let toMiddle = (start + end) / 2 - line.start
                let along = simd_dot(toMiddle, line.way)
                guard
                    simd_length_squared(toMiddle) - along * along / squared <= radius * radius
                else { continue }
                pieces.append((along / squared - radius / squared.squareRoot(), index, ring))
            }
        }
        pieces.sort { $0.from < $1.from }

        var nearest = limit
        var thread: Int?
        var waysOut = [Int: [SIMD3<Float>]]()
        for piece in pieces {
            // Nor could any after it be nearer.
            guard piece.from < nearest else { break }
            let silk = section.silks[piece.silk]
            let made = waysOut[piece.silk] ?? tubes.waysOut(ofSilk: piece.silk)
            waysOut[piece.silk] = made
            let corners = [piece.ring, piece.ring + 1].map { ring in
                made[(ring * tubes.sides)..<((ring + 1) * tubes.sides)].map {
                    silk.points[ring] + tubes.cornerRadius * $0
                }
            }
            for side in 0..<tubes.sides {
                let next = (side + 1) % tubes.sides
                let (a, b, c, d) = (corners[0][side], corners[0][next], corners[1][side], corners[1][next])
                for case let distance? in [
                    Self.distance(along: line, toTriangle: a, b, c),
                    Self.distance(along: line, toTriangle: b, d, c),
                ] where distance < nearest {
                    nearest = distance
                    thread = silk.thread
                }
            }
        }
        return thread.map { (nearest, $0) }
    }

    /// How far along the line a triangle is, in lengths of its way, seen from
    /// either side.
    private static func distance(
        along line: Line, toTriangle a: SIMD3<Float>, _ b: SIMD3<Float>, _ c: SIMD3<Float>
    ) -> Float? {
        let (ab, ac) = (b - a, c - a)
        let square = simd_cross(line.way, ac)
        let size = simd_dot(ab, square)
        guard abs(size) > .leastNormalMagnitude else { return nil }
        let from = line.start - a
        let ofB = simd_dot(from, square) / size
        guard ofB >= 0, ofB <= 1 else { return nil }
        let other = simd_cross(from, ab)
        let ofC = simd_dot(line.way, other) / size
        guard ofC >= 0, ofB + ofC <= 1 else { return nil }
        let distance = simd_dot(ac, other) / size
        return distance > 0 ? distance : nil
    }

    /// Turned about the braid's axis, from `y` towards `z`.
    private static func turned(_ point: SIMD3<Float>, by angle: Float) -> SIMD3<Float> {
        let (c, s) = (cos(angle), sin(angle))
        return SIMD3(point.x, c * point.y - s * point.z, s * point.y + c * point.z)
    }
}
