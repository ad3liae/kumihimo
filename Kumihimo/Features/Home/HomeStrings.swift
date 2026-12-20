import Foundation

/// **The words themselves are in `Resources/Localizable.xcstrings`**, in Japanese and in
/// English (Task 118), here and in every other `*Strings`.
enum HomeStrings {
    static let title = String(localized: "home.title")
    static let createTitle = String(localized: "home.create.title")
    static let createSubtitle = String(localized: "home.create.subtitle")
    static let savedProjectsHeader = String(localized: "home.savedProjects")
    static let emptyTitle = String(localized: "home.empty.title")
    static let emptyMessage = String(localized: "home.empty.message")
    static let delete = String(localized: "home.delete")
    static let cancel = String(localized: "common.cancel")
    static let deleteErrorTitle = String(localized: "home.deleteError.title")
    static let loadErrorTitle = String(localized: "home.loadError.title")
    static let loadErrorMessage = String(localized: "home.loadError.message")
    static let retry = String(localized: "common.retry")
    static let loading = String(localized: "common.loading")
    static let dismiss = String(localized: "common.close")

    static func threadCount(_ count: Int) -> String {
        String(localized: "home.threadCount \(count)")
    }

    static func deleteConfirmationTitle(projectName: String) -> String {
        String(localized: "home.deleteConfirmation.title \(projectName)")
    }

    /// The line under a project's name: braid, stand, threads.
    static func projectSummary(
        braidTypeName: String,
        standName: String,
        threadCount: Int
    ) -> String {
        String(localized: "home.project.summary \(braidTypeName) \(standName) \(Self.threadCount(threadCount))")
    }

    static func projectAccessibilityLabel(
        name: String,
        braidTypeName: String,
        standName: String,
        threadCount: Int,
        updatedAt: String
    ) -> String {
        String(
            localized: "home.project.accessibilityLabel \(name) \(braidTypeName) \(standName) \(threadCount) \(updatedAt)"
        )
    }

    static let openProjectHint = String(localized: "home.openProject.hint")
}
