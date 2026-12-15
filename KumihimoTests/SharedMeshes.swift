import Testing
@testable import Kumihimo

/// **The sections and surfaces the tests read, each made once a run** (Task 056;
/// the solved shapes since Task 098).
///
/// A section is read and checked against its header, and its surface built, the
/// first time something asks, and handed to everything after — by the app's own
/// stores (`BraidSilkLibrary`, `BraidSilkMeshes`), so a test also reads the very
/// surface the screens draw. **Handing a test a shared one does not change what it
/// checks**: they are values, and nothing about a colouring is in them.
///
/// **Not for a test whose question is the reading or the making itself.** Those
/// call `BraidSilkSectionFile` and `BraidSilkMesh.init` directly.
enum SharedMeshes {
    static func section(_ id: String) throws -> BraidSilkSection {
        let recipe = try #require(BraidMethodCatalog.recipes.first { $0.id == id })
        return try #require(BraidSilkLibrary.section(for: recipe), "no shape for \(id)")
    }

    static func mesh(_ id: String) throws -> BraidSilkMesh {
        BraidSilkMeshes.mesh(for: try section(id))
    }
}
