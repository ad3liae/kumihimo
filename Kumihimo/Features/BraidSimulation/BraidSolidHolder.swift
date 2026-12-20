import RealityKit
import UIKit

/// What SwiftUI is handed in place of the solid's `ARView`, **so that the `ARView` goes
/// when the screen is done with it** (Task 122).
///
/// Once something has read the accessibility tree, as a tool that drives the screen does,
/// iOS goes on holding the view SwiftUI was handed, after it has left the screen. An
/// `ARView` held so goes on drawing, and **RealityKit lets one `ARView` draw a frame**:
/// the next one made, as when an iPad is turned and its columns change, never has its
/// turn, and what it draws is not put on the screen. Held so, this is an empty view.
///
/// **While another screen is over this one, a picture of the solid is here in its place**
/// (Task 120), for the same reason: the next screen's solid needs the turn. The picture is
/// there through the slide either way, and goes once the solid is drawn again under it.
final class BraidSolidHolder: UIView {
    private(set) var solid: ARView?
    private(set) var still: UIImageView?

    /// Stands a solid here, under the picture if there is one.
    func hold(_ solid: ARView) {
        letGo()
        self.solid = solid
        solid.frame = bounds
        solid.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        insertSubview(solid, at: 0)
    }

    /// The solid as it is on the screen now.
    func picture() -> UIImage? {
        guard let solid, !solid.bounds.isEmpty else { return nil }
        return UIGraphicsImageRenderer(bounds: solid.bounds).image { _ in
            solid.drawHierarchy(in: solid.bounds, afterScreenUpdates: false)
        }
    }

    /// Whether the braid is on the screen, or under the picture if there is one: **whatever
    /// is drawn there is not all one colour**, as the background alone is.
    var showsSolid: Bool {
        guard let solid, !solid.bounds.isEmpty else { return false }
        let side = 16
        var pixels = [UInt8](repeating: 0, count: side * side * 4)
        pixels.withUnsafeMutableBytes { buffer in
            guard let context = CGContext(
                data: buffer.baseAddress, width: side, height: side, bitsPerComponent: 8,
                bytesPerRow: side * 4, space: CGColorSpaceCreateDeviceRGB(),
                bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
            ) else { return }
            UIGraphicsPushContext(context)
            solid.drawHierarchy(
                in: CGRect(x: 0, y: 0, width: side, height: side), afterScreenUpdates: false
            )
            UIGraphicsPopContext()
        }
        return (0..<3).contains { channel in
            let values = stride(from: channel, to: pixels.count, by: 4).map { pixels[$0] }
            return (values.max() ?? 0) - (values.min() ?? 0) > 16
        }
    }

    /// Shows a picture of the solid over it, or none.
    func show(_ picture: UIImage?) {
        still?.removeFromSuperview()
        still = picture.map { picture in
            let still = UIImageView(image: picture)
            // Where the iPad has been turned meanwhile, the braid stays across the middle.
            still.contentMode = .scaleAspectFill
            still.frame = bounds
            still.autoresizingMask = [.flexibleWidth, .flexibleHeight]
            addSubview(still)
            return still
        }
    }

    /// Lets the solid go, whoever still holds this view.
    func letGo() {
        solid?.removeFromSuperview()
        solid = nil
    }
}
