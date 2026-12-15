import Foundation
import simd

/// How open to the light each place on the silks is: 1 on a crest with nothing
/// over it, towards 0 deep between the threads.
///
/// **Read off the shape alone.** The lights in the scene throw no shadows, and
/// without this the silks at the bottom of a valley are as bright as the ones on
/// top of it and the relief is lost. What stands over a place is the silks within
/// `reach`, each counted as a string of balls of the silk's own thickness: a ball
/// hides from a surface what it fills of the sky there.
struct BraidSilkOpenness {
    /// How far a silk can shade from, D: the thickness of a thread.
    static let reach: Float = 1
    /// How dark the sky hidden makes a place. Chosen by eye against the book's
    /// photographs (Task 098); the shape does not say.
    static let strength: Float = 1.1

    /// The balls, in order along the braid, through the section and as far past it
    /// as `reach`.
    private let balls: [SIMD3<Float>]
    private let ballArea: Float

    init(section: BraidSilkSection) {
        let radius = Float(section.silkDiameter / 2)
        ballArea = radius * radius
        var balls = [SIMD3<Float>]()
        let x = section.silks.flatMap(\.points).map(\.x)
        let (low, high) = ((x.min() ?? 0) - Self.reach - radius, (x.max() ?? 0) + Self.reach + radius)
        let around = Int((Double(Self.reach) / section.length).rounded(.up)) + 1
        for index in -around...around {
            for silk in section.silks {
                var since = Float.infinity
                for (place, point) in silk.points.dropLast().enumerated() {
                    // One ball a thickness of silk, however close the points are.
                    if place > 0 { since += simd_distance(point, silk.points[place - 1]) }
                    guard since >= 2 * radius else { continue }
                    since = 0
                    let ball = SIMD3<Float>(section.placed(SIMD3<Double>(point), inSection: index))
                    if ball.x >= low, ball.x <= high { balls.append(ball) }
                }
            }
        }
        self.balls = balls.sorted { $0.x < $1.x }
    }

    /// For a ring round a silk: its places, on the silk's own surface, and the way
    /// out from the silk at each.
    func values(
        centre: SIMD3<Float>, positions: [SIMD3<Float>], normals: [SIMD3<Float>]
    ) -> [Float] {
        let near = balls[firstBall(from: centre.x - Self.reach)...]
            .prefix { $0.x <= centre.x + Self.reach }
            .filter { simd_distance_squared($0, centre) < Self.reach * Self.reach }
        return zip(positions, normals).map { position, normal in
            var hidden: Float = 0
            for ball in near {
                let way = ball - position
                let up = simd_dot(way, normal)
                guard up > 0 else { continue }
                let squared = max(simd_length_squared(way), ballArea)
                hidden += ballArea * up / (squared * squared.squareRoot())
            }
            return exp(-Self.strength * hidden)
        }
    }

    private func firstBall(from x: Float) -> Int {
        var (low, high) = (0, balls.count)
        while low < high {
            let middle = (low + high) / 2
            if balls[middle].x < x { low = middle + 1 } else { high = middle }
        }
        return low
    }
}
