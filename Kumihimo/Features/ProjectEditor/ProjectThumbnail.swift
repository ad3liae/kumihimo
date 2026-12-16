import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

/// The small square picture of a project on the home screen (Task 107), **in the
/// project's own colours**: its braid, painted from the picture the app carries; or,
/// with no braid or one the app does not handle, the stand its colours are set out on.
///
/// Derived from the project and never read back as anything else. Clear where there is
/// nothing, so that it sits on a light screen and on a dark one.
enum ProjectThumbnail {
    /// Pixels: the height of the smaller pictures carried, which is more than the
    /// home screen shows at three pixels to a point.
    static let side = BraidSilkPictureFile.cardHeight * 2

    /// PNG. `nil` when there are no threads.
    static func data(braid presetID: BraidPresetID?, assignments: [ThreadAssignment]) -> Data? {
        let image = presetID.flatMap { braid($0, assignments: assignments) } ?? stand(assignments)
        return image.flatMap(png)
    }

    private static func braid(_ presetID: BraidPresetID, assignments: [ThreadAssignment]) -> CGImage? {
        guard
            let recipe = BraidMethodCatalog.recipe(for: presetID),
            let section = BraidSilkLibrary.section(for: recipe),
            let colours = try? BraidSilkColours.bySection(of: section, assignments: assignments).first,
            let picture = BraidSilkPictures.carried(id: section.id, width: side, height: side)
        else { return nil }
        return picture.image(colours: colours)
    }

    /// The stand from above with its threads, as `KumihimoBoardView` has it but
    /// without the numbers, which could not be read at this size.
    private static func stand(_ assignments: [ThreadAssignment]) -> CGImage? {
        guard
            !assignments.isEmpty,
            let space = CGColorSpace(name: CGColorSpace.sRGB),
            let context = CGContext(
                data: nil, width: side, height: side, bitsPerComponent: 8, bytesPerRow: 0,
                space: space, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
            )
        else { return nil }
        // From the middle, and one to the side.
        context.translateBy(x: CGFloat(side) / 2, y: CGFloat(side) / 2)
        context.scaleBy(x: CGFloat(side), y: CGFloat(side))
        context.setLineCap(.butt)

        let reach = 0.37
        context.setFillColor(CGColor(srgbRed: 0.64, green: 0.52, blue: 0.37, alpha: 0.3))
        context.fillEllipse(in: square(around: .zero, radius: reach))

        let threads = assignments.map { assignment in
            let angle = 2 * Double.pi * Double(assignment.position - 1) / Double(assignments.count)
            let colour = (ThreadColorCatalog.color(for: assignment.colorID) ?? ThreadColorCatalog.defaultColor)
                .renderColor.sRGB
            return (
                end: CGPoint(x: sin(angle) * reach, y: cos(angle) * reach),
                colour: CGColor(
                    srgbRed: CGFloat(colour.x), green: CGFloat(colour.y), blue: CGFloat(colour.z), alpha: 1
                )
            )
        }
        let edge = CGColor(gray: 0.35, alpha: 1)
        for (width, isEdge) in [(0.034, true), (0.022, false)] {
            for thread in threads {
                context.setStrokeColor(isEdge ? edge : thread.colour)
                context.setLineWidth(width)
                context.strokeLineSegments(between: [.zero, thread.end])
            }
        }
        // As large as leaves room between sixteen of them.
        let ball = min(0.08, reach * .pi / Double(assignments.count) * 0.86)
        context.setStrokeColor(edge)
        context.setLineWidth(0.008)
        for thread in threads {
            context.setFillColor(thread.colour)
            context.fillEllipse(in: square(around: thread.end, radius: ball))
            context.strokeEllipse(in: square(around: thread.end, radius: ball))
        }
        return context.makeImage()
    }

    private static func square(around middle: CGPoint, radius: CGFloat) -> CGRect {
        CGRect(x: middle.x - radius, y: middle.y - radius, width: 2 * radius, height: 2 * radius)
    }

    private static func png(_ image: CGImage) -> Data? {
        let data = NSMutableData()
        guard
            let destination = CGImageDestinationCreateWithData(
                data, UTType.png.identifier as CFString, 1, nil
            )
        else { return nil }
        CGImageDestinationAddImage(destination, image, nil)
        return CGImageDestinationFinalize(destination) ? data as Data : nil
    }
}
