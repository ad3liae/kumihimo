import SwiftUI

/// 「使う色」 (Task 119): **the colours of the stand, how many threads of each, and at which
/// places** — what to have ready before the braiding begins. `StandAndColors` has it beside
/// the stand or under it.
///
/// - A row tapped has the threads of its colour stand out on the stand and on the solid;
///   tapped again, or with anything else touched, they no longer do
///   (`ProjectEditorStore.highlightedColorID`).
/// - **No colour is changed from here** (the author, 2026-12-16: one thread at a time, from
///   its ball or on the solid).
struct ColorsUsedSection: View {
    let store: ProjectEditorStore
    /// **One shape for every row**, so that they read as a list.
    let shape: ColorUseRow.Shape

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(ProjectEditorStrings.colorsUsedSection)
                .font(.headline)
                .accessibilityAddTraits(.isHeader)
            VStack(alignment: .leading, spacing: 0) {
                ForEach(store.colorUses, content: row)
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .accessibilityElement(children: .contain)
        .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.colorsUsed)
    }

    private func row(_ use: ThreadColorUse) -> some View {
        let isHighlighted = use.id == store.highlightedColorID
        return Button {
            store.toggleHighlight(of: use.id)
        } label: {
            ColorUseRow(use: use, isHighlighted: isHighlighted, shape: shape)
        }
        .buttonStyle(.plain)
        .accessibilityLabel(ProjectEditorStrings.colorUseAccessibilityLabel(use))
        .accessibilityHint(ProjectEditorStrings.colorUseHint)
        .accessibilityAddTraits(isHighlighted ? .isSelected : [])
        .accessibilityIdentifier(ProjectEditorAccessibilityIdentifiers.colorUse(use.id))
    }
}

/// `● 505 ローズ　4本　場所 1・4・13・16`. The ball is the stand's, and so is the ring
/// round it while its threads stand out; it hangs over the edge of the row, so that the
/// balls begin where the heading does.
struct ColorUseRow: View {
    enum Shape {
        case onOneLine
        /// The places on a second line, broken as often as they need: **they do not count
        /// towards the width the row asks for**.
        case placesUnder
        /// The name alone on the first, for large text, and the count and the places under
        /// it **as one run of text**: beside the count the places had a narrow column, and
        /// at the largest size broke at every other number.
        case countAndPlacesUnder
    }

    let use: ThreadColorUse
    let isHighlighted: Bool
    let shape: Shape

    /// Half the height of a capital: from the middle of the name's line to its baseline.
    @ScaledMetric private var halfACapital: CGFloat = 6
    /// Above and below the row. **It grows with the text**, so that a row of many lines
    /// still keeps clear of the next.
    @ScaledMetric private var spare: CGFloat = 6

    var body: some View {
        HStack(alignment: shape == .countAndPlacesUnder ? .firstTextBaseline : .center, spacing: 12) {
            ThreadBall(color: use.color)
                .threadBallRing(isHighlighted)
                .alignmentGuide(.firstTextBaseline) { [halfACapital] in $0.height / 2 + halfACapital }
            switch shape {
            case .onOneLine:
                HStack(spacing: 12) {
                    name
                    count
                    places
                }
                .lineLimit(1)
            case .placesUnder:
                VStack(alignment: .leading, spacing: 2) {
                    HStack(spacing: 12) {
                        name
                        count
                    }
                    .lineLimit(1)
                    places
                        .frame(idealWidth: 0, maxWidth: .infinity, alignment: .leading)
                }
            case .countAndPlacesUnder:
                VStack(alignment: .leading, spacing: 2) {
                    name
                    count + Text(verbatim: "  ") + places
                }
            }
        }
        .multilineTextAlignment(.leading)
        .padding(.vertical, spare)
        .frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
        .contentShape(.rect)
    }

    private var name: Text {
        Text(ProjectEditorStrings.colorUseName(use.color))
    }

    private var count: Text {
        Text(ProjectEditorStrings.threadCountValue(use.places.count))
    }

    private var places: Text {
        Text(ProjectEditorStrings.colorUsePlaces(use))
            .foregroundStyle(.secondary)
    }
}

extension View {
    /// **A touch on anything that is not a control takes the highlight away** (Task 119),
    /// while there is one; with none the touches are left as they were.
    func clearsHighlight(of store: ProjectEditorStore) -> some View {
        contentShape(.rect)
            .gesture(
                TapGesture().onEnded { store.clearHighlight() },
                including: store.highlightedColorID == nil ? .subviews : .all
            )
    }
}
