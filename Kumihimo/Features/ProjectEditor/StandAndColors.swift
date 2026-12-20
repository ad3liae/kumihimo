import SwiftUI

/// **The stand the colours are set out on, and the colours used beside it or under it**
/// (Task 119), in the editor of a project with its braid and of one without.
///
/// - **Where there is width, the stand goes to the left and the list to its right** (the
///   author, 2026-12-20: 「台を少し左に寄せるなどして、右に少しスペースをあけてそこに本数を
///   入れて」): an iPad either way up. A list longer than the stand is tall runs on below it.
/// - Where there is not, as on an iPhone upright, the stand is in the middle and the list
///   under it.
///
/// **What there is width for is measured, not a number**: the stand at the size it has
/// anyway, and the widest row's ball, number, name and count unbroken beside it. So it
/// holds for either language, any text size and whichever colours there are; the places
/// alone may go on a line of their own.
struct StandAndColors: View {
    let store: ProjectEditorStore

    /// The most the stand's square is across.
    private static let standSize: CGFloat = 440
    /// The stand is drawn inside its square with room to spare. This much of it is given
    /// back above and below; a ball's 44-point target still fits inside.
    private static let spareAboveAndBelow: CGFloat = 20
    /// And this much at either side, for the list, where the square is at its largest: a
    /// ball's target and its ring still fit inside.
    private static let spareAtTheSides: CGFloat = 32
    private static let betweenThem: CGFloat = 20
    /// From the top of the stand's square, as trimmed, to the top of its first ball: where
    /// the list's heading begins beside it.
    private static let toTheFirstBall: CGFloat = 24

    var body: some View {
        ViewThatFits(in: .horizontal) {
            sideBySide(.onOneLine)
            sideBySide(.placesUnder)
            oneUnderTheOther(.onOneLine)
            oneUnderTheOther(.countAndPlacesUnder)
        }
    }

    private func sideBySide(_ shape: ColorUseRow.Shape) -> some View {
        HStack(alignment: .top, spacing: Self.betweenThem) {
            stand
                .frame(width: Self.standSize, height: Self.standSize)
                .padding(.vertical, -Self.spareAboveAndBelow)
                .padding(.horizontal, -Self.spareAtTheSides)
            ColorsUsedSection(store: store, shape: shape)
                .padding(.top, Self.toTheFirstBall)
        }
    }

    private func oneUnderTheOther(_ shape: ColorUseRow.Shape) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            stand
                .frame(maxWidth: Self.standSize)
                .padding(.vertical, -Self.spareAboveAndBelow)
                .frame(maxWidth: .infinity)
            ColorsUsedSection(store: store, shape: shape)
        }
    }

    private var stand: some View {
        KumihimoBoardView(
            assignments: store.draft.threadAssignments,
            selected: store.highlightedPlaces,
            selectPosition: { store.selectedThreadPosition = $0 }
        )
    }
}
