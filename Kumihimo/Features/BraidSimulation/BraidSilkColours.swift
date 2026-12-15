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
    static func bySection(
        of section: BraidSilkSection, assignments: [ThreadAssignment]
    ) throws -> [[SIMD3<Float>]] {
        let colours = try colours(of: section, assignments: assignments)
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
}
