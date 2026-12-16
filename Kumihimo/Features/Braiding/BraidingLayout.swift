import CoreGraphics

/// **How the braiding mode shares its room** (Task 108): the stand as large as it goes,
/// the words beside it on a room wider than tall, else under it. By the room and not by
/// the device, as the editor is.
struct BraidingLayout: Equatable {
    static let spacing: CGFloat = 12
    /// Between the stand, whose numbers reach its side, and the words beside it.
    static let besideSpacing: CGFloat = 24
    /// The row of buttons, over the words or over the stand.
    static let barHeight: CGFloat = 52
    /// The row that says what a tap does, under everything.
    static let hintHeight: CGFloat = 28

    let isWide: Bool
    /// The side of the square the stand is drawn in.
    let standSide: CGFloat
    /// What is left for the words.
    let words: CGSize

    /// `largeText`: the accessibility text sizes, which give the words more of it.
    init(room: CGSize, largeText: Bool) {
        isWide = room.width > room.height
        if isWide {
            let least = room.width * (largeText ? 0.5 : 0.36)
            standSide = max(0, min(room.height, room.width - least - Self.besideSpacing)).rounded(.down)
            words = CGSize(
                width: max(0, room.width - standSide - Self.besideSpacing),
                height: max(0, room.height - Self.barHeight - Self.hintHeight - 2 * Self.spacing)
            )
        } else {
            let height = room.height - Self.barHeight - Self.hintHeight - 2 * Self.spacing
            let least = height * (largeText ? 0.5 : 0.25)
            standSide = max(0, min(room.width, height - least)).rounded(.down)
            words = CGSize(width: room.width, height: max(0, height - standSide))
        }
    }
}
