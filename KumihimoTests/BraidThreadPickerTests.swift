import CoreGraphics
import RealityKit
import simd
import SwiftData
import Testing
@testable import Kumihimo

/// Task 106: **the thread under a finger on the solid is named by its place on the
/// stand**, and colouring it from there repaints the braid without building it
/// again.
@MainActor
struct BraidThreadPickerTests {
    /// The solid's view on an iPhone 16.
    private nonisolated static let view = CGSize(width: 361, height: 321)

    private nonisolated static let seen: [(id: String, places: [(x: Double, y: Double, place: Int?)])] = [
        // A row of it, left to right, crosses from section to section.
        ("yatsu-kongo-s-8", [
            (37, 162, 1), (90, 161, 3), (142, 159, 6), (195, 157, 8), (247, 156, 5),
            (298, 154, 7), (343, 152, 2), (112, 144, 4), (180, 60, nil), (180, 300, nil),
        ]),
        ("hira-genji-16", [
            (20, 155, 8), (55, 155, 1), (347, 155, 8), (53, 185, 15), (343, 185, 10),
            (23, 127, 3), (90, 127, 14), (123, 127, 13), (290, 127, 3), (180, 60, nil),
        ]),
        ("maru-genji-16", [
            (23, 159, 4), (53, 159, 14), (83, 159, 13), (113, 159, 3), (303, 159, 14),
            (337, 159, 13), (47, 177, 11), (77, 177, 12), (107, 177, 6), (137, 177, 5),
        ]),
    ]

    /// **The places are read off the braid as RealityKit drew it**, every place in a
    /// colour of its own (iPhone 16 simulator, 2026-12-16), and not off the picker.
    @Test(arguments: seen.indices)
    func aPointOfTheViewIsTheThreadDrawnThere(index: Int) throws {
        let (id, places) = Self.seen[index]
        let picker = try Self.picker(id)
        for (x, y, place) in places {
            let picked = picker.place(at: CGPoint(x: x, y: y), in: Self.view, roll: 0, scale: 1)
            #expect(picked == place, "\(id) at \(x), \(y)")
        }
    }

    /// **A thread keeps its place from section to section**, though its number in
    /// the section changes there. The silk nearest the camera is in front of all
    /// else; each is followed from section 0 by its own joins until the numbers have
    /// come home, with the braid turned and zoomed.
    @Test(arguments: ["hira-genji-16", "maru-genji-16"])
    func aThreadIsTheSamePlaceInEverySection(id: String) throws {
        let section = try SharedMeshes.section(id)
        let picker = try Self.picker(id)
        let layout = BraidSolidLayout(section: section)
        #expect(section.threadsHomeAfter > 1)
        let toEdge = tan(BraidSolidScene.verticalFieldOfView / 2)

        for (roll, scale) in [(Float(0), Float(1)), (1.1, 0.7), (2.6, 1.6), (-1.9, 1)] {
            let turn = simd_quatf(angle: roll + layout.frontTurn, axis: SIMD3(1, 0, 0))
            let size = layout.unitsPerD * scale
            // Each silk and the place its thread had in section 0.
            var following = section.silks.indices.map { (silk: $0, place: section.silks[$0].thread) }
            for index in 0...section.threadsHomeAfter {
                var front = (point: SIMD3<Float>(0, 0, -.infinity), place: 0)
                for (silk, place) in following {
                    for point in section.silks[silk].points {
                        let placed = section.placed(SIMD3<Double>(point), inSection: index)
                        let stood = turn.act(SIMD3<Float>(placed)) * size
                        if stood.z > front.point.z { front = (stood, place) }
                    }
                }
                front.point.z += Float(section.silkDiameter / 2) * size
                let away = (BraidSolidScene.cameraDistance - front.point.z) * toEdge
                let half = Self.view.height / 2
                let point = CGPoint(
                    x: Self.view.width / 2 + half * CGFloat(front.point.x / away),
                    y: half - half * CGFloat(front.point.y / away)
                )
                #expect(
                    picker.place(at: point, in: Self.view, roll: roll, scale: scale) == front.place,
                    "\(id), section \(index), turned \(roll)"
                )
                following = following.map { (section.silks[$0.silk].next, $0.place) }
            }
        }
    }

    /// **The thread picked is the one picked off the whole surface** (Task 137 追補2), on
    /// every braid: front and back, along the middle and out to both edges and past them.
    @Test(arguments: BraidMethodCatalog.recipes.map(\.id))
    func theThreadPickedIsTheOneTheWholeSurfaceGives(id: String) throws {
        let section = try SharedMeshes.section(id)
        let scale = BraidSolidScene.openingScale(of: section)
        // A third of the view's height across: to 0.5 at the edge, and 0.6 off it.
        let across = Self.view.height * Double(BraidSolidScene.openingShare)
        let rows = [-0.6, -0.48, -0.25, 0, 0.25, 0.48, 0.6].map { Self.view.height / 2 + $0 * across }
        let points = Array(stride(from: 12, to: Self.view.width, by: 48)).flatMap { x in
            rows.map { CGPoint(x: x, y: $0) }
        }
        let picked = try Self.pickedBothWays(section, at: points, scale: scale)
        #expect(Set(picked.compactMap { $0 }).count >= min(section.threads.count / 2, 6), "\(picked)")
        #expect(picked.contains(nil))
    }

    /// The same, close by where 返し組 turn back: a hand-over at the section's ends and
    /// another in its middle, both in the view with the braid held furthest off.
    @Test(arguments: ["yatsu-kongo-gaeshi-8", "juroku-kongo-gaeshi-16", "juni-kongo-gaeshi-12"])
    func theThreadPickedIsTheSameWhereTheBraidTurnsBack(id: String) throws {
        let section = try SharedMeshes.section(id)
        let layout = BraidSolidLayout(section: section)
        let scale = BraidViewerController.minimumScale
        let size = layout.unitsPerD * scale
        let toEdge = tan(BraidSolidScene.verticalFieldOfView / 2)
        // The points of the view over places on the side towards the camera, D.
        func seen(_ x: Double, _ y: Double) -> CGPoint {
            let near = BraidSolidScene.cameraDistance - Float(section.outline.narrowest / 2) * size
            let half = Self.view.height / 2 / Double(near * toEdge) * Double(size)
            return CGPoint(x: Self.view.width / 2 + x * half, y: Self.view.height / 2 - y * half)
        }
        let rows = [-0.44, -0.2, 0, 0.2, 0.44].map { $0 * section.outline.widest }
        let places = [0, section.length / 2].flatMap { turn in
            [-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2].map { turn + $0 }
        }
        let points = places.flatMap { place in rows.map { seen(place, $0) } }
        #expect(points.allSatisfy { CGRect(origin: .zero, size: Self.view).contains($0) })
        let picked = try Self.pickedBothWays(section, at: points, scale: scale)
        #expect(Set(picked.compactMap { $0 }).count > section.threads.count * 3 / 4)
    }

    /// What the app picks at each point, front and back, each held against
    /// `WholeSurfacePicker`.
    private static func pickedBothWays(
        _ section: BraidSilkSection, at points: [CGPoint], scale: Float
    ) throws -> [Int?] {
        let picker = BraidThreadPicker(section: section)
        let whole = WholeSurfacePicker(section: section, mesh: try SharedMeshes.mesh(section.id))
        return [Float(0), .pi].flatMap { roll in
            points.map { point in
                let picked = picker.place(at: point, in: view, roll: roll, scale: scale)
                #expect(
                    picked == whole.place(at: point, in: view, roll: roll, scale: scale),
                    "\(section.id) at \(point), turned \(roll)"
                )
                return picked
            }
        }
    }

    /// **A colour chosen in the detail goes into the draft and onto the braid, and
    /// only the materials change**: the same entities, with the same mesh.
    @Test func aColourChosenGoesIntoTheDraftAndBuildsNothingAgain() throws {
        let section = try SharedMeshes.section("yatsu-kongo-s-8")
        let container = try ModelContainer(
            for: KumihimoProject.self,
            configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        let store = ProjectEditorStore(
            persistence: ProjectEditorPersistenceService(context: container.mainContext)
        )
        store.requestThreadCount(8)
        let scene = try BraidSolidScene(
            section: section, assignments: store.draft.threadAssignments, selected: [7]
        )
        scene.cover(Self.view)
        let before = Self.drawn(in: scene)
        #expect(!before.isEmpty)

        let blue = ThreadColorID(rawValue: "amerry-f-513")
        store.setColor(blue, at: 7)
        #expect(store.draft.threadAssignments.first { $0.position == 7 }?.colorID == blue)
        #expect(store.draft.threadAssignments.filter { $0.colorID == blue }.count == 1)
        #expect(store.hasUnsavedChanges)

        try scene.paint(store.draft.threadAssignments, selected: [7])
        let after = Self.drawn(in: scene)
        #expect(before.count == after.count)
        for (old, new) in zip(before, after) {
            #expect(old.entity === new.entity && old.mesh === new.mesh)
            #expect(old.texture !== new.texture)
        }
    }

    private static func picker(_ id: String) throws -> BraidThreadPicker {
        BraidThreadPicker(section: try SharedMeshes.section(id))
    }

    private static func drawn(
        in scene: BraidSolidScene
    ) -> [(entity: ModelEntity, mesh: MeshResource, texture: TextureResource?)] {
        scene.modelRoot.children.flatMap(\.children).compactMap { entity in
            guard let entity = entity as? ModelEntity, let model = entity.model else { return nil }
            let material = model.materials.first as? PhysicallyBasedMaterial
            return (entity, model.mesh, material?.baseColor.texture?.resource)
        }
    }
}
