import Foundation

/// The sections' surfaces, each built once while the app runs. **A shape has no
/// colours in it**, so every colouring is the same one, and so are the card and
/// the solid.
///
/// Built where it is first asked for: the cards ask from the background, and the
/// solid opened from a card finds it done.
enum BraidSilkMeshes {
    private final class Store: @unchecked Sendable {
        // Held while a mesh is built, so that two askers never build the same one.
        private let lock = NSLock()
        private var meshes = [String: BraidSilkMesh]()

        func mesh(for section: BraidSilkSection) -> BraidSilkMesh {
            lock.withLock {
                if let mesh = meshes[section.id] { return mesh }
                let mesh = BraidSilkMesh(section: section)
                meshes[section.id] = mesh
                return mesh
            }
        }
    }

    private static let store = Store()

    static func mesh(for section: BraidSilkSection) -> BraidSilkMesh {
        store.mesh(for: section)
    }
}
