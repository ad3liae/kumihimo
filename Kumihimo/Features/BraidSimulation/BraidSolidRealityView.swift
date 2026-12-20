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
    /// The places on the stand of the threads picked out, if any are.
    var selected: Set<Int> = []
    /// The solid itself, or a picture of it as it was when this went false
    /// (`BraidSolidPreview.isDrawn`).
    var isDrawn = true
    /// Called with the thread tapped, or `nil` where there is none. Without it a
    /// tap does nothing.
    var select: ((Int?) -> Void)?

    @Environment(\.colorScheme) private var colorScheme

    func makeCoordinator() -> Coordinator {
        Coordinator(controller: controller)
    }

    func makeUIView(context: Context) -> BraidSolidHolder {
        let holder = BraidSolidHolder()
        holder.show(controller.still)
        if isDrawn { stand(in: holder, context: context) }
        return holder
    }

    /// Makes the solid, and takes the picture off it once it is drawn.
    private func stand(in holder: BraidSolidHolder, context: Context) {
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
        pan.delegate = context.coordinator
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

        // Waits for the double tap to fail, so that going back to the front does
        // not select on the way.
        let tap = UITapGestureRecognizer(
            target: context.coordinator,
            action: #selector(Coordinator.handleTap(_:))
        )
        tap.require(toFail: doubleTap)
        view.addGestureRecognizer(tap)

        context.coordinator.select = select
        context.coordinator.show(section, assignments: assignments, selected: selected, in: view)
        holder.hold(view)
        context.coordinator.takePictureOff(holder)
    }

    func updateUIView(_ holder: BraidSolidHolder, context: Context) {
        guard isDrawn else {
            if holder.solid != nil {
                // One still there is of a solid that has not been seen since.
                if holder.still == nil {
                    controller.still = holder.picture()
                    holder.show(controller.still)
                }
                holder.letGo()
                context.coordinator.forget()
            }
            return
        }
        if holder.solid == nil { stand(in: holder, context: context) }
        guard let view = holder.solid else { return }
        updateBackground(of: view)
        context.coordinator.select = select
        context.coordinator.show(section, assignments: assignments, selected: selected, in: view)
        context.coordinator.cover(viewportSize)
    }

    static func dismantleUIView(_ holder: BraidSolidHolder, coordinator: Coordinator) {
        holder.letGo()
    }

    private func updateBackground(of view: ARView) {
        let interfaceStyle: UIUserInterfaceStyle = colorScheme == .dark ? .dark : .light
        let traits = UITraitCollection(userInterfaceStyle: interfaceStyle)
        let color = UIColor.secondarySystemBackground.resolvedColor(with: traits)
        view.environment.background = .color(color)
    }

    @MainActor
    final class Coordinator: NSObject, UIGestureRecognizerDelegate {
        private static let logger = Logger(
            subsystem: "com.example.Kumihimo",
            category: "BraidSolid"
        )

        private let controller: BraidViewerController
        private var scene: BraidSolidScene?
        private var shown: Shown?
        var select: ((Int?) -> Void)?
#if DEBUG
        var meter: BraidFrameMeter?
#endif

        private struct Shown: Equatable {
            let sectionID: String
            let assignments: [ThreadAssignment]
            let selected: Set<Int>
        }

        init(controller: BraidViewerController) {
            self.controller = controller
        }

        /// Builds the braid the first time, paints it when only the colours or the
        /// threads picked out have changed, and does nothing when nothing has.
        func show(
            _ section: BraidSilkSection, assignments: [ThreadAssignment], selected: Set<Int>,
            in view: ARView
        ) {
            let showing = Shown(sectionID: section.id, assignments: assignments, selected: selected)
            guard showing != shown else { return }
            do {
                if let scene, shown?.sectionID == section.id {
                    try scene.paint(assignments, selected: selected)
                } else {
                    let scene = try BraidSolidScene(
                        section: section, assignments: assignments, selected: selected
                    )
                    scene.stand(in: view)
                    self.scene = scene
                    controller.connect(
                        modelRoot: scene.modelRoot,
                        openingScale: BraidSolidScene.openingScale(of: section)
                    )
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
            shown = showing
        }

        /// The solid has gone, and is built afresh when there is one again.
        func forget() {
            scene = nil
            shown = nil
        }

        /// Takes the picture off a solid that has come back, **once the solid is seen under
        /// it**: while the screen just left slides away, its solid still has the turn to draw.
        /// `ARView.snapshot` is no sign of it. It answers for a frame that is not yet on the
        /// screen, and left the place empty for a third of a second.
        func takePictureOff(_ holder: BraidSolidHolder) {
            guard holder.still != nil, let solid = holder.solid else { return }
            Task { [weak holder, weak solid, controller] in
                // Two seconds at the most: a picture cannot be turned.
                for _ in 0..<120 {
                    try? await Task.sleep(for: .milliseconds(16))
                    // Gone, or under another screen again: the picture is still wanted.
                    guard let holder, let solid, holder.solid === solid else { return }
                    if holder.showsSolid { break }
                }
                guard let holder, let solid, holder.solid === solid else { return }
                holder.show(nil)
                controller.still = nil
            }
        }

        func cover(_ viewportSize: CGSize) {
            scene?.cover(viewportSize)
        }

        /// **A drag turns the braid only when it goes across** (Task 116): it turns about
        /// its long axis, to the drag's horizontal part alone. A drag up or down is left to
        /// a scroll view the solid is in, as on the editor in one column.
        func gestureRecognizerShouldBegin(_ gesture: UIGestureRecognizer) -> Bool {
            guard let pan = gesture as? UIPanGestureRecognizer else { return true }
            let velocity = pan.velocity(in: pan.view)
            return abs(velocity.x) >= abs(velocity.y)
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

        @objc func handleTap(_ gesture: UITapGestureRecognizer) {
            guard let view = gesture.view, let scene, let select else { return }
            select(scene.place(
                at: gesture.location(in: view), in: view.bounds.size,
                roll: controller.roll, scale: controller.scale
            ))
        }
    }
}
