import SwiftUI
import os

/// A braid on its card: the solid's own shape, seen from its front.
struct BraidThumbnailView: View {
    let recipe: BraidRecipe
    let assignments: [ThreadAssignment]

    @Environment(\.displayScale) private var displayScale
    @State private var image: CGImage?

    var body: some View {
        if let section = BraidSilkLibrary.section(for: recipe) {
            GeometryReader { geometry in
                let request = Request(
                    sectionID: section.id,
                    width: Int((geometry.size.width * displayScale).rounded()),
                    height: Int((geometry.size.height * displayScale).rounded()),
                    assignments: assignments
                )
                ZStack {
                    if let image {
                        // The last one stays until the next is drawn.
                        Image(decorative: image, scale: displayScale)
                    } else {
                        ProgressView()
                    }
                }
                .frame(width: geometry.size.width, height: geometry.size.height)
                .task(id: request) {
                    let drawn = await Self.draw(request, of: section)
                    if !Task.isCancelled { image = drawn }
                }
            }
            .background(.quaternary.opacity(0.35), in: RoundedRectangle(cornerRadius: 12))
            .clipShape(RoundedRectangle(cornerRadius: 12))
            .accessibilityHidden(true)
        } else {
            BraidNothingDrawsItView(text: ProjectEditorStrings.nothingDrawsThisBraid)
        }
    }

    private struct Request: Equatable {
        let sectionID: String
        let width: Int
        let height: Int
        let assignments: [ThreadAssignment]
    }

    /// Away from the main thread: a size the app carries no picture of is drawn here,
    /// which builds the braid's surface.
    private nonisolated static func draw(
        _ request: Request, of section: BraidSilkSection
    ) async -> CGImage? {
        await Task.detached(priority: .userInitiated) {
            guard
                let colours = try? BraidSilkColours.bySection(
                    of: section, assignments: request.assignments
                ).first,
                let picture = BraidSilkPictures.picture(
                    of: section, width: request.width, height: request.height
                )
            else { return nil }
            return picture.image(colours: colours)
        }.value
    }
}

/// The last picture shown of each braid, so that a change of colour only paints.
enum BraidSilkPictures {
    private final class Store: @unchecked Sendable {
        private let lock = NSLock()
        private var pictures = [String: BraidSilkPicture]()

        subscript(id: String) -> BraidSilkPicture? {
            get { lock.withLock { pictures[id] } }
            set { lock.withLock { pictures[id] = newValue } }
        }
    }

    private static let store = Store()

    static func picture(
        of section: BraidSilkSection, width: Int, height: Int
    ) -> BraidSilkPicture? {
        func last() -> BraidSilkPicture? {
            store[section.id].flatMap { $0.width == width && $0.height == height ? $0 : nil }
        }
        if let picture = last() { return picture }
        if let picture = carried(id: section.id, width: width, height: height) {
            store[section.id] = picture
            return picture
        }
        return drawing.withLock {
            if let picture = last() { return picture }
            let picture = BraidSilkPicture(
                section: section, mesh: BraidSilkMesh(section: section), width: width, height: height
            )
            store[section.id] = picture
            return picture
        }
    }

    /// Held while a picture is drawn: the braid's surface is made for it and let go, and
    /// two askers never draw the same one.
    private static let drawing = NSLock()

    /// The picture the app was built with (`BraidSilkPictureFile`), cut to the width
    /// asked for. `nil` at a height or a width it was not drawn for.
    static func carried(id: String, width: Int, height: Int) -> BraidSilkPicture? {
        guard
            BraidSilkPictureFile.heights.contains(height), width <= BraidSilkPictureFile.width
        else { return nil }
        do {
            return try BraidSilkPictureFile.read(id: id, height: height, from: .main)
                .middle(ofWidth: width)
        } catch {
            logger.error(
                "No picture for \(id, privacy: .public): \(String(describing: error), privacy: .public)"
            )
            return nil
        }
    }

    private static let logger = Logger(subsystem: "com.example.Kumihimo", category: "BraidSilkPictures")
}
