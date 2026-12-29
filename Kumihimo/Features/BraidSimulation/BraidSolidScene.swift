import Metal
import RealityKit
import UIKit
import simd

/// The scene a braid is drawn in: its sections laid end to end, the camera and the
/// lights.
///
/// **One section's meshes, however long the braid is.** A section is built once; the cord is
/// those meshes stood again and again, turned and moved as the solution says
/// (`BraidSilkSection.placed`). What differs from one section to the next is which
/// colour each thread has there, and that is the material's: a vertex says which
/// thread it is of and how open to the light, and the material's texture has the
/// colours of that section's threads side by side, each from dark to light.
@MainActor
final class BraidSolidScene {
    nonisolated static let cameraDistance: Float = 4.4
    nonisolated static let verticalFieldOfView: Float = .pi / 3
    /// How much of the view's height a braid is across when it is first shown (the
    /// author, Task 107). It runs off both ends whatever the view's shape.
    nonisolated static let openingShare: Float = 1 / 3
    /// Neutral three-point lighting, exposed low enough that a crest keeps the
    /// catalogue colour instead of washing out to a pale tint.
    static let keyLightIntensity: Float = 1_500
    static let fillLightIntensity: Float = 520
    static let rimLightIntensity: Float = 380
    static let roughness: Float = 0.7

    enum SceneError: Error {
        case textureGenerationFailed
    }

    /// What the viewer turns and zooms.
    let modelRoot = Entity()

    private let section: BraidSilkSection
    private let layout: BraidSolidLayout
    /// A section, in the parts it was handed over in.
    private let meshes: [MeshResource]
    private let braid = Entity()
    /// One a section until the thread numbers come home, and then round again.
    private var materials: [PhysicallyBasedMaterial]
    /// A section's, one a part.
    private var entities = [Int: [ModelEntity]]()
    private lazy var picker = BraidThreadPicker(section: section)

    /// What to zoom a braid by for it to be `openingShare` of the view across, flat
    /// braids and round ones alike. **Only the viewer's**: the cards' pictures are drawn
    /// at `BraidSolidLayout`'s own size.
    nonisolated static func openingScale(of section: BraidSilkSection) -> Float {
        let across = Float(section.outline.widest) * BraidSolidLayout(section: section).unitsPerD
        return openingShare * 2 * cameraDistance * tan(verticalFieldOfView / 2) / across
    }

    /// `selected` is the places on the stand of the threads picked out, if any are.
    init(section: BraidSilkSection, assignments: [ThreadAssignment], selected: Set<Int> = []) throws {
        self.section = section
        layout = BraidSolidLayout(section: section)
        meshes = try Self.meshes(for: section)
        materials = try Self.materials(for: section, assignments: assignments, selected: selected)

        braid.scale = SIMD3(repeating: layout.unitsPerD)
        braid.orientation = simd_quatf(angle: layout.frontTurn, axis: SIMD3(1, 0, 0))
        modelRoot.addChild(braid)
    }

    /// Stands the braid in the view, with its camera and lights, in place of
    /// whatever was there.
    func stand(in view: ARView) {
        view.scene.anchors.removeAll()
        let anchor = AnchorEntity(world: .zero)
        anchor.addChild(modelRoot)

        let camera = PerspectiveCamera()
        camera.look(at: .zero, from: SIMD3(0, 0, Self.cameraDistance), relativeTo: nil)
        camera.camera.fieldOfViewInDegrees = Self.verticalFieldOfView * 180 / .pi
        anchor.addChild(camera)

        for (intensity, position) in [
            (Self.keyLightIntensity, SIMD3<Float>(0.5, 2.2, 3)),
            (Self.fillLightIntensity, SIMD3<Float>(-1.5, -1, 2)),
            (Self.rimLightIntensity, SIMD3<Float>(0.2, 1, -3)),
        ] {
            let light = DirectionalLight()
            light.light.intensity = intensity
            light.look(at: .zero, from: position, relativeTo: nil)
            anchor.addChild(light)
        }
        view.scene.addAnchor(anchor)
    }

    /// Lays enough sections to run off both ends of the view. A view that grows
    /// gets the ones it lacks; one that shrinks keeps them.
    func cover(_ viewportSize: CGSize) {
        guard let sections = BraidViewportCoverage.sections(
            filling: SIMD2(Float(viewportSize.width), Float(viewportSize.height)),
            cameraDistance: Self.cameraDistance,
            verticalFieldOfView: Self.verticalFieldOfView,
            minimumScale: BraidViewerController.minimumScale,
            sectionLength: Float(section.length) * layout.unitsPerD
        ) else { return }
        for index in sections where entities[index] == nil {
            entities[index] = meshes.map { mesh in
                let entity = ModelEntity(mesh: mesh, materials: [material(inSection: index)])
                entity.orientation = simd_quatf(
                    angle: Float((Double(index) * section.turn).remainder(dividingBy: 2 * .pi)),
                    axis: SIMD3(1, 0, 0)
                )
                entity.position.x = Float(Double(index) * section.length)
                braid.addChild(entity)
                return entity
            }
        }
    }

    /// The place on the stand of the thread seen at a point of the view, or `nil`
    /// where there is no braid (`BraidThreadPicker`).
    func place(at point: CGPoint, in viewportSize: CGSize, roll: Float, scale: Float) -> Int? {
        picker.place(at: point, in: viewportSize, roll: roll, scale: scale)
    }

    /// Colours the braid afresh, the threads `selected` picked out if any are.
    /// **Nothing is built again.**
    func paint(_ assignments: [ThreadAssignment], selected: Set<Int> = []) throws {
        materials = try Self.materials(for: section, assignments: assignments, selected: selected)
        for (index, parts) in entities {
            for entity in parts { entity.model?.materials = [material(inSection: index)] }
        }
    }

    private func material(inSection index: Int) -> PhysicallyBasedMaterial {
        let count = materials.count
        return materials[((index % count) + count) % count]
    }

    // MARK: - The meshes

    /// The sections built so far. **A shape has no colours in it**, so each is
    /// built once while the app runs.
    private static var built = [String: [MeshResource]]()

    /// **About as many vertices as this to one mesh, at most** (Task 113 追補1).
    /// RealityKit takes a great deal more than a mesh's size for the moment it builds it.
    /// **Nothing drawn changes**: RealityKit still works out each vertex's tangents within
    /// its own tube, and every braid's picture is the same to the pixel.
    /// `MeshResource.Contents` is given no tangents, and every braid's shading moved, by up
    /// to 7 of 255.
    nonisolated static let verticesADescriptor = 40_000

    /// **A part is made, handed over and let go before the next is made** (Task 137 追補2),
    /// so that the app never holds the whole surface, nor RealityKit the room to build all
    /// of it. The caller has them all or none: a braid is never stood in part.
    private static func meshes(for section: BraidSilkSection) throws -> [MeshResource] {
        if let meshes = built[section.id] { return meshes }
        let shade = BraidSilkOpenness(section: section)
        let meshes = try BraidSilkMesh.parts(of: section, ofAbout: verticesADescriptor)
            .enumerated().map { number, silks in
                try autoreleasepool {
                    try MeshResource.generate(from: [descriptor(
                        of: BraidSilkMesh(section: section, silks: silks, shade: shade),
                        named: "\(section.id)-\(number)", threadCount: section.threads.count
                    )])
                }
            }
        built[section.id] = meshes
        return meshes
    }

    private static func descriptor(
        of surface: BraidSilkMesh, named name: String, threadCount: Int
    ) -> MeshDescriptor {
        let palette = SIMD2(Float(threadCount), Float(paletteShades))
        var descriptor = MeshDescriptor(name: name)
        descriptor.positions = MeshBuffer(surface.positions)
        descriptor.normals = MeshBuffer(surface.normals)
        descriptor.textureCoordinates = MeshBuffer(
            zip(surface.threadIndices, surface.openness).map { thread, openness in
                // The middle of the thread's column; texture rows count from the
                // bottom up, as RealityKit has them.
                (SIMD2(Float(thread), openness * (palette.y - 1)) + 0.5) / palette
            }
        )
        descriptor.primitives = .triangles(surface.indices)
        return descriptor
    }

    // MARK: - The colours

    private static func materials(
        for section: BraidSilkSection, assignments: [ThreadAssignment], selected: Set<Int>
    ) throws -> [PhysicallyBasedMaterial] {
        let sampler = MTLSamplerDescriptor()
        sampler.minFilter = .linear
        sampler.magFilter = .linear
        sampler.sAddressMode = .clampToEdge
        sampler.tAddressMode = .clampToEdge
        return try BraidSilkColours.bySection(
            of: section, assignments: assignments, selected: selected
        ).map { colours in
            var material = PhysicallyBasedMaterial()
            material.baseColor = .init(texture: .init(try palette(of: colours), sampler: .init(sampler)))
            material.metallic = .init(floatLiteral: 0)
            material.roughness = .init(floatLiteral: roughness)
            return material
        }
    }

    /// How many steps from dark to light the palette has.
    private static let paletteShades = 64

    /// A column a thread, in the order the mesh counts them, and a row a shade, the
    /// lightest at the top. Columns are several texels wide so that a vertex in the
    /// middle of one takes nothing from its neighbours.
    private static func palette(of colours: [SIMD3<Float>]) throws -> TextureResource {
        let texelsAColumn = 8
        var pixels = [UInt8]()
        for row in 0..<paletteShades {
            let light = 1 - Float(row) / Float(paletteShades - 1)
            for colour in colours {
                let lit = ThreadColorRendering.lit(colour, by: light)
                let texel = [lit.x, lit.y, lit.z, 1].map { UInt8(($0 * 255).rounded()) }
                for _ in 0..<texelsAColumn { pixels.append(contentsOf: texel) }
            }
        }
        let width = colours.count * texelsAColumn
        guard
            let space = CGColorSpace(name: CGColorSpace.sRGB),
            let provider = CGDataProvider(data: Data(pixels) as CFData),
            let image = CGImage(
                width: width, height: paletteShades, bitsPerComponent: 8, bitsPerPixel: 32,
                bytesPerRow: width * 4, space: space,
                bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue),
                provider: provider, decode: nil, shouldInterpolate: false,
                intent: .defaultIntent
            )
        else { throw SceneError.textureGenerationFailed }
        return try TextureResource.generate(from: image, options: .init(semantic: .color))
    }
}
