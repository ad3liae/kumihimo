import RealityKit
import SwiftUI
import Testing
import UIKit
@testable import Kumihimo

/// Task 122: the solid's `ARView` goes when its screen does.
@MainActor
struct BraidSolidHolderTests {
    /// **Even while something goes on holding the view SwiftUI was handed**, as iOS does
    /// once the accessibility tree has been read. An `ARView` left over takes the turn to
    /// draw of the next one made, which then shows nothing.
    @Test func theSolidGoesWithItsScreenThoughItsHolderIsHeld() async throws {
        let recipe = try #require(BraidMethodCatalog.recipe(for: .maruYotsu4))
        let assignments = (1...4).map {
            ThreadAssignment(position: $0, colorID: ThreadColorCatalog.defaultColor.id)
        }
        let window = UIWindow(frame: CGRect(x: 0, y: 0, width: 400, height: 300))
        let screen = UIHostingController(rootView: AnyView(
            BraidSolidPreview(
                recipe: recipe, assignments: assignments, controller: BraidViewerController()
            )
        ))
        window.rootViewController = screen
        window.isHidden = false
        defer { window.isHidden = true }
        window.layoutIfNeeded()

        let held = try #require(Self.holder(in: window))
        weak let solid = held.solid
        #expect(solid != nil)

        screen.rootView = AnyView(Color.clear)
        window.layoutIfNeeded()
        // UIKit may let go of it a turn of the run loop or more later.
        for _ in 0..<100 where solid != nil {
            try await Task.sleep(for: .milliseconds(50))
        }
        #expect(solid == nil)
        #expect(held.solid == nil)
    }

    private static func holder(in view: UIView) -> BraidSolidHolder? {
        (view as? BraidSolidHolder) ?? view.subviews.lazy.compactMap(holder(in:)).first
    }
}
