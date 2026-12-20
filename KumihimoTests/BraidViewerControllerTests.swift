import RealityKit
import simd
import Testing
@testable import Kumihimo

@MainActor
struct BraidViewerControllerTests {
    @Test func rotationOnlyChangesTheLongAxisRoll() {
        let controller = BraidViewerController()
        let root = Entity()
        controller.connect(modelRoot: root)

        controller.rotate(horizontal: .pi / 4)

        #expect(abs(controller.roll - .pi / 4) < 0.000_001)
        #expect(abs(root.orientation.imag.y) < 0.000_001)
        #expect(abs(root.orientation.imag.z) < 0.000_001)
    }

    /// **A solid that came after and has gone leaves the one there held** (Task 120), as
    /// when the editor is laid out twice while it opens.
    @Test func aSolidThatCameAndWentLeavesTheOneThereTurning() {
        let controller = BraidViewerController()
        let root = Entity()
        controller.connect(modelRoot: root)
        do {
            let passing = Entity()
            controller.connect(modelRoot: passing)
        }

        controller.rotate(horizontal: .pi / 4)

        #expect(root.orientation == simd_quatf(angle: .pi / 4, axis: SIMD3<Float>(1, 0, 0)))
    }

    @Test func zoomIsClampedAndResetRestoresRotationAndScale() {
        let controller = BraidViewerController()
        let root = Entity()
        controller.connect(modelRoot: root)

        controller.rotate(horizontal: .pi / 3)
        controller.zoom(by: 0.001)
        #expect(controller.scale == BraidViewerController.minimumScale)
        controller.zoom(by: 1_000)
        #expect(controller.scale == BraidViewerController.maximumScale)

        controller.reset()
        #expect(controller.roll == 0)
        #expect(controller.scale == 1)
        #expect(root.orientation == simd_quatf(angle: 0, axis: SIMD3<Float>(1, 0, 0)))
        #expect(root.scale == SIMD3<Float>(repeating: 1))
    }

    /// **A braid opens at a scale of its own and goes back to it** (Task 107); the
    /// smallest is the same for all. Another braid in its place opens at its own.
    @Test func theViewerGoesBackToWhatTheBraidOpensAt() {
        let controller = BraidViewerController()
        let root = Entity()
        controller.connect(modelRoot: root, openingScale: 1.7)
        #expect(controller.scale == 1.7 && root.scale == SIMD3<Float>(repeating: 1.7))

        controller.zoom(by: 1_000)
        #expect(controller.scale == BraidViewerController.maximumScale * 1.7)
        controller.zoom(by: 0.001)
        #expect(controller.scale == BraidViewerController.minimumScale)
        controller.reset()
        #expect(controller.scale == 1.7 && root.scale == SIMD3<Float>(repeating: 1.7))

        controller.connect(modelRoot: root, openingScale: 1.2)
        #expect(controller.scale == 1.2)
    }

    /// **Every braid is about a third of the view's height across when it opens**
    /// (the author, Task 107): the silks as the camera sees them, over the length of
    /// a braid that turns.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func everyBraidOpensAThirdOfTheViewAcross(id: String) throws {
        let section = try SharedMeshes.section(id)
        let layout = BraidSolidLayout(section: section)
        let size = layout.unitsPerD * BraidSolidScene.openingScale(of: section)
        let front = simd_quatf(angle: layout.frontTurn, axis: SIMD3(1, 0, 0))
        let toEdge = tan(BraidSolidScene.verticalFieldOfView / 2)
        let silk = Float(section.silkDiameter / 2) * size

        var (lowest, highest) = (Float.infinity, -Float.infinity)
        for index in 0..<10 {
            for point in section.silks.flatMap(\.points) {
                let placed = section.placed(SIMD3<Double>(point), inSection: index)
                let stood = front.act(SIMD3<Float>(placed)) * size
                let edge = (BraidSolidScene.cameraDistance - stood.z) * toEdge
                lowest = min(lowest, (stood.y - silk) / edge)
                highest = max(highest, (stood.y + silk) / edge)
            }
        }
        let share = (highest - lowest) / 2
        #expect(share > 0.29 && share < 0.37, "\(id): \(share)")
    }
}
