import SwiftUI

enum ProjectEditorLayout: Equatable, Sendable {
    case singleColumn
    case twoColumn
}

extension View {
    /// The left of the two columns, **as wide as the stand with the colours used beside it
    /// takes** (Task 119), where that leaves the right one its least width: it comes first
    /// to the room there is. Until then it was the stand's width, 460 at the most.
    func editorsLeftColumn() -> some View {
        frame(minWidth: 360, idealWidth: 420, maxWidth: 640)
            .layoutPriority(1)
    }
}

enum ProjectEditorLayoutCalculator {
    static let minimumTwoColumnWidth: CGFloat = 900

    static func layout(
        width: CGFloat,
        hasRegularHorizontalSizeClass: Bool,
        dynamicTypeSize: DynamicTypeSize
    ) -> ProjectEditorLayout {
        guard
            width.isFinite,
            width >= minimumTwoColumnWidth,
            hasRegularHorizontalSizeClass,
            !dynamicTypeSize.isAccessibilitySize
        else {
            return .singleColumn
        }
        return .twoColumn
    }
}
