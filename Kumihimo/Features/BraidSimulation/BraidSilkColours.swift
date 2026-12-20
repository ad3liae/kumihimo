import Foundation
import simd

/// Which colour each thread of a section is painted, section by section.
///
/// **The colour goes by the thread, and the thread by the number it had in section
/// 0**; the numbers are the recipe's places on the stand.
enum BraidSilkColours {
    enum ColourError: Error, Equatable {
        /// No colour for a place, or one that is not in the catalogue.
        case noColour(position: Int)
    }

    /// sRGB, thread by thread in the order of `BraidSilkSection.threads`: once for
    /// each section until the numbers come home, after which it goes round again.
    ///
    /// With threads `selected`, by their places on the stand, the others are set back
    /// from them (`setBack`) and they keep their colour. **They are all of one colour**
    /// (Task 119), so what the others are set back from is any one of them.
    static func bySection(
        of section: BraidSilkSection, assignments: [ThreadAssignment], selected: Set<Int> = []
    ) throws -> [[SIMD3<Float>]] {
        var colours = try colours(of: section, assignments: assignments)
        if let its = selected.min().flatMap({ colours[$0] }) {
            for (place, colour) in colours where !selected.contains(place) {
                colours[place] = setBack(colour, from: its)
            }
        }
        return (0..<section.threadsHomeAfter).map { index in
            let origin = section.threadsOfSectionZero(inSection: index)
            return section.threads.compactMap { thread in
                origin[thread.number].flatMap { colours[$0] }
            }
        }
    }

    /// The colour of every thread by its number in section 0.
    static func colours(
        of section: BraidSilkSection, assignments: [ThreadAssignment]
    ) throws -> [Int: SIMD3<Float>] {
        var colours = [Int: SIMD3<Float>]()
        for thread in section.threads {
            guard
                let assignment = assignments.first(where: { $0.position == thread.number }),
                let colour = ThreadColorCatalog.color(for: assignment.colorID)
            else { throw ColourError.noColour(position: thread.number) }
            colours[thread.number] = colour.renderColor.sRGB
        }
        return colours
    }

    // MARK: - Threads selected

    /// How far the other threads go towards `dark` or `pale` when some are selected.
    /// **Far enough to be told by lightness alone**: of the catalogue's 30 colours,
    /// no one of them set back comes within L* 16 of a selected one (Task 106).
    /// They keep enough of their own to say which colour they are.
    static let setBackShare: Float = 0.65
    private static let dark = SIMD3<Float>(repeating: 0.05)
    private static let pale = SIMD3<Float>(repeating: 0.97)
    /// The luminance half way between black and white to the eye (L* 50).
    private static let middleLuminance: Float = 0.184

    /// A colour as it is drawn behind the selected one: **darkened behind a light
    /// thread, and made pale behind a dark one**. One way alone would hide a thread
    /// of that lightness among the others.
    static func setBack(_ colour: SIMD3<Float>, from selected: SIMD3<Float>) -> SIMD3<Float> {
        let isLight = ThreadColorRendering.relativeLuminance(of: selected) > middleLuminance
        return simd_mix(colour, isLight ? dark : pale, SIMD3(repeating: setBackShare))
    }
}
