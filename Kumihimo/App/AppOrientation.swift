import UIKit

/// **An iPhone is held upright everywhere but at the stand** (Task 006; Task 108). An iPad
/// turns every way, as the Info.plist says.
///
/// UIKit, because SwiftUI has no way to say which ways up one screen may be.
final class AppOrientation: NSObject, UIApplicationDelegate {
    /// Whether an iPhone may be turned on its side now.
    @MainActor private static var allowsAnIPhoneOnItsSide = false

    func application(
        _ application: UIApplication, supportedInterfaceOrientationsFor window: UIWindow?
    ) -> UIInterfaceOrientationMask {
        if UIDevice.current.userInterfaceIdiom == .pad { return .all }
        return Self.allowsAnIPhoneOnItsSide ? .allButUpsideDown : .portrait
    }

    /// Asks every window again, so that an iPhone already on its side turns at once, and
    /// one left on its side turns back.
    @MainActor
    static func allowAnIPhoneOnItsSide(_ allows: Bool) {
        allowsAnIPhoneOnItsSide = allows
        for case let scene as UIWindowScene in UIApplication.shared.connectedScenes {
            for window in scene.windows {
                var controller = window.rootViewController
                while let current = controller {
                    current.setNeedsUpdateOfSupportedInterfaceOrientations()
                    controller = current.presentedViewController
                }
            }
        }
    }
}
