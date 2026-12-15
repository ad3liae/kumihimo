import RealityKit
import SwiftUI
import simd

/// How the solid braid is held: turned about its own axis, and how close. One a
/// screen; the drag, the pinch and VoiceOver's actions all go through it.
@MainActor
final class BraidViewerController: ObservableObject {
    static let minimumScale: Float = 0.65
    static let maximumScale: Float = 1.8

    @Published private(set) var didFailToRender = false
    @Published private(set) var didRender = false

    private weak var modelRoot: Entity?
    private(set) var roll: Float = 0
    private(set) var scale: Float = 1

    func connect(modelRoot: Entity) {
        self.modelRoot = modelRoot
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
        scale = min(max(scale * factor, Self.minimumScale), Self.maximumScale)
        applyTransform()
    }

    func reset() {
        roll = 0
        scale = 1
        applyTransform()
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
