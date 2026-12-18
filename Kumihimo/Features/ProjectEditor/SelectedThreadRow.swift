import SwiftUI

/// **The thread picked out on the solid, in words** (Task 106): 「組みはじめ 場所7の糸
/// （511 紫）」. With none picked out it says how to pick one, in the same room, so that
/// picking a thread moves nothing under it. **Its colours open from the tap itself**
/// (2026-12-18): the button 「色を変える」 that was here went.
///
/// **A band over the foot of the solid** (Task 115, the author: 「この位置では組台上の糸を
/// タップしてしまう」): the braid stands in the middle third of it, so the band hides
/// none of it. A touch on the band is the band's, and does nothing; anywhere else on the
/// solid it is the solid's, to turn it, zoom it or pick a thread. Its text stops at the
/// largest size short of the accessibility sizes, which would stand it over the braid.
struct SelectedThreadRow: View {
    /// The place on the stand and the colour there, or `nil` for none.
    let assignment: ThreadAssignment?

    var body: some View {
        HStack(spacing: 10) {
            if let assignment {
                let color = ThreadColorCatalog.color(for: assignment.colorID)
                HStack(spacing: 10) {
                    Circle()
                        .fill(color?.swiftUIColor ?? .gray)
                        .overlay { Circle().stroke(.primary.opacity(0.7), lineWidth: 1.5) }
                        .frame(width: 22, height: 22)
                        .accessibilityHidden(true)
                    // On one line where it fits; else broken before the colour.
                    ViewThatFits(in: .horizontal) {
                        Text(BraidStepsStrings.thread(begunAt: assignment.position, color: color))
                        Text(BraidStepsStrings.threadInLines(begunAt: assignment.position, color: color)
                            .joined(separator: "\n"))
                    }
                    .font(.subheadline.weight(.semibold))
                    .fixedSize(horizontal: false, vertical: true)
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.selectedThread)
                }
            } else {
                Text(ProjectEditorStrings.selectThreadHint)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity)
                    .multilineTextAlignment(.center)
            }
        }
        .frame(minHeight: Self.minimumHeight)
        .padding(.horizontal, 12)
        .padding(.vertical, 6)
        .background(.regularMaterial, in: .rect(cornerRadius: Self.cornerRadius))
        .contentShape(.rect(cornerRadius: Self.cornerRadius))
        .dynamicTypeSize(...DynamicTypeSize.xxxLarge)
        .padding(Self.margin)
    }

    /// Two lines of the words.
    static let minimumHeight: CGFloat = 40
    private static let cornerRadius: CGFloat = 12
    /// Between the band and the edges of the solid.
    private static let margin: CGFloat = 8
}
