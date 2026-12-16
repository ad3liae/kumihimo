import RealityKit
import SwiftUI
import simd

/// How the solid braid is held: turned about its own axis, and how close. One a
/// screen; the drag, the pinch and VoiceOver's actions all go through it.
@MainActor
final class BraidViewerController: ObservableObject {
    /// The smallest, whatever the braid opens at: the sections laid are counted for it
    /// (`BraidViewportCoverage`).
    static let minimumScale: Float = 0.65
    /// The largest, times what the braid opens at.
    static let maximumScale: Float = 1.8

    @Published private(set) var didFailToRender = false
    @Published private(set) var didRender = false

    private weak var modelRoot: Entity?
    private(set) var roll: Float = 0
    private(set) var scale: Float = 1
    /// What the braid is first shown at and goes back to (`BraidSolidScene`).
    private var openingScale: Float = 1

    /// A braid in place of another keeps the turn, and how much closer or further
    /// than its opening the other was held.
    func connect(modelRoot: Entity, openingScale: Float = 1) {
        self.modelRoot = modelRoot
        let zoomed = scale / self.openingScale
        self.openingScale = openingScale
        scale = within(zoomed * openingScale)
        applyTransform()
        publishRenderState(didRender: true, didFail: false)
    }

    func reportFailure() {
        modelRoot = nil
        publishRenderState(didRender: false, didFail: true)
    }

    func rotate(horizontal: Float) {
        roll += horizontal
        applyTransform()
    }

    func zoom(by factor: Float) {
        scale = within(scale * factor)
        applyTransform()
    }

    func reset() {
        roll = 0
        scale = openingScale
        applyTransform()
    }

    private func within(_ scale: Float) -> Float {
        min(max(scale, Self.minimumScale), Self.maximumScale * openingScale)
    }

    private func applyTransform() {
        guard let modelRoot else { return }
        modelRoot.orientation = simd_quatf(angle: roll, axis: SIMD3<Float>(1, 0, 0))
        modelRoot.scale = SIMD3<Float>(repeating: scale)
    }

    private func publishRenderState(didRender: Bool, didFail: Bool) {
        guard self.didRender != didRender || didFailToRender != didFail else { return }
        Task { @MainActor [weak self] in
            self?.didRender = didRender
            self?.didFailToRender = didFail
        }
    }
}
