import RealityKit
import SwiftUI
import UIKit
import os

/// The RealityKit view a braid is turned in. **One view for every braid**; which
/// braid it is comes as its section.
struct BraidSolidRealityView: UIViewRepresentable {
    let section: BraidSilkSection
    let assignments: [ThreadAssignment]
    let controller: BraidViewerController
    let viewportSize: CGSize

    @Environment(\.colorScheme) private var colorScheme

    func makeCoordinator() -> Coordinator {
        Coordinator(controller: controller)
    }

    func makeUIView(context: Context) -> ARView {
        let view = ARView(
            frame: .zero,
            cameraMode: .nonAR,
            automaticallyConfigureSession: false
        )
        updateBackground(of: view)
#if DEBUG
        if BraidComparisonPreviewData.metersFrames {
            context.coordinator.meter = BraidFrameMeter(view: view, controller: controller)
        }
#endif

        let pan = UIPanGestureRecognizer(
            target: context.coordinator,
            action: #selector(Coordinator.handlePan(_:))
        )
        pan.maximumNumberOfTouches = 1
        view.addGestureRecognizer(pan)

        let pinch = UIPinchGestureRecognizer(
            target: context.coordinator,
            action: #selector(Coordinator.handlePinch(_:))
        )
        view.addGestureRecognizer(pinch)

        let doubleTap = UITapGestureRecognizer(
            target: context.coordinator,
            action: #selector(Coordinator.handleDoubleTap(_:))
        )
        doubleTap.numberOfTapsRequired = 2
        view.addGestureRecognizer(doubleTap)

        context.coordinator.show(section, assignments: assignments, in: view)
        return view
    }

    func updateUIView(_ uiView: ARView, context: Context) {
        updateBackground(of: uiView)
        context.coordinator.show(section, assignments: assignments, in: uiView)
        context.coordinator.cover(viewportSize)
    }

    private func updateBackground(of view: ARView) {
        let interfaceStyle: UIUserInterfaceStyle = colorScheme == .dark ? .dark : .light
        let traits = UITraitCollection(userInterfaceStyle: interfaceStyle)
        let color = UIColor.secondarySystemBackground.resolvedColor(with: traits)
        view.environment.background = .color(color)
    }

    @MainActor
    final class Coordinator: NSObject {
        private static let logger = Logger(
            subsystem: "com.example.Kumihimo",
            category: "BraidSolid"
        )

        private let controller: BraidViewerController
        private var scene: BraidSolidScene?
        private var shown: (sectionID: String, assignments: [ThreadAssignment])?
#if DEBUG
        var meter: BraidFrameMeter?
#endif

        init(controller: BraidViewerController) {
            self.controller = controller
        }

        /// Builds the braid the first time, paints it when only the colours have
        /// changed, and does nothing when nothing has.
        func show(_ section: BraidSilkSection, assignments: [ThreadAssignment], in view: ARView) {
            if let shown, shown.sectionID == section.id, shown.assignments == assignments { return }
            do {
                if let scene, shown?.sectionID == section.id {
                    try scene.paint(assignments)
                } else {
                    let scene = try BraidSolidScene(section: section, assignments: assignments)
                    scene.stand(in: view)
                    self.scene = scene
                    controller.connect(modelRoot: scene.modelRoot)
                }
            } catch {
                Self.logger.error(
                    """
                    \(section.id, privacy: .public) could not be drawn: \
                    \(String(describing: error), privacy: .public)
                    """
                )
                view.scene.anchors.removeAll()
                scene = nil
                controller.reportFailure()
            }
            shown = (section.id, assignments)
        }

        func cover(_ viewportSize: CGSize) {
            scene?.cover(viewportSize)
        }

        @objc func handlePan(_ gesture: UIPanGestureRecognizer) {
            let translation = gesture.translation(in: gesture.view)
            controller.rotate(horizontal: Float(translation.x) * 0.008)
            gesture.setTranslation(.zero, in: gesture.view)
        }

        @objc func handlePinch(_ gesture: UIPinchGestureRecognizer) {
            controller.zoom(by: Float(gesture.scale))
            gesture.scale = 1
        }

        @objc func handleDoubleTap(_ gesture: UITapGestureRecognizer) {
            controller.reset()
        }
    }
}
