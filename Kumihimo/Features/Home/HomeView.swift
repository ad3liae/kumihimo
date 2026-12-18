import SwiftData
import SwiftUI

struct HomeView: View {
    let store: HomeProjectStore
    let modelContext: ModelContext
    @State private var state = HomeViewState()

    var body: some View {
        NavigationStack {
            List {
                NavigationLink {
                    BraidChooserView(context: modelContext)
                } label: {
                    NewProjectRow()
                }
                .accessibilityIdentifier(HomeAccessibilityIdentifiers.createProject)

                if store.isLoading {
                    ProgressView(HomeStrings.loading)
                        .frame(maxWidth: .infinity)
                } else if store.hasLoadError {
                    ProjectLoadErrorView(retry: store.load)
                        .listRowBackground(Color.clear)
                } else if store.projects.isEmpty {
                    EmptyProjectsView()
                } else {
                    Section(HomeStrings.savedProjectsHeader) {
                        ForEach(store.projects) { project in
                            NavigationLink {
                                ProjectEditorContainerView(
                                    context: modelContext,
                                    projectID: project.id
                                )
                            } label: {
                                ProjectRow(project: project)
                            }
                            .accessibilityIdentifier(HomeAccessibilityIdentifiers.project(project.id))
                            // **No destructive role** (Task 117): with it the list takes the
                            // row out at the tap, before the alert is answered, and the app
                            // ends on fewer rows than there are projects.
                            .swipeActions(edge: .trailing, allowsFullSwipe: false) {
                                Button(HomeStrings.delete) {
                                    state.requestDeletion(of: project)
                                }
                                .tint(.red)
                            }
                        }
                    }
                }
            }
            .scrollContentBackground(.hidden)
            .frame(maxWidth: 760)
            .frame(maxWidth: .infinity)
            .background(Color(uiColor: .systemGroupedBackground).ignoresSafeArea())
            .navigationTitle(HomeStrings.title)
            .onAppear {
                store.load()
            }
            .alert(state.deleteConfirmationTitle, isPresented: deleteConfirmationBinding) {
                Button(HomeStrings.cancel, role: .cancel) {
                    state.cancelDeletion()
                }
                Button(HomeStrings.delete, role: .destructive) {
                    state.confirmDeletion(using: store)
                }
            }
            .alert(HomeStrings.deleteErrorTitle, isPresented: $state.showsDeletionError) {
                Button(HomeStrings.dismiss) {}
            }
        }
    }

    private var deleteConfirmationBinding: Binding<Bool> {
        Binding(
            get: { state.showsDeleteConfirmation },
            set: { isPresented in
                if !isPresented {
                    state.cancelDeletion()
                }
            }
        )
    }
}

#if DEBUG
#Preview("保存作品なし") {
    HomePreview(projects: [])
}

#Preview("保存作品3件・長い名前・サムネイルなし") {
    HomePreview(projects: HomePreviewData.projects)
}
#endif
