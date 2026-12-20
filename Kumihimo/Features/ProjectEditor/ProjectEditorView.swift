import SwiftUI

struct ProjectEditorView: View {
    @Bindable var store: ProjectEditorStore

    @Environment(\.horizontalSizeClass) private var horizontalSizeClass
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    var body: some View {
        Group {
            if store.isLoading {
                ProgressView(ProjectEditorStrings.loading)
            } else if store.hasLoadError {
                ContentUnavailableView {
                    Label(ProjectEditorStrings.loadErrorTitle, systemImage: "exclamationmark.triangle")
                } description: {
                    Text(ProjectEditorStrings.loadErrorMessage)
                } actions: {
                    Button(ProjectEditorStrings.retry, action: store.load)
                        .buttonStyle(.borderedProminent)
                }
            } else {
                editorContent
            }
        }
        .navigationTitle(store.navigationTitle)
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            if store.choosesStandAndThreadCount {
                StandAndThreadCountToolbar(store: store)
            }
            saveToolbar
        }
        // **Here, not at the card** (Task 120): turning an iPad changes the columns and makes
        // the cards again, and what was opened from one stays open.
        .navigationDestination(item: $store.openedProject) { opened in
            ProjectEditorView(store: opened)
        }
        .sheet(item: $store.nameSheetPurpose, onDismiss: store.nameSheetHasGone) { purpose in
            ProjectNameSheet(
                title: purpose == .newProject
                    ? ProjectEditorStrings.saveNewTitle
                    : ProjectEditorStrings.saveAsTitle,
                note: store.braidsOnceSaved ? BraidingStrings.saveFirstNote : nil,
                name: $store.proposedName,
                showsSaveError: $store.showsSaveError,
                isSaving: store.isSaving,
                cancel: store.dismissNameSheet,
                save: store.submitNameSheet,
                retry: store.retrySave
            )
        }
        .sheet(isPresented: colorSheetBinding) {
            if let position = store.selectedThreadPosition {
                ThreadColorSelectionView(
                    position: position,
                    selectedColorID: store.draft.threadAssignments.first {
                        $0.position == position
                    }?.colorID,
                    selectColor: store.selectColor,
                    close: { store.selectedThreadPosition = nil }
                )
            }
        }
        .fullScreenCover(item: $store.braiding, onDismiss: store.braidingHasGone) { session in
            BraidingView(session: session, close: { store.braiding = nil })
        }
        .alert(BraidingStrings.saveFirstTitle, isPresented: $store.showsSaveBeforeBraiding) {
            Button(BraidingStrings.overwriteAndBegin, action: store.overwriteAndBraid)
            Button(BraidingStrings.saveAsAndBegin, action: store.saveAsAndBraid)
            Button(BraidingStrings.cancel, role: .cancel) {}
        } message: {
            Text(BraidingStrings.saveFirstMessage)
        }
        .alert(BraidingStrings.keepErrorTitle, isPresented: $store.showsKeepError) {
            Button(ProjectEditorStrings.dismiss, role: .cancel) {}
            Button(ProjectEditorStrings.retry, action: store.keepBraidingAgain)
        } message: {
            Text(BraidingStrings.keepErrorMessage)
        }
        .alert(
            ProjectEditorStrings.reduceThreadCountTitle,
            isPresented: $store.showsThreadCountReductionConfirmation
        ) {
            Button(ProjectEditorStrings.cancel, role: .cancel) {
                store.cancelThreadCountReduction()
            }
            Button(ProjectEditorStrings.reduce, role: .destructive) {
                store.confirmThreadCountReduction()
            }
        } message: {
            Text(ProjectEditorStrings.reduceThreadCountMessage)
        }
        .alert(ProjectEditorStrings.saveErrorTitle, isPresented: overwriteSaveErrorBinding) {
            Button(ProjectEditorStrings.dismiss, role: .cancel) {}
            Button(ProjectEditorStrings.retry, action: store.retrySave)
        } message: {
            Text(ProjectEditorStrings.saveErrorMessage)
        }
    }

    private var editorContent: some View {
        GeometryReader { geometry in
            let layout = ProjectEditorLayoutCalculator.layout(
                width: geometry.size.width,
                hasRegularHorizontalSizeClass: horizontalSizeClass == .regular,
                dynamicTypeSize: dynamicTypeSize
            )

            Group {
                if let preset = store.selectedBraidPreset {
                    BraidEditorContent(store: store, preset: preset, layout: layout)
                } else {
                    // No braid yet, or one the app does not handle: the stand and the
                    // thread count are still to be chosen, and every braid of them shown.
                    switch layout {
                    case .singleColumn:
                        singleColumnContent
                    case .twoColumn:
                        twoColumnContent
                    }
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
    }

    private var singleColumnContent: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 28) {
                colorPlacementSection
                noBraidCard
                simulationSection
            }
            .padding()
            .clearsHighlight(of: store)
        }
    }

    private var twoColumnContent: some View {
        HStack(alignment: .top, spacing: 24) {
            ScrollView {
                VStack(alignment: .leading, spacing: 28) {
                    colorPlacementSection
                }
                .padding(.vertical)
                .clearsHighlight(of: store)
            }
            .editorsLeftColumn()

            Divider()

            ScrollView {
                VStack(alignment: .leading, spacing: 28) {
                    noBraidCard
                    simulationSection
                }
                .padding(.vertical)
                .clearsHighlight(of: store)
            }
            .frame(minWidth: 420, maxWidth: .infinity, maxHeight: .infinity)
        }
        .padding(.horizontal, 24)
        .frame(maxWidth: 1_220, maxHeight: .infinity)
    }

    private var colorPlacementSection: some View {
        section(ProjectEditorStrings.colorPlacementSection) {
            StandAndColors(store: store)
        }
    }

    /// Choosing no braid: **above the results' heading**, not in the section
    /// (Task 058 追補1).
    @ViewBuilder
    private var noBraidCard: some View {
        if let braid = store.draft.unhandledBraid {
            UnhandledBraidCard(name: braid.name)
        }
        NoBraidCard(
            isSelected: store.draft.hasNoBraid,
            select: { store.selectBraidPreset(nil) }
        )
    }

    private var simulationSection: some View {
        section(ProjectEditorStrings.simulationSection) {
            ProjectBraidResults(store: store)
        }
    }

    /// **「保存」 is always in sight** (the specification): from iOS 27 a bar with no room
    /// for everything puts some of it into 「…」, and it took what is last.
    @ToolbarContentBuilder
    private var saveToolbar: some ToolbarContent {
        if store.showsSaveToolbar {
            if #available(iOS 27, *) {
                saveItem.visibilityPriority(.high)
            } else {
                saveItem
            }
        }
    }

    private var saveItem: some ToolbarContent {
        ToolbarItem(placement: .topBarTrailing) {
            if store.isExistingProject {
                Menu {
                    Button(ProjectEditorStrings.overwrite, action: store.overwrite)
                        .disabled(!store.canOverwrite)
                    Button(ProjectEditorStrings.saveAs, action: store.presentDuplicateSaveSheet)
                        .disabled(!store.canSave)
                } label: {
                    Text(ProjectEditorStrings.save)
                }
                .disabled(store.isSaving)
            } else {
                Button(ProjectEditorStrings.save, action: store.presentNewSaveSheet)
                    .disabled(!store.canSave)
            }
        }
    }

    private func section<Content: View>(
        _ title: String,
        @ViewBuilder content: () -> Content
    ) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title)
                .font(.title3.bold())
                .accessibilityAddTraits(.isHeader)
            content()
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }

    private var colorSheetBinding: Binding<Bool> {
        Binding(
            get: { store.selectedThreadPosition != nil },
            set: { isPresented in
                if !isPresented { store.selectedThreadPosition = nil }
            }
        )
    }

    private var overwriteSaveErrorBinding: Binding<Bool> {
        Binding(
            get: { store.nameSheetPurpose == nil && store.showsSaveError },
            set: { isPresented in
                if !isPresented { store.showsSaveError = false }
            }
        )
    }
}
