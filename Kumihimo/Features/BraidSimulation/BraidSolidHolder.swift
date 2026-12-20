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
final class BraidSolidHolder: UIView {
    private(set) var solid: ARView?

    init(_ solid: ARView) {
        self.solid = solid
        super.init(frame: solid.frame)
        solid.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        addSubview(solid)
    }

    /// Never made from a nib.
    required init?(coder: NSCoder) { nil }

    /// Lets the solid go, whoever still holds this view.
    func letGo() {
        solid?.removeFromSuperview()
        solid = nil
    }
}
