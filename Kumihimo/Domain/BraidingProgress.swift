/// **How far a project's braid has been braided** (Task 108): the dans done, and the
/// hands done of the dan after them. Counted in dans rather than in steps of the
/// animation, so that what was saved still says the same should a round come to be
/// drawn otherwise.
///
/// A dan whose hands are all done, but whose threads have yet to be set back, is not
/// done: it has all of its `hands`.
struct BraidingProgress: Equatable, Sendable {
    static let none = BraidingProgress(dans: 0, hands: 0)

    let dans: Int
    let hands: Int

    init(dans: Int, hands: Int) {
        self.dans = max(0, dans)
        self.hands = max(0, hands)
    }
}
