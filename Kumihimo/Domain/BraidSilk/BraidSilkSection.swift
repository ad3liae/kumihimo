import Foundation
import simd

/// One repeating section of a solved braid: every silk thread's path through it.
///
/// **The shape is solved, not drawn** (Tasks 075–097): the silks are as short as
/// they can be without passing through each other. `Scripts/task097/FORMAT.md` is
/// the record of what the numbers mean; this is that record in Swift.
///
/// - Lengths are in D, the thickness of a bundle of ten silks (nineteen on the
///   four-thread braid). Angles are radians.
/// - `x` is the braid's axis and grows towards 天, the stand end; `y` is east and
///   `z` north (place 1's side) seen from above. Right-handed.
/// - A turn is positive anticlockwise seen from 天: from `y` towards `z`.
struct BraidSilkSection: Equatable, Sendable {
    /// A thread of the braid, named by the place on the stand it stands at where
    /// the section begins.
    struct Thread: Equatable, Sendable {
        let number: Int
        let silkCount: Int
        /// The number this thread goes by in the next section.
        let next: Int
    }

    /// A silk: one of the strands a thread is a bundle of.
    struct Silk: Equatable, Sendable {
        let thread: Int
        /// The silk, counted from 0, this one goes on as in the next section.
        let next: Int
        /// From its first point to **the first point of the silk it goes on as**.
        let points: [SIMD3<Float>]
    }

    /// How wide the braid is across, and in which directions it is widest and
    /// narrowest.
    struct Outline: Equatable, Sendable {
        let widest: Double
        let widestAngle: Double
        let narrowest: Double
        let narrowestAngle: Double
    }

    let id: String
    let length: Double
    let turn: Double
    /// After how many sections the thread numbers come home.
    let threadsHomeAfter: Int
    let silkDiameter: Double
    let threads: [Thread]
    let silks: [Silk]
    let outline: Outline
    /// **The direction to turn to the camera, where the header chooses one** (Task 113
    /// 追補1), measured as the outline's are. The author's choice of how to show it, and
    /// nothing of its shape: 返し組 is seen through where it turns back, looking down its
    /// widest. `nil` for the rule's (`BraidSolidLayout`).
    let front: Double?

    /// Where section `index` has a point of section 0: turned about the axis, then
    /// moved along it. **Worked out from section 0 every time**, so nothing adds up
    /// over a long braid.
    func placed(_ point: SIMD3<Double>, inSection index: Int) -> SIMD3<Double> {
        let angle = Double(index) * turn
        let (c, s) = (cos(angle), sin(angle))
        return SIMD3(
            point.x + Double(index) * length,
            c * point.y - s * point.z,
            s * point.y + c * point.z
        )
    }

    /// The thread whose **colour** each number of section `index` carries: colours
    /// travel with the threads, so a section's number is followed back to the
    /// number the thread had in section 0. `index` may be negative.
    func threadsOfSectionZero(inSection index: Int) -> [Int: Int] {
        // Once round `threadsHomeAfter` sections every number is itself again.
        let steps = ((index % threadsHomeAfter) + threadsHomeAfter) % threadsHomeAfter
        var origin = Dictionary(uniqueKeysWithValues: threads.map { ($0.number, $0.number) })
        for _ in 0..<steps {
            var following = [Int: Int]()
            for thread in threads { following[thread.next] = origin[thread.number] }
            origin = following
        }
        return origin
    }

    /// A silk followed through several sections as one line.
    struct Strand: Equatable, Sendable {
        /// The thread of section 0 its colour goes by.
        let thread: Int
        let points: [SIMD3<Double>]
    }

    /// **The sections joined up**: every silk followed through `sections` from the
    /// first, the point two sections share taken once. One strand a silk.
    func strands(through sections: Range<Int>) -> [Strand] {
        guard let first = sections.first else { return [] }
        let origin = threadsOfSectionZero(inSection: first)
        return silks.indices.map { start in
            var silk = start
            var points = [SIMD3<Double>]()
            for index in sections {
                if !points.isEmpty { points.removeLast() }
                points.append(contentsOf: silks[silk].points.map {
                    placed(SIMD3<Double>($0), inSection: index)
                })
                silk = silks[silk].next
            }
            let number = silks[start].thread
            return Strand(thread: origin[number] ?? number, points: points)
        }
    }

    /// How far the end of each silk is from where the next section begins it.
    var seamGaps: [Double] {
        silks.map { silk in
            guard let last = silk.points.last, let first = silks[silk.next].points.first else {
                return .infinity
            }
            return simd_distance(
                SIMD3<Double>(last), placed(SIMD3<Double>(first), inSection: 1)
            )
        }
    }
}
