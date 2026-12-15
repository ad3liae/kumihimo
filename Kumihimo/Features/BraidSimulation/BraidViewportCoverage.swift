import Foundation
import simd

/// How many of a braid's sections it takes to run off both ends of the view.
///
/// **Counted for the smallest the braid can be pinched to**, so no end ever comes
/// into sight and a pinch builds nothing. The sections off the view at any one
/// time are entities of their own and RealityKit does not draw them.
enum BraidViewportCoverage {
    /// A section's silks do not all begin and end at one cut, so one more section
    /// stands at each end than the width needs.
    static let spareSectionsAtEachEnd = 1
    /// A guard against a measurement gone wrong, far above any real view: at this
    /// many, the thinnest section runs past a view nine times as wide as tall.
    static let maximumSectionsEachSide = 80

    /// The sections, as many to each side of the middle. `nil` when there is no
    /// view yet, or the numbers are not a camera's.
    static func sections(
        filling viewportSize: SIMD2<Float>,
        cameraDistance: Float,
        verticalFieldOfView: Float,
        minimumScale: Float,
        sectionLength: Float
    ) -> Range<Int>? {
        let numbers = [
            viewportSize.x, viewportSize.y, cameraDistance, verticalFieldOfView,
            minimumScale, sectionLength,
        ]
        guard
            numbers.allSatisfy({ $0.isFinite && $0 > 0 }),
            verticalFieldOfView < .pi
        else { return nil }

        // At the depth of the braid's axis: what can be seen of the braid is
        // nearer than that, where the view is narrower.
        let visibleHalfWidth = cameraDistance * tan(verticalFieldOfView / 2)
            * viewportSize.x / viewportSize.y
        let needed = visibleHalfWidth / minimumScale / sectionLength
        guard needed.isFinite, needed < Float(maximumSectionsEachSide) else {
            return -maximumSectionsEachSide..<maximumSectionsEachSide
        }
        let each = Int(needed.rounded(.up)) + spareSectionsAtEachEnd
        return -each..<each
    }
}
