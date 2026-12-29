import CoreGraphics
import simd
@testable import Kumihimo

/// **The picker as it was before Task 137 追補2**, for the one in the app to be held
/// against (`BraidThreadPickerTests`): it has a section's whole surface, and meets the line
/// with the triangles of every piece of tube near it.
struct WholeSurfacePicker {
    private struct Piece {
        let middle: SIMD3<Float>
        let radius: Float
        /// Where its triangles begin in the surface's indices.
        let firstIndex: Int
    }

    private struct Line {
        let start: SIMD3<Float>
        let way: SIMD3<Float>
    }

    private let section: BraidSilkSection
    private let mesh: BraidSilkMesh
    private let layout: BraidSolidLayout
    private let pieces: [Piece]
    private let indicesAPiece = BraidSilkMesh.sides * 6
    private let lowest: Float
    private let highest: Float
    private let reach: Float

    init(section: BraidSilkSection, mesh: BraidSilkMesh) {
        self.section = section
        self.mesh = mesh
        layout = BraidSolidLayout(section: section)
        let thickness = Float(section.silkDiameter / 2 / cos(.pi / Double(BraidSilkMesh.sides)))
        var pieces = [Piece]()
        var (lowest, highest, reach) = (Float.infinity, -Float.infinity, Float(0))
        for silk in section.silks {
            for (from, to) in zip(silk.points, silk.points.dropFirst()) {
                pieces.append(Piece(
                    middle: (from + to) / 2,
                    radius: simd_distance(from, to) / 2 + thickness,
                    firstIndex: pieces.count * indicesAPiece
                ))
            }
            for point in silk.points {
                lowest = min(lowest, point.x - thickness)
                highest = max(highest, point.x + thickness)
                reach = max(reach, simd_length(SIMD2(point.y, point.z)) + thickness)
            }
        }
        self.pieces = pieces
        (self.lowest, self.highest, self.reach) = (lowest, highest, reach)
    }

    func place(at point: CGPoint, in viewportSize: CGSize, roll: Float, scale: Float) -> Int? {
        let halfHeight = Float(viewportSize.height / 2)
        let across = tan(BraidSolidScene.verticalFieldOfView / 2) / halfHeight
        let way = SIMD3<Float>(
            Float(point.x - viewportSize.width / 2) * across,
            Float(viewportSize.height / 2 - point.y) * across,
            -1
        )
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
        let number = section.threads[nearest.thread].number
        return section.threadsOfSectionZero(inSection: nearest.section)[number]
    }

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

    private func meet(_ line: Line, nearerThan limit: Float) -> (distance: Float, thread: Int)? {
        let squared = simd_length_squared(line.way)
        var nearest = limit
        var thread: Int?
        for piece in pieces {
            let to = piece.middle - line.start
            let along = simd_dot(to, line.way)
            guard
                simd_length_squared(to) - along * along / squared <= piece.radius * piece.radius
            else { continue }
            for first in stride(from: piece.firstIndex, to: piece.firstIndex + indicesAPiece, by: 3) {
                let corners = (0..<3).map { mesh.positions[Int(mesh.indices[first + $0])] }
                guard
                    let distance = Self.distance(along: line, toTriangle: corners[0], corners[1], corners[2]),
                    distance < nearest
                else { continue }
                nearest = distance
                thread = mesh.threadIndices[Int(mesh.indices[first])]
            }
        }
        return thread.map { (nearest, $0) }
    }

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

    private static func turned(_ point: SIMD3<Float>, by angle: Float) -> SIMD3<Float> {
        let (c, s) = (cos(angle), sin(angle))
        return SIMD3(point.x, c * point.y - s * point.z, s * point.y + c * point.z)
    }
}
