import RealityKit
import SwiftUI
import Testing
import UIKit
@testable import Kumihimo

/// Task 122: the solid's `ARView` goes when its screen does, **and while another screen is
/// over it** (Task 120).
@MainActor
struct BraidSolidHolderTests {
    /// **Even while something goes on holding the view SwiftUI was handed**, as iOS does
    /// once the accessibility tree has been read. An `ARView` left over takes the turn to
    /// draw of the next one made, which then shows nothing.
    @Test func theSolidGoesWithItsScreenThoughItsHolderIsHeld() async throws {
        let window = UIWindow(frame: CGRect(x: 0, y: 0, width: 400, height: 300))
        let screen = UIHostingController(
            rootView: AnyView(try Self.preview(controller: BraidViewerController()))
        )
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

    /// **A picture is in the solid's place while another screen is over it**, and the solid is
    /// there again after: two at once, and the next screen's would show nothing.
    @Test func aPictureIsInItsPlaceWhileAnotherScreenIsOverIt() async throws {
        let controller = BraidViewerController()
        let window = UIWindow(frame: CGRect(x: 0, y: 0, width: 400, height: 300))
        let screen = UIHostingController(rootView: try Self.preview(controller: controller))
        window.rootViewController = screen
        window.isHidden = false
        defer { window.isHidden = true }
        window.layoutIfNeeded()
        let holder = try #require(Self.holder(in: window))
        #expect(holder.solid != nil)
        #expect(holder.still == nil)

        screen.rootView = try Self.preview(controller: controller, isDrawn: false)
        // SwiftUI may update it a turn of the run loop or more later.
        for _ in 0..<100 where holder.solid != nil {
            try await Task.sleep(for: .milliseconds(50))
        }
        #expect(holder.solid == nil)
        #expect(holder.still?.image === controller.still)
        #expect(controller.still != nil)

        screen.rootView = try Self.preview(controller: controller)
        for _ in 0..<100 where holder.solid == nil {
            try await Task.sleep(for: .milliseconds(50))
        }
        #expect(holder.solid != nil)
        // At the latest after the two seconds it is waited for.
        for _ in 0..<100 where holder.still != nil {
            try await Task.sleep(for: .milliseconds(50))
        }
        #expect(holder.still == nil)
        #expect(controller.still == nil)
    }

    private static func preview(
        controller: BraidViewerController, isDrawn: Bool = true
    ) throws -> BraidSolidPreview {
        BraidSolidPreview(
            recipe: try #require(BraidMethodCatalog.recipe(for: .maruYotsu4)),
            assignments: (1...4).map {
                ThreadAssignment(position: $0, colorID: ThreadColorCatalog.defaultColor.id)
            },
            controller: controller, isDrawn: isDrawn
        )
    }

    private static func holder(in view: UIView) -> BraidSolidHolder? {
        (view as? BraidSolidHolder) ?? view.subviews.lazy.compactMap(holder(in:)).first
    }
}
