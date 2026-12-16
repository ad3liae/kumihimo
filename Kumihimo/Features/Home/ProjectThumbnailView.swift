import ImageIO
import SwiftUI

struct ProjectThumbnailView: View {
    let project: KumihimoProject

    /// For a project saved before its picture was saved with it (Task 107). **Drawn to
    /// be shown and not written**: looking at the list changes no project.
    @State private var drawn: Data?

    var body: some View {
        Group {
            if let image = decodedImage {
                Image(decorative: image, scale: 1)
                    .resizable()
                    .interpolation(.high)
                    .scaledToFill()
                    .background(.quaternary.opacity(0.35))
            } else {
                ZStack {
                    LinearGradient(
                        colors: [.indigo.opacity(0.3), .teal.opacity(0.22)],
                        startPoint: .topLeading,
                        endPoint: .bottomTrailing
                    )
                    Image(systemName: "scribble.variable")
                        .font(.title)
                        .foregroundStyle(.primary.opacity(0.7))
                }
            }
        }
        .frame(width: 68, height: 68)
        .clipShape(.rect(cornerRadius: 12))
        .overlay {
            RoundedRectangle(cornerRadius: 12)
                .stroke(.separator, lineWidth: 0.5)
        }
        .accessibilityHidden(true)
        .task(id: project.updatedAt) {
            guard project.thumbnailData == nil else { return }
            let (braid, assignments) = (project.braidPresetID, project.threadAssignments)
            drawn = await Task.detached(priority: .userInitiated) {
                ProjectThumbnail.data(braid: braid, assignments: assignments)
            }.value
        }
    }

    private var decodedImage: CGImage? {
        guard
            let data = project.thumbnailData ?? drawn,
            let source = CGImageSourceCreateWithData(data as CFData, nil)
        else {
            return nil
        }

        return CGImageSourceCreateImageAtIndex(source, 0, nil)
    }
}
