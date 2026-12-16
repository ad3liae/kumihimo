import SwiftUI

struct ProjectRow: View {
    let project: KumihimoProject

    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    var body: some View {
        // By the text size and not by what fits: a long name goes onto a second line
        // beside its picture, as the other rows are, and not under it.
        let layout = dynamicTypeSize.isAccessibilitySize
            ? AnyLayout(VStackLayout(alignment: .leading, spacing: 10))
            : AnyLayout(HStackLayout(alignment: .center, spacing: 12))
        layout {
            ProjectThumbnailView(project: project)
            projectDetails
        }
        .padding(.vertical, 4)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(accessibilityLabel)
        .accessibilityHint(HomeStrings.openProjectHint)
        .accessibilityAddTraits(.isButton)
    }

    private var projectDetails: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(project.name)
                .font(.headline)

            Text(Self.summary(of: project))
                .font(.subheadline)
                .foregroundStyle(.secondary)

            Text(project.updatedAt, format: .dateTime.year().month().day().hour().minute())
                .font(.caption)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private var accessibilityLabel: String {
        Self.accessibilityLabel(of: project)
    }

    static func summary(of project: KumihimoProject) -> String {
        HomeStrings.projectSummary(
            braidTypeName: project.braidDisplayName,
            standName: ProjectEditorStrings.standName(project.standKind),
            threadCount: project.threadCount
        )
    }

    static func accessibilityLabel(of project: KumihimoProject) -> String {
        HomeStrings.projectAccessibilityLabel(
            name: project.name,
            braidTypeName: project.braidDisplayName,
            standName: ProjectEditorStrings.standName(project.standKind),
            threadCount: project.threadCount,
            updatedAt: project.updatedAt.formatted(
                .dateTime.year().month().day().hour().minute()
            )
        )
    }
}
