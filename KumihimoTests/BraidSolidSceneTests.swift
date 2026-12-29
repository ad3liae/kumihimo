import RealityKit
import Testing
import UIKit
@testable import Kumihimo

/// Task 137 追補2: a section is handed to RealityKit a part at a time, and **stood all at
/// once or not at all**.
@MainActor
struct BraidSolidSceneTests {
    private static let view = CGSize(width: 361, height: 321)

    /// Every section laid has each part once, and all of them in the one place.
    @Test(arguments: ["yatsu-tsukushi-8", "yatsu-kongo-s-8", "hira-genji-16"])
    func everySectionStandsInAllItsParts(id: String) throws {
        let section = try SharedMeshes.section(id)
        let parts = BraidSilkMesh.parts(of: section, ofAbout: BraidSolidScene.verticesADescriptor)
        let scene = try BraidSolidScene(section: section, assignments: Self.assignments(section))
        #expect(Self.models(under: scene.modelRoot).isEmpty)

        scene.cover(Self.view)
        let bySection = Dictionary(grouping: Self.models(under: scene.modelRoot)) { $0.position.x }
        #expect(bySection.count > 1)
        for models in bySection.values {
            #expect(models.count == parts.count)
            #expect(Set(models.compactMap { $0.model.map { ObjectIdentifier($0.mesh) } }).count == parts.count)
            #expect(models.allSatisfy { $0.transform == models[0].transform })
        }
    }

    /// **None of the braid that was there is left when another takes its place**, though the
    /// one is in two parts and the other in one; a change of colour stands nothing new.
    @Test func aBraidInPlaceOfAnotherLeavesNoneOfIt() throws {
        let view = ARView(frame: CGRect(origin: .zero, size: Self.view), cameraMode: .nonAR, automaticallyConfigureSession: false)
        let coordinator = BraidSolidRealityView.Coordinator(controller: BraidViewerController())
        func stood(_ id: String, _ colours: [ThreadAssignment]? = nil) throws -> [ModelEntity] {
            let section = try SharedMeshes.section(id)
            coordinator.show(section, assignments: colours ?? Self.assignments(section), selected: [], in: view)
            coordinator.cover(Self.view)
            #expect(view.scene.anchors.count == 1)
            return view.scene.anchors.flatMap { Self.models(under: $0) }
        }
        func meshes(_ models: [ModelEntity]) -> Set<ObjectIdentifier> {
            Set(models.compactMap { $0.model.map { ObjectIdentifier($0.mesh) } })
        }

        let two = try stood("yatsu-tsukushi-8")
        #expect(meshes(two).count == 2)
        let one = try stood("kaku-yatsu-8")
        #expect(meshes(one).count == 1 && meshes(one).isDisjoint(with: meshes(two)))
        let painted = try stood("kaku-yatsu-8", Self.assignments(try SharedMeshes.section("kaku-yatsu-8"), from: 9))
        #expect(painted.map(ObjectIdentifier.init) == one.map(ObjectIdentifier.init))
        // Back again: the very parts made before.
        #expect(meshes(try stood("yatsu-tsukushi-8")) == meshes(two))
    }

    private static func models(under entity: Entity) -> [ModelEntity] {
        ((entity as? ModelEntity).map { [$0] } ?? []) + entity.children.flatMap { models(under: $0) }
    }

    private static func assignments(_ section: BraidSilkSection, from first: Int = 0) -> [ThreadAssignment] {
        section.threads.map {
            ThreadAssignment(position: $0.number, colorID: ThreadColorCatalog.colors[first + $0.number - 1].id)
        }
    }
}
