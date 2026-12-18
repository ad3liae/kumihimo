import SwiftUI

/// **How a thread is chosen on the solid, said on a band over its foot**:
/// 「紐の糸をタップすると、色を変えられます」. The tap opens the same colours as the stand
/// (2026-12-18). Until then the band said the thread picked out (Task 106: 「組みはじめ
/// 場所7の糸（511 紫）」) and held the button 「色を変える」.
///
/// **Over the foot of the solid** (Task 115, the author: 「この位置では組台上の糸を
/// タップしてしまう」): the braid stands in the middle third of it, so the band hides
/// none of it. A touch on the band is the band's, and does nothing; anywhere else on the
/// solid it is the solid's, to turn it, zoom it or choose a thread. Its text stops at the
/// largest size short of the accessibility sizes, which would stand it over the braid.
struct ThreadTapHint: View {
    var body: some View {
        Text(ProjectEditorStrings.selectThreadHint)
            .font(.subheadline)
            .foregroundStyle(.secondary)
            .frame(maxWidth: .infinity)
            .multilineTextAlignment(.center)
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
