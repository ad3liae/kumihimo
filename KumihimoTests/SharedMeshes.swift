import Foundation
import Testing
@testable import Kumihimo

/// **The sections and surfaces the tests read, each made once a run** (Task 056;
/// the solved shapes since Task 098).
///
/// A section is read and checked against its header, and its surface built, the
/// first time something asks, and handed to everything after. The sections are the
/// app's own (`BraidSilkLibrary`); **the surfaces are kept here alone**, since the app
/// lets each go once it is handed over (Task 137 追補2). **Handing a test a shared one
/// does not change what it checks**: they are values, and nothing about a colouring is
/// in them.
///
/// **Not for a test whose question is the reading or the making itself.** Those
/// call `BraidSilkSectionFile` and `BraidSilkMesh.init` directly.
enum SharedMeshes {
    static func section(_ id: String) throws -> BraidSilkSection {
        let recipe = try #require(BraidMethodCatalog.recipes.first { $0.id == id })
        return try #require(BraidSilkLibrary.section(for: recipe), "no shape for \(id)")
    }

    static func mesh(_ id: String) throws -> BraidSilkMesh {
        let section = try section(id)
        return store.mesh(for: section)
    }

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
}
