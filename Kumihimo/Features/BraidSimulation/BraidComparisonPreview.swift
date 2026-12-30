#if DEBUG
import Combine
import RealityKit
import SwiftUI
import os

/// A braid as the app draws it, opened straight from a launch argument at a chosen
/// colouring and turn — **so that a comparison can be drawn again by anyone,
/// before and after a change** (Task 045).
///
/// **Debug builds only, and no control of its own.** It shows the same solid and
/// the same card the editor shows; all it adds is where the braid starts turned.
/// The launch arguments keep their first names, from when only the eight-thread
/// braids were compared; `Scripts/task045/render.sh` reads them.
///
///     --ui-testing-yatsu-kongo-solid   the solid, full screen
///     --ui-testing-yatsu-kongo-card    the card, as the results list lays it out
///     --yatsu-kongo-recipe=s|z|gaeshi|yotsu|maru|hira|kaku|edo|yatsuse|kara|kawari|kusari|tsukushi|
///                          genji|hirakara|ayasugi|kongo12-s|kongo12-z|kongo12-gaeshi|kongo16-s|kongo16-z|
///                          kongo16-gaeshi|nejiri-z|nejiri-s|naiki|kara16-maru|kara16-hira
///                                      which braid (default s)
///     --yatsu-kongo-colouring=plain|book|each|fixture1|fixture2|fixture3|weft|arrow|ladder
///                                      one colour (the default), the recipe's own,
///                                      every thread told apart, and — sixteen
///                                      threads only — the editor's fixtures: 丸源氏
///                                      1 to 3, 平源氏's weft, arrow feather and
///                                      ladder. Or colour numbers from place 1 on,
///                                      505,528,…: a photograph's, to put beside it
///     --yatsu-kongo-zoom=<factor>      zoomed in, as a pinch would (clamped)
///     --yatsu-kongo-roll=<degrees>     turned about the braid's own axis
///     --braid-frames                   turns the solid on and on and logs how long
///                                      the frames take (`BraidFrameMeter`)
@MainActor
enum BraidComparisonPreviewData {
    static let solidLaunchArgument = "--ui-testing-yatsu-kongo-solid"
    static let cardLaunchArgument = "--ui-testing-yatsu-kongo-card"
    static let framesLaunchArgument = "--braid-frames"

    static var recipe: BraidRecipe {
        switch value(of: "--yatsu-kongo-recipe") {
        case "z": BraidMethodCatalog.yatsuKongoZ8Recipe
        case "gaeshi": BraidMethodCatalog.yatsuKongoGaeshi8Recipe
        case "yotsu": BraidMethodCatalog.maruYotsu4Recipe
        case "maru": BraidMethodCatalog.maruGenji16Recipe
        case "hira": BraidMethodCatalog.hiraGenji16Recipe
        case "kaku": BraidMethodCatalog.kakuYatsu8Recipe
        case "edo": BraidMethodCatalog.edoYatsu8Recipe
        case "yatsuse": BraidMethodCatalog.yatsuse8Recipe
        case "kara": BraidMethodCatalog.karaYatsu8Recipe
        case "kawari": BraidMethodCatalog.kawariKaraYatsu8Recipe
        case "kusari": BraidMethodCatalog.kusariTsunagi8Recipe
        case "tsukushi": BraidMethodCatalog.yatsuTsukushi8Recipe
        case "genji": BraidMethodCatalog.edoGenji12Recipe
        case "hirakara": BraidMethodCatalog.juniHirakara12Recipe
        case "ayasugi": BraidMethodCatalog.ayasugi12Recipe
        case "kongo12-s": BraidMethodCatalog.juniKongoS12Recipe
        case "kongo12-z": BraidMethodCatalog.juniKongoZ12Recipe
        case "kongo12-gaeshi": BraidMethodCatalog.juniKongoGaeshi12Recipe
        case "kongo16-s": BraidMethodCatalog.jurokuKongoS16Recipe
        case "kongo16-z": BraidMethodCatalog.jurokuKongoZ16Recipe
        case "kongo16-gaeshi": BraidMethodCatalog.jurokuKongoGaeshi16Recipe
        case "nejiri-z": BraidMethodCatalog.jurokuKongoNejiriZ16Recipe
        case "nejiri-s": BraidMethodCatalog.jurokuKongoNejiriS16Recipe
        case "naiki": BraidMethodCatalog.naiki16Recipe
        case "kara16-maru": BraidMethodCatalog.marukara16Recipe
        case "kara16-hira": BraidMethodCatalog.hirakara16Recipe
        default: BraidMethodCatalog.yatsuKongoS8Recipe
        }
    }

    static var assignments: [ThreadAssignment] {
        let recipe = recipe
        let named: [ThreadAssignment]? = switch value(of: "--yatsu-kongo-colouring") {
        case "book": recipe.colouring
        case "each": ProjectEditorPreviewData.colorfulAssignments
        case "fixture1": ProjectEditorPreviewData.maruGenjiSurfaceFixture1
        case "fixture2": ProjectEditorPreviewData.maruGenjiSurfaceFixture2
        case "fixture3": ProjectEditorPreviewData.maruGenjiSurfaceFixture3
        case "weft": ProjectEditorPreviewData.hiraGenjiSurfaceFixtureC
        case "arrow": ProjectEditorPreviewData.hiraGenjiSurfaceArrowFeather
        case "ladder": ProjectEditorPreviewData.hiraGenjiSurfaceLadder
        case let numbers?: numbers.split(separator: ",").enumerated().compactMap { index, number in
            ThreadColorCatalog.colors.first { $0.code == number }
                .map { ThreadAssignment(position: index + 1, colorID: $0.id) }
        }
        case nil: nil
        }
        return (1...recipe.colouring.count).map { position in
            named?.first { $0.position == position }
                ?? ThreadAssignment(position: position, colorID: ThreadColorCatalog.defaultColor.id)
        }
    }

    static var zoom: Float {
        value(of: "--yatsu-kongo-zoom").flatMap(Float.init) ?? 1
    }

    static var rollDegrees: Float {
        value(of: "--yatsu-kongo-roll").flatMap(Float.init) ?? 0
    }

    static var metersFrames: Bool {
        CommandLine.arguments.contains(framesLaunchArgument)
    }

    private static func value(of key: String) -> String? {
        CommandLine.arguments
            .first { $0.hasPrefix(key + "=") }
            .map { String($0.dropFirst(key.count + 1)) }
    }
}

struct BraidComparisonSolid: View {
    let recipe: BraidRecipe
    let assignments: [ThreadAssignment]
    @StateObject private var controller: BraidViewerController

    init(
        recipe: BraidRecipe, assignments: [ThreadAssignment],
        rollDegrees: Float = 0, zoom: Float = 1
    ) {
        self.recipe = recipe
        self.assignments = assignments
        _controller = StateObject(wrappedValue: {
            let controller = BraidViewerController()
            controller.rotate(horizontal: rollDegrees * .pi / 180)
            controller.zoom(by: zoom)
            return controller
        }())
    }

    var body: some View {
        NavigationStack {
            GeometryReader { geometry in
                ScrollView {
                    VStack(spacing: 16) {
                        BraidSolidPreview(
                            recipe: recipe, assignments: assignments, controller: controller
                        )
                        .frame(height: min(max(geometry.size.height * 0.58, 300), 560))
                        Text(
                            BraidPresetCatalog.preset(for: BraidPresetID(rawValue: recipe.id))?
                                .prototypeNotice ?? ""
                        )
                        .font(.footnote.weight(.semibold))
                        .multilineTextAlignment(.center)
                        .padding(.horizontal)
                    }
                }
            }
            .navigationTitle(recipe.name)
            .navigationBarTitleDisplayMode(.inline)
        }
    }
}

/// Turns a braid a little every frame, as a finger does, and logs every two seconds
/// how many frames were drawn and how long the longest took.
@MainActor
final class BraidFrameMeter {
    private static let logger = Logger(subsystem: "com.example.Kumihimo", category: "BraidFrames")
    private var subscription: (any Cancellable)?
    private var frames = [Double]()

    init(view: ARView, controller: BraidViewerController) {
        subscription = view.scene.subscribe(to: SceneEvents.Update.self) { [weak self] event in
            controller.rotate(horizontal: Float(event.deltaTime))
            self?.count(event.deltaTime)
        }
    }

    private func count(_ time: Double) {
        frames.append(time)
        let total = frames.reduce(0, +)
        guard total >= 2 else { return }
        let rate = Double(frames.count) / total, longest = (frames.max() ?? 0) * 1_000
        Self.logger.notice(
            "\(rate, format: .fixed(precision: 1)) frames a second, longest \(longest, format: .fixed(precision: 1)) ms"
        )
        frames = []
    }
}

struct BraidComparisonCard: View {
    var body: some View {
        BraidThumbnailView(
            recipe: BraidComparisonPreviewData.recipe,
            assignments: BraidComparisonPreviewData.assignments
        )
        .frame(height: 112)
        .padding()
    }
}
#endif
