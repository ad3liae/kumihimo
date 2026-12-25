#if DEBUG
import SwiftData
import SwiftUI

@MainActor
enum ProjectEditorPreviewData {
    static let newEditorLaunchArgument = "--ui-testing-new-editor"
    static let colorfulEditorLaunchArgument = "--ui-testing-colorful-editor"
    static let selectedCalculatingEditorLaunchArgument = "--ui-testing-selected-calculating-editor"
    static let selectedFailedEditorLaunchArgument = "--ui-testing-selected-failed-editor"
    static let unhandledBraidEditorLaunchArgument = "--ui-testing-unhandled-braid-editor"
    static let darkModeLaunchArgument = "--ui-testing-dark-mode"

    /// A braid and a colouring a launch argument opens the solid on.
    struct SurfaceFixture {
        let recipe: BraidRecipe
        let assignments: [ThreadAssignment]
    }

    static func surfaceFixture(in arguments: [String]) -> SurfaceFixture? {
        let maru = BraidMethodCatalog.maruGenji16Recipe
        let hira = BraidMethodCatalog.hiraGenji16Recipe
        let fixtures = [
            "--ui-testing-surface-fixture-1": SurfaceFixture(recipe: maru, assignments: maruGenjiSurfaceFixture1),
            "--ui-testing-surface-fixture-2": SurfaceFixture(recipe: maru, assignments: maruGenjiSurfaceFixture2),
            "--ui-testing-surface-fixture-3": SurfaceFixture(recipe: maru, assignments: maruGenjiSurfaceFixture3),
            "--ui-testing-maru-surface-plain": SurfaceFixture(recipe: maru, assignments: surfacePlain),
            "--ui-testing-hira-surface-fixture-a": SurfaceFixture(recipe: hira, assignments: hiraGenjiSurfaceFixtureA),
            "--ui-testing-hira-surface-fixture-b": SurfaceFixture(recipe: hira, assignments: hiraGenjiSurfaceFixtureB),
            "--ui-testing-hira-surface-fixture-c": SurfaceFixture(recipe: hira, assignments: hiraGenjiSurfaceFixtureC),
            "--ui-testing-hira-surface-arrow-feather": SurfaceFixture(
                recipe: hira, assignments: hiraGenjiSurfaceArrowFeather
            ),
            "--ui-testing-hira-surface-ladder": SurfaceFixture(recipe: hira, assignments: hiraGenjiSurfaceLadder),
            "--ui-testing-hira-surface-plain": SurfaceFixture(recipe: hira, assignments: surfacePlain),
        ]
        return arguments.lazy.compactMap { fixtures[$0] }.first
    }

    /// Twelve colours told apart, written out rather than read off the catalogue,
    /// so that which threads share a colour does not move when the catalogue does.
    /// They are the twelve provisional colours as the 30 read them (Task 065),
    /// but for the last, natural: the 30 read it as the default, 501, which
    /// white already is, so it is its nearest, 529, to keep the twelve apart.
    static var colorfulAssignments: [ThreadAssignment] {
        let colours = [
            "amerry-f-508", "amerry-f-506", "amerry-f-503", "amerry-f-518",
            "amerry-f-512", "amerry-f-513", "amerry-f-511", "amerry-f-505",
            "amerry-f-519", "amerry-f-524", "amerry-f-501", "amerry-f-529",
        ]
        return (1...16).map { position in
            ThreadAssignment(
                position: position,
                colorID: ThreadColorID(rawValue: colours[(position - 1) % colours.count])
            )
        }
    }

    static var maruGenjiSurfaceFixture1: [ThreadAssignment] {
        fixtureAssignments([
            "amerry-f-513", "amerry-f-505", "amerry-f-505", "amerry-f-513",
            "amerry-f-513", "amerry-f-505", "amerry-f-505", "amerry-f-513",
            "amerry-f-513", "amerry-f-505", "amerry-f-505", "amerry-f-513",
            "amerry-f-513", "amerry-f-505", "amerry-f-505", "amerry-f-513",
        ])
    }

    static var maruGenjiSurfaceFixture2: [ThreadAssignment] {
        fixtureAssignments([
            "amerry-f-513", "amerry-f-513",
            "amerry-f-505", "amerry-f-505", "amerry-f-505", "amerry-f-505",
            "amerry-f-513", "amerry-f-513", "amerry-f-513", "amerry-f-513",
            "amerry-f-505", "amerry-f-505", "amerry-f-505", "amerry-f-505",
            "amerry-f-513", "amerry-f-513",
        ])
    }

    static var maruGenjiSurfaceFixture3: [ThreadAssignment] {
        fixtureAssignments([
            "amerry-f-513", "amerry-f-513", "amerry-f-513", "amerry-f-513",
            "amerry-f-505", "amerry-f-505", "amerry-f-505", "amerry-f-505",
            "amerry-f-513", "amerry-f-513", "amerry-f-513", "amerry-f-513",
            "amerry-f-505", "amerry-f-505", "amerry-f-505", "amerry-f-505",
        ])
    }

    /// Every thread one colour, to read the shape alone.
    static var surfacePlain: [ThreadAssignment] {
        (1...16).map { ThreadAssignment(position: $0, colorID: ThreadColorID(rawValue: "amerry-f-513")) }
    }

    static var hiraGenjiSurfaceFixtureA: [ThreadAssignment] {
        let inner = Set([15, 16, 1, 2, 10, 9, 8, 7])
        return (1...16).map { position in
            let colorID: String
            if inner.contains(position) {
                colorID = position.isMultiple(of: 2) ? "amerry-f-513" : "amerry-f-512"
            } else {
                colorID = position.isMultiple(of: 2) ? "amerry-f-501" : "amerry-f-524"
            }
            return ThreadAssignment(position: position, colorID: ThreadColorID(rawValue: colorID))
        }
    }

    static var hiraGenjiSurfaceFixtureB: [ThreadAssignment] {
        let center = Set([4, 5, 13, 12])
        return (1...16).map { position in
            ThreadAssignment(
                position: position,
                colorID: ThreadColorID(rawValue: center.contains(position) ? "amerry-f-513" : "amerry-f-505")
            )
        }
    }

    static var hiraGenjiSurfaceFixtureC: [ThreadAssignment] {
        let far = Set([3, 4, 14, 13])
        let near = Set([5, 6, 12, 11])
        return (1...16).map { position in
            let colorID = far.contains(position)
                ? "amerry-f-513" : near.contains(position) ? "amerry-f-505" : "amerry-f-501"
            return ThreadAssignment(position: position, colorID: ThreadColorID(rawValue: colorID))
        }
    }

    /// Book A p97's arrow-feather sample: the middle two threads of each side one
    /// colour, the far and near two another, and everything worked lengthwise
    /// plain. Its caption says the **edging** comes out in arrow-feather, so the
    /// body has to stay plain — a controlled experiment the drawn braid can be
    /// held against, not only the pattern data.
    static var hiraGenjiSurfaceArrowFeather: [ThreadAssignment] {
        var colours = [Int: String]()
        for position in HiraGenjiBoardState.initial.north + HiraGenjiBoardState.initial.south {
            colours[position] = "amerry-f-501"
        }
        for side in [HiraGenjiBoardState.initial.east, HiraGenjiBoardState.initial.west] {
            colours[side[0]] = "amerry-f-519"
            colours[side[3]] = "amerry-f-519"
            colours[side[1]] = "amerry-f-503"
            colours[side[2]] = "amerry-f-503"
        }
        return (1...16).map {
            ThreadAssignment(position: $0, colorID: ThreadColorID(rawValue: colours[$0] ?? "amerry-f-501"))
        }
    }

    /// Book A p97's second sample, as a controlled experiment on the threads
    /// worked along the braid.
    ///
    /// Its caption: colour the far group and the near group differently and the
    /// braid comes out with a ladder pattern whose colours reverse between the
    /// two faces. Far and near are faces 1 and 3 of the stand, which is where
    /// the lengthwise threads are worked, so the ladder is a statement about
    /// their path and nothing else.
    ///
    /// The threads carried across are given a third colour here, which the book's
    /// own sample does not do — it uses one of the two. A third colour makes the
    /// experiment answer only the question asked: any colour reaching the middle
    /// of a face has to have come from a lengthwise thread.
    static var hiraGenjiSurfaceLadder: [ThreadAssignment] {
        var colours = [Int: String]()
        for position in HiraGenjiBoardState.initial.north { colours[position] = "amerry-f-519" }
        for position in HiraGenjiBoardState.initial.south { colours[position] = "amerry-f-503" }
        for position in HiraGenjiBoardState.initial.east + HiraGenjiBoardState.initial.west {
            colours[position] = "amerry-f-501"
        }
        return (1...16).map {
            ThreadAssignment(position: $0, colorID: ThreadColorID(rawValue: colours[$0] ?? "amerry-f-501"))
        }
    }

    static var undecidedProject: KumihimoProject {
        KumihimoProject(
            name: "春の配色案",
            threadCount: 8,
            threadAssignments: (1...8).map {
                ThreadAssignment(
                    position: $0,
                    colorID: $0.isMultiple(of: 2)
                        ? ThreadColorID(rawValue: "amerry-f-512")
                        : ThreadColorID(rawValue: "amerry-f-501")
                )
            }
        )
    }

    static var selectedProject: KumihimoProject {
        KumihimoProject(
            name: "丸源氏・青と白",
            braidTypeName: BraidPresetCatalog.maruGenji.savedName,
            selectedBraidRecipeID: BraidPresetID.maruGenji16.rawValue,
            threadCount: 16,
            threadAssignments: colorfulAssignments
        )
    }

    /// Saved with a braid this app does not have (十二金剛組 S until Task 130 brought it back).
    static var unhandledBraidProject: KumihimoProject {
        KumihimoProject(
            name: "もう無い組みの試し組み",
            braidTypeName: "もう無い組み",
            selectedBraidRecipeID: "no-such-braid-12",
            threadCount: 12,
            threadAssignments: Array(colorfulAssignments.prefix(12))
        )
    }

    static var longNameProject: KumihimoProject {
        KumihimoProject(
            name: "祖母への贈り物にする若草色と生成り色のとても長い作品名",
            threadCount: 16,
            threadAssignments: colorfulAssignments
        )
    }

    private static func fixtureAssignments(_ colorIDs: [String]) -> [ThreadAssignment] {
        colorIDs.enumerated().map { index, colorID in
            ThreadAssignment(
                position: index + 1,
                colorID: ThreadColorID(rawValue: colorID)
            )
        }
    }
}

@MainActor
struct ProjectEditorPreview: View {
    private let store: ProjectEditorStore?

    init(
        project: KumihimoProject? = nil,
        simulationState: ProjectEditorStore.SimulationResultsState = .available,
        showsNameSheet: Bool = false
    ) {
        let configuration = ModelConfiguration(isStoredInMemoryOnly: true)
        guard let container = try? ModelContainer(
            for: KumihimoProject.self,
            configurations: configuration
        ) else {
            store = nil
            return
        }

        if let project {
            container.mainContext.insert(project)
        }
        let previewStore = ProjectEditorStore(
            persistence: ProjectEditorPersistenceService(context: container.mainContext),
            projectID: project?.id,
            simulationResultsState: simulationState
        )
        if showsNameSheet {
            previewStore.presentNewSaveSheet()
        }
        store = previewStore
    }

    var body: some View {
        NavigationStack {
            if let store {
                ProjectEditorView(store: store)
            } else {
                ContentUnavailableView(
                    ProjectEditorStrings.loadErrorTitle,
                    systemImage: "exclamationmark.triangle"
                )
            }
        }
    }
}

#Preview("4本・互換プリセットなし・最大文字・ライト") {
    ProjectEditorPreview()
        .preferredColorScheme(.light)
        .environment(\.dynamicTypeSize, .accessibility5)
}

#Preview("16本・多色・ダーク") {
    ProjectEditorPreview(project: ProjectEditorPreviewData.longNameProject)
        .preferredColorScheme(.dark)
}

#Preview("組み方未選択の既存作品") {
    ProjectEditorPreview(project: ProjectEditorPreviewData.undecidedProject)
}

#Preview("組み方選択済み・最大文字") {
    ProjectEditorPreview(project: ProjectEditorPreviewData.selectedProject)
        .environment(\.dynamicTypeSize, .accessibility5)
}

#Preview("保存名入力シート") {
    ProjectEditorPreview(showsNameSheet: true)
}

#Preview("選択済み・シミュレーション計算中・最大文字") {
    ProjectEditorPreview(
        project: ProjectEditorPreviewData.selectedProject,
        simulationState: .calculating
    )
    .environment(\.dynamicTypeSize, .accessibility5)
}

#Preview("選択済み・シミュレーション失敗・最大文字") {
    ProjectEditorPreview(
        project: ProjectEditorPreviewData.selectedProject,
        simulationState: .failed
    )
    .environment(\.dynamicTypeSize, .accessibility5)
}

#Preview("丸源氏 Fixture 2・長手方向の色分け") {
    BraidComparisonSolid(
        recipe: BraidMethodCatalog.maruGenji16Recipe,
        assignments: ProjectEditorPreviewData.maruGenjiSurfaceFixture2
    )
}

#Preview("平源氏 Fixture C・表裏反転する梯子状模様") {
    BraidComparisonSolid(
        recipe: BraidMethodCatalog.hiraGenji16Recipe,
        assignments: ProjectEditorPreviewData.hiraGenjiSurfaceFixtureC
    )
}
#endif
