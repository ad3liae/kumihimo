import Foundation

/// Which way a thread goes round the stand, seen from above (Task 061).
enum BraidStepWay: Equatable, Sendable {
    /// 右回り: clockwise from above, the way the position numbers run.
    case clockwise
    /// 左回り.
    case anticlockwise
    /// Straight over the middle: a round stand's carry across the mirror to the
    /// face opposite (Task 067), or a disk move of exactly half the disk.
    case across

    /// The way that goes a given distance round a rim of `count`, the short way.
    /// `nil` for no distance.
    static func shortWay(forward: Int, around count: Int) -> BraidStepWay? {
        guard count > 0 else { return nil }
        let forward = (forward % count + count) % count
        guard forward != 0 else { return nil }
        if forward * 2 == count { return .across }
        return forward * 2 < count ? .clockwise : .anticlockwise
    }
}

/// **One printed step of a book's disk** (Task 067): the moves it makes at once,
/// in the book's own slit numbers. A hand-over — a thread stepped over its
/// partner — is marked, for its words.
///
/// **For the step animation only**; the derivation never reads it.
struct BraidBookStep: Equatable, Sendable {
    let moves: [BraidMove]
    let isHandOver: Bool
    /// **The book counts it a hand of its own even where it goes over no thread**
    /// (Task 123): a figure of its own, with its own number, in a dan the book
    /// counts figure by figure. Otherwise a step over none is an adjustment of
    /// the hand before it (`BraidBookWorking`, Task 068).
    let isAHand: Bool

    init(moves: [BraidMove], isHandOver: Bool = false, isAHand: Bool = false) {
        self.moves = moves
        self.isHandOver = isHandOver
        self.isAHand = isAHand
    }
}

/// **A braid's hands on a round stand's faces, as a book of the round stand
/// writes them** (Task 067): four faces of threads, and each hand two threads
/// taken at once, one in each hand, from the ends of a face and laid in another
/// — straight over the mirror, or round the rim the way the book's arrows go
/// (Task 068). The words are the book's: a face's ends are 左・右 or 奥・手前 as
/// the braider sits, and a thread goes to a face's 中央, or beside or past an
/// end, or to a face its thread has just left.
///
/// **For the step animation only**; the derivation never reads it.
struct BraidStandHands: Equatable, Sendable {
    /// An end of a face as the braider sees it: 左, 右, 奥, 手前.
    enum End: Equatable, Sendable {
        case left, right, far, near

        var opposite: End {
            switch self {
            case .left: .right
            case .right: .left
            case .far: .near
            case .near: .far
            }
        }
    }

    /// 左手 or 右手.
    enum Hand: Equatable, Sendable {
        case left, right
    }

    /// Where on a face a thread is laid.
    enum Spot: Equatable, Sendable {
        /// The face itself, its one thread having just left: 「3面へ」.
        case face
        /// 中央, on the given end's side of the middle.
        case centre(End)
        /// Just inside the given end: 「左端の糸の右側」.
        case insideEnd(End)
        /// Past the given end, the face's new end: 「左端」.
        case end(End)
    }

    /// **Where a thread stands, as the book names it**: a face by its number, 1面 …, or the
    /// border between two (Task 133, 鎖つなぎ組's 「1・2面の境界上」), which has no number of its
    /// own and no sign on the stand.
    enum Name: Hashable, Sendable, ExpressibleByIntegerLiteral {
        case face(Int)
        case border(Int, Int)

        init(integerLiteral number: Int) { self = .face(number) }
    }

    struct Face: Equatable, Sendable {
        /// The book's name for it: 1面 …
        let name: Name
        /// Its middle, in turns clockwise from the top.
        let turn: Double
        /// The stand's places on it at the start, clockwise. None on a face the book sets no
        /// thread on (Task 128, 綾杉組's 2面 and 4面), which is still named on the stand.
        let places: [Int]
        /// The end that comes first going clockwise.
        let clockwiseFirst: End
        /// **Room for so many threads kept open in its middle** (Task 128, 綾杉組's
        /// 「中央スペース」), between two halves of as many threads. Each hand lays a thread in it,
        /// and as the hand settles the book has the threads back in their places, the middle
        /// open again for the next.
        let openInTheMiddle: Int

        init(number: Int, turn: Double, places: [Int], clockwiseFirst: End, openInTheMiddle: Int = 0) {
            name = .face(number)
            self.turn = turn
            self.places = places
            self.clockwiseFirst = clockwiseFirst
            self.openInTheMiddle = openInTheMiddle
        }

        /// **The border of two faces, one thread on it** (Task 133). It has no ends to tell apart.
        init(borderOf one: Int, and other: Int, turn: Double, place: Int) {
            name = .border(one, other)
            self.turn = turn
            places = [place]
            clockwiseFirst = .left
            openInTheMiddle = 0
        }
    }

    /// One thread of a hand: taken from `face`, the `fromTheEnd`th from its
    /// `end` (0 for the end itself) — or, with no end, the face's one thread, or
    /// its middle one (`isTheMiddle`) — and laid on `toFace` at `spot`.
    struct Carry: Equatable, Sendable {
        let hand: Hand
        let face: Name
        let end: End?
        let fromTheEnd: Int
        /// 「中央の糸」 of an odd number on the face (Task 102).
        let isTheMiddle: Bool
        let toFace: Name
        let spot: Spot

        init(hand: Hand, face: Name, end: End?, fromTheEnd: Int = 0, toFace: Name, spot: Spot) {
            self.hand = hand
            self.face = face
            self.end = end
            self.fromTheEnd = fromTheEnd
            isTheMiddle = false
            self.toFace = toFace
            self.spot = spot
        }

        /// 「2面の中央の糸」: the middle one of the face's three.
        init(hand: Hand, middleOf face: Name, toFace: Name, spot: Spot) {
            self.hand = hand
            self.face = face
            end = nil
            fromTheEnd = 0
            isTheMiddle = true
            self.toFace = toFace
            self.spot = spot
        }
    }

    /// The threads carried at once, and the way they go: straight over the
    /// mirror (`.across`), or round the rim, 時計回り or 反時計回り.
    struct StandHand: Equatable, Sendable {
        let carries: [Carry]
        let way: BraidStepWay
        /// **The threads cross on the way** (Task 127, 十二平唐組's 【1】 and 【2】): they are
        /// carried one after another, in the order of `carries`, each over the one before.
        /// The last is the one on top.
        let crosses: Bool

        init(_ carries: [Carry], way: BraidStepWay = .across, crosses: Bool = false) {
            self.carries = carries
            self.way = way
            self.crosses = crosses
        }
    }

    let faces: [Face]
    /// **One dan**: the hands in turn.
    let hands: [StandHand]
}
