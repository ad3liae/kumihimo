import Foundation
import os

/// The solved sections the app carries, by the recipe they are the shape of.
///
/// **Read once, at the first braid drawn**, and the same for every colouring: a
/// section has no colours in it.
enum BraidSilkLibrary {
    /// `nil` when the app carries no shape for the recipe, or could not read it.
    static func section(for recipe: BraidRecipe) -> BraidSilkSection? {
        sections[recipe.id]
    }

    private static let sections: [String: BraidSilkSection] = {
        let logger = Logger(subsystem: "com.example.Kumihimo", category: "BraidSilkLibrary")
        var sections = [String: BraidSilkSection]()
        for recipe in BraidMethodCatalog.recipes {
            do {
                sections[recipe.id] = try BraidSilkSectionFile.read(id: recipe.id, from: .main)
            } catch {
                logger.error(
                    """
                    No shape for \(recipe.id, privacy: .public): \
                    \(String(describing: error), privacy: .public)
                    """
                )
            }
        }
        return sections
    }()
}
