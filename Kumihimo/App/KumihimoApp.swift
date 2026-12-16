import SwiftUI

@main
struct KumihimoApp: App {
    @UIApplicationDelegateAdaptor(AppOrientation.self) private var orientation

    var body: some Scene {
        WindowGroup {
            Group {
#if DEBUG
                if CommandLine.arguments.contains(HomePreviewData.sampleLaunchArgument) {
                    HomePreview(projects: HomePreviewData.projects)
                } else if CommandLine.arguments.contains(HomePreviewData.emptyLaunchArgument) {
                    HomePreview(projects: [])
                } else if CommandLine.arguments.contains(ProjectEditorPreviewData.newEditorLaunchArgument) {
                    ProjectEditorPreview()
                } else if CommandLine.arguments.contains(ProjectEditorPreviewData.colorfulEditorLaunchArgument) {
                    ProjectEditorPreview(project: ProjectEditorPreviewData.longNameProject)
                } else if CommandLine.arguments.contains(
                    ProjectEditorPreviewData.selectedCalculatingEditorLaunchArgument
                ) {
                    ProjectEditorPreview(
                        project: ProjectEditorPreviewData.selectedProject,
                        simulationState: .calculating
                    )
                } else if CommandLine.arguments.contains(
                    ProjectEditorPreviewData.selectedFailedEditorLaunchArgument
                ) {
                    ProjectEditorPreview(
                        project: ProjectEditorPreviewData.selectedProject,
                        simulationState: .failed
                    )
                } else if CommandLine.arguments.contains(
                    ProjectEditorPreviewData.unhandledBraidEditorLaunchArgument
                ) {
                    ProjectEditorPreview(project: ProjectEditorPreviewData.unhandledBraidProject)
                } else if let fixture = ProjectEditorPreviewData.surfaceFixture(
                    in: CommandLine.arguments
                ) {
                    BraidComparisonSolid(recipe: fixture.recipe, assignments: fixture.assignments)
                } else if CommandLine.arguments.contains(
                    BraidComparisonPreviewData.solidLaunchArgument
                ) {
                    BraidComparisonSolid(
                        recipe: BraidComparisonPreviewData.recipe,
                        assignments: BraidComparisonPreviewData.assignments,
                        rollDegrees: BraidComparisonPreviewData.rollDegrees,
                        zoom: BraidComparisonPreviewData.zoom
                    )
                } else if CommandLine.arguments.contains(
                    BraidComparisonPreviewData.cardLaunchArgument
                ) {
                    BraidComparisonCard()
                } else if CommandLine.arguments.contains(
                    BraidComparisonPreviewData.detailLaunchArgument
                ) {
                    BraidComparisonDetail()
                } else {
                    AppRootView()
                }
#else
                AppRootView()
#endif
            }
#if DEBUG
            .preferredColorScheme(
                CommandLine.arguments.contains(ProjectEditorPreviewData.darkModeLaunchArgument)
                    ? .dark
                    : nil
            )
#endif
        }
    }
}
