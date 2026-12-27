import Foundation
import simd

/// How a solved section is stood in front of the camera: how big, and which way
/// round.
///
/// **One rule for every braid, and no braid's name in it.**
struct BraidSolidLayout: Equatable, Sendable {
    /// The radius a round braid is drawn at, in scene units. What the drawers
    /// before Task 098 drew every tube at, so a braid stands as big as it did.
    static let radius = 0.48

    /// Scene units a D. Braids are drawn **as thick as each other** — the same area
    /// across — however many threads they have, so a flat braid is wider than a
    /// round one and thinner.
    let unitsPerD: Float
    /// Turned about the axis before it is shown. **A flat braid has its flat side to
    /// the camera; any other is turned with its widest there**: a round one's ridge
    /// of threads, rather than the valley between two, and **a square one's corner**,
    /// as the books photograph it (Task 102). **A section's header may choose otherwise**
    /// (`BraidSilkSection.front`, Task 113 追補1).
    let frontTurn: Float

    /// From how many times as wide as it is thick a braid is flat. The flat braid is
    /// 2.1 times, the round ones within a tenth of as wide as they are thick — 鎖つなぎ組,
    /// whose stitches stand out, 1.17 times (Task 133) — and the square one 1.24 times,
    /// corner to corner against side to side.
    static let flatFrom = 1.5

    init(section: BraidSilkSection) {
        let meanRadius = (section.outline.widest * section.outline.narrowest).squareRoot() / 2
        unitsPerD = Float(Self.radius / meanRadius)
        let outline = section.outline
        let isFlat = outline.widest >= Self.flatFrom * outline.narrowest
        // The camera looks from +z, a quarter turn on from the angles' y.
        frontTurn = Float(.pi / 2 - (section.front ?? (isFlat ? outline.narrowestAngle : outline.widestAngle)))
    }
}
