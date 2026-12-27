import Foundation

/// The words of the steps (Task 061), now the braiding mode's (Task 116). **「段」 is not
/// one of them**: the textbook uses it for a cycle on one page and half a cycle on
/// another (`docs/sources.md`), so the unit is 「手」. The braiding mode counts its dans
/// in `BraidingStrings`.
enum BraidStepsStrings {
    static let stepBack = String(localized: "steps.back")
    static let stepForward = String(localized: "steps.forward")
    static let standAccessibilityLabel = String(localized: "steps.stand.accessibilityLabel")
    /// **Setting every thread back in the starting form once a dan is done**
    /// (Task 068): not a hand, and 「段」 is not said.
    static let setting = String(localized: "steps.setting")

    /// **The book the steps come from, by its title** (Task 070):
    /// 「出典：『かわいい組ひもの教科書』p.94–95」.
    static func source(_ source: BraidSource) -> String {
        String(localized: "book.source \(citation(source))")
    }

    /// 「『かわいい組ひもの教科書』p.94–95」, the way the braid's notice cites it
    /// too; 「p.52」 for one page.
    static func citation(_ source: BraidSource) -> String {
        String(localized: "book.citation \(source.book.title) \(pages(source))")
    }

    private static func pages(_ source: BraidSource) -> String {
        let (first, last) = (source.pages.lowerBound, source.pages.upperBound)
        return first == last
            ? String(localized: "book.page \(first)") : String(localized: "book.pages \(first) \(last)")
    }

    /// 「3 / 4 手目」: the hand shown, counted from 1, of its dan (Task 068 追補1).
    static func count(_ hand: Int, of total: Int) -> String { String(localized: "steps.count \(hand) \(total)") }

    /// **A dan the book works several times running, said once** (Task 068
    /// 追補1): 「Sの組み（この4手を6回くり返す）」. The name alone otherwise.
    static func danName(_ name: String?, hands: Int, repeats: Int) -> String? {
        guard repeats > 1 else { return name }
        return String(localized: "steps.danName \(name ?? "") \(hands) \(repeats)")
    }

    /// **A dan worked again, fast-forwarded** (Task 069): 「Sの組み（この4手を
    /// くり返す 2 / 6）」, the time going on as it plays.
    static func repeating(_ name: String?, hands: Int, time: Int, of times: Int) -> String {
        String(localized: "steps.repeating \(name ?? "") \(hands) \(time) \(times)")
    }

    /// **The fast-forward not played out**, with 「視差効果を減らす」 (Task
    /// 069): 「Sの組み（この4手を6回くり返した）」.
    static func repeated(_ name: String?, hands: Int, times: Int) -> String {
        String(localized: "steps.repeated \(name ?? "") \(hands) \(times)")
    }

    /// 「Sの組み：…」, or the sentence alone.
    static func named(_ name: String?, _ sentence: String) -> String {
        guard let name else { return sentence }
        return String(localized: "steps.named \(name) \(sentence)")
    }

    /// A face of the round stand, in a sentence: 「1面」, so that it is not read as
    /// the colouring screen's place 1 (Task 068 追補1). **In English the side it is**
    /// (Task 118): 1面 is at the top of the drawing, North, and 2面 on its left, West.
    static func face(_ number: Int) -> String {
        switch number {
        case 1: String(localized: "steps.face.1")
        case 2: String(localized: "steps.face.2")
        case 3: String(localized: "steps.face.3")
        case 4: String(localized: "steps.face.4")
        default: String(localized: "steps.face.other \(number)")
        }
    }

    /// **A border of two faces, in a sentence** (Task 133): 「1・2面の境」, the textbook's
    /// 「1・2面の境界上」 said shorter. In English the corner it is, Northwest. **The name is never
    /// broken in two**: the catalogue has `wordJoiner` between its letters, as in 「1つ」.
    static func place(_ name: BraidStandHands.Name) -> String {
        switch name {
        case .face(let number): face(number)
        case .border(1, 2): String(localized: "steps.border.1.2")
        case .border(2, 3): String(localized: "steps.border.2.3")
        case .border(3, 4): String(localized: "steps.border.3.4")
        case .border(4, 1): String(localized: "steps.border.4.1")
        case let .border(one, other): String(localized: "steps.border.other \(one) \(other)")
        }
    }

    /// The same face as it is marked round the stand: 「1面」, 「N」 in English.
    static func faceLabel(_ number: Int) -> String {
        switch number {
        case 1: String(localized: "steps.face.1.label")
        case 2: String(localized: "steps.face.2.label")
        case 3: String(localized: "steps.face.3.label")
        case 4: String(localized: "steps.face.4.label")
        default: face(number)
        }
    }

    /// **Where a thread stands, in the hand's words** (Task 066): 「場所5」 on a
    /// place where a thread began, 「場所2の隣」 beside one.
    struct Spot: Equatable {
        let place: Int
        let isBeside: Bool

        var words: String {
            isBeside ? String(localized: "steps.place.beside \(place)") : String(localized: "steps.place \(place)")
        }
    }

    /// **A hand on the disk as one sentence, as the picture shows it** (Task
    /// 066, Task 067): 「場所5の糸を、左回りに場所2の隣へ」; a hand of two
    /// 「場所1の糸を左回りに場所3の隣へ、場所3の糸を左回りに場所1の隣へ」; a
    /// hand-over 「場所2の糸を、隣の糸を越えて場所1の隣へ」.
    ///
    /// **A hand that goes over no thread slides**, and is said by how far and not by
    /// where to (Task 124 追補1): 「場所3と場所7の糸を、左回りに1つ寄せる」 — 八つ瀬組's
    /// 【1】【6】 and 江戸八つ組's 【5】【10】, a slit each. By where to it would name the same
    /// place twice, 「場所3の糸を左回りに場所3の隣へ」. Its `from` is the number the ball has
    /// on the stand (Task 125).
    ///
    /// **A braid of several tables says which, in the book's words** (Task
    /// 062): 「Sの組み：…」, and 「持ち替え：…」 for a hand-over — the names the
    /// tables carry; `name` is `nil` where none is said.
    ///
    /// **The order of the words is the language's** (Task 118): each kind of hand has a
    /// sentence of its own in the catalogue, and only its parts — the thread, the way,
    /// where it goes — are put in here. The same for `standSentence`.
    static func diskSentence(
        carries: [(from: Spot, to: Spot, way: BraidStepWay)], isHandOver: Bool, isSlide: Bool, name: String?
    ) -> String {
        let said: String
        if isSlide, let slid = slideSentence(carries.map { (from: $0.from, way: $0.way) }) {
            said = slid
        } else if carries.count == 1, let carry = carries.first {
            said = isHandOver
                ? String(localized: "steps.disk.handOver \(carry.from.words) \(carry.to.words)")
                : String(localized: "steps.disk.carry \(carry.from.words) \(way(carry.way)) \(carry.to.words)")
        } else {
            let each = carries.map {
                String(localized: "steps.disk.one \($0.from.words) \(way($0.way)) \($0.to.words)")
            }
            said = String(localized: "steps.disk.atOnce \(together(each))")
        }
        return named(name, said)
    }

    /// 「場所1の糸を、右回りに1つ寄せる」, two threads slid the same way said together, or
    /// two pairs slid each its way (唐八つ組's 【7】, Task 125): 「場所2と場所6の糸を右回りに、
    /// 場所1と場所5の糸を左回りに1つ寄せる」. `nil` for any other, which has no sentence for
    /// it.
    ///
    /// **「1つ」 is never broken in two** (Task 125 追補1): Japanese breaks between any two
    /// letters, and the catalogue has `wordJoiner` between these.
    private static func slideSentence(_ slides: [(from: Spot, way: BraidStepWay)]) -> String? {
        func words(_ way: BraidStepWay) -> [String] {
            slides.filter { $0.way == way }.sorted { $0.from.place < $1.from.place }.map(\.from.words)
        }
        let (right, left) = (words(.clockwise), words(.anticlockwise))
        let (toTheRight, toTheLeft) = (way(.clockwise), way(.anticlockwise))
        guard right.count + left.count == slides.count else { return nil }
        let all = right + left, oneWay = left.isEmpty ? toTheRight : toTheLeft
        return switch (right.count, left.count) {
        case (1, 0), (0, 1): String(localized: "steps.disk.slide \(all[0]) \(oneWay)")
        case (2, 0), (0, 2): String(localized: "steps.disk.slideBoth \(all[0]) \(all[1]) \(oneWay)")
        case (2, 2):
            String(localized: "steps.disk.slidePairs \(all[0]) \(all[1]) \(toTheRight) \(all[2]) \(all[3]) \(toTheLeft)")
        default: nil
        }
    }

    /// 「右回りに」, or 「中央を横切って」.
    private static func way(_ way: BraidStepWay) -> String {
        switch way {
        case .clockwise: String(localized: "steps.way.clockwise")
        case .anticlockwise: String(localized: "steps.way.anticlockwise")
        case .across: String(localized: "steps.way.across")
        }
    }

    /// What each thread of a hand does, one after another: 「…、…」.
    private static func together(_ each: [String]) -> String {
        each.dropFirst().reduce(each.first ?? "") { String(localized: "steps.and \($0) \($1)") }
    }

    /// **A hand on a round stand's faces, in the book's own words** (Task 067):
    /// 「3面の左端と右端の糸を、1面の中央へ（左手・右手）」; 「3面の左端の糸を1面の
    /// 左端の糸の右側へ、3面の右端の糸を1面の右端の糸の左側へ（左手・右手）」.
    /// Carried round the rim, the way and 「同時に」 instead of the hands (Task
    /// 068, 丸四つ組 p.52): 「1面の糸を3面へ、3面の糸を1面へ（時計回り、同時に）」.
    static func standSentence(_ hand: BraidStandHands.StandHand) -> String {
        let aside = aside(of: hand)
        // Both from one face to one face: the two threads said together.
        if hand.carries.count == 2, let first = hand.carries.first, let second = hand.carries.last,
           first.face == second.face, first.toFace == second.toFace,
           let one = first.end.map({ pick($0, first.fromTheEnd) }),
           let other = second.end.map({ pick($0, second.fromTheEnd) }) {
            let (from, to) = (place(first.face), place(first.toFace))
            if case .centre = first.spot, case .centre = second.spot {
                return String(localized: "steps.stand.toCentre \(from) \(one) \(other) \(to) \(aside)")
            }
            if case .end(let left) = first.spot, case .end(let right) = second.spot {
                return String(
                    localized: "steps.stand.toEnds \(from) \(one) \(other) \(to) \(endName(left)) \(endName(right)) \(aside)"
                )
            }
        }
        let each = hand.carries.map { String(localized: "steps.stand.one \(taken($0)) \(laid($0))") }
        return each.isEmpty ? "" : String(localized: "steps.stand.each \(together(each)) \(aside)")
    }

    /// 「左手・右手」, 「右手・左手、左手が上」 for two that cross (Task 127), or
    /// 「時計回り、同時に」 for a hand carried round the rim.
    private static func aside(of hand: BraidStandHands.StandHand) -> String {
        switch hand.way {
        case .clockwise: return String(localized: "steps.round.clockwise")
        case .anticlockwise: return String(localized: "steps.round.anticlockwise")
        case .across:
            let hands = hand.carries.map {
                $0.hand == .left ? String(localized: "steps.hand.left") : String(localized: "steps.hand.right")
            }
            let named = hands.dropFirst().reduce(hands.first ?? "") { String(localized: "steps.hands \($0) \($1)") }
            guard hand.crosses, let onTop = hands.last else { return named }
            return String(localized: "steps.hands.crossing \(named) \(onTop)")
        }
    }

    /// 「3面の左端の糸」, 「2面の中央の糸」, or 「1面の糸」 for a face's one thread.
    private static func taken(_ carry: BraidStandHands.Carry) -> String {
        let face = place(carry.face)
        if carry.isTheMiddle { return String(localized: "steps.thread.middle \(face)") }
        guard let end = carry.end else { return String(localized: "steps.thread.only \(face)") }
        return String(localized: "steps.thread.picked \(face) \(pick(end, carry.fromTheEnd))")
    }

    /// 「1面の中央」「1面の左端の糸の右側」「1面の左端」, or 「3面」 for a face its thread
    /// has just left.
    private static func laid(_ carry: BraidStandHands.Carry) -> String {
        let face = place(carry.toFace)
        return switch carry.spot {
        case .face: face
        case .centre: String(localized: "steps.to.centre \(face)")
        case .insideEnd(let end):
            String(localized: "steps.to.insideEnd \(face) \(pick(end, 0)) \(sideName(end.opposite))")
        case .end(let end): String(localized: "steps.to.end \(face) \(endName(end))")
        }
    }

    /// Which thread of a face: 「左端」「左から2番目」「奥」「奥から2番目」.
    private static func pick(_ end: BraidStandHands.End, _ fromTheEnd: Int) -> String {
        guard fromTheEnd > 0 else {
            return switch end {
            case .left: String(localized: "steps.pick.left")
            case .right: String(localized: "steps.pick.right")
            case .far: String(localized: "steps.pick.far")
            case .near: String(localized: "steps.pick.near")
            }
        }
        return String(localized: "steps.pick.fromEnd \(sideName(end)) \(ordinal(fromTheEnd + 1))")
    }

    /// 「2番目」.
    private static func ordinal(_ number: Int) -> String {
        switch number {
        case 2: String(localized: "steps.ordinal.second")
        case 3: String(localized: "steps.ordinal.third")
        default: String(localized: "steps.ordinal.nth \(number)")
        }
    }

    /// A face's end to lay a thread at: 「左端」「奥」.
    private static func endName(_ end: BraidStandHands.End) -> String {
        switch end {
        case .left: String(localized: "steps.end.left")
        case .right: String(localized: "steps.end.right")
        case .far: String(localized: "steps.end.far")
        case .near: String(localized: "steps.end.near")
        }
    }

    /// The way an end is from here: 「左」「奥」.
    private static func sideName(_ end: BraidStandHands.End) -> String {
        switch end {
        case .left: String(localized: "steps.side.left")
        case .right: String(localized: "steps.side.right")
        case .far: String(localized: "steps.side.far")
        case .near: String(localized: "steps.side.near")
        }
    }

    /// U+2060, which is not seen and keeps a line from breaking where it stands.
    static let wordJoiner = "\u{2060}"

    /// What VoiceOver reads for the stand: the count, then the hand — the hand
    /// alone while fast-forwarding. **Without the mark for the lines**, which would come
    /// between the letters of 「1つ」 and 「1・2面の境」 as it is read (Task 125 追補1).
    static func accessibilityValue(count: String?, sentence: String) -> String {
        let sentence = sentence.replacingOccurrences(of: wordJoiner, with: "")
        guard let count else { return sentence }
        return String(localized: "steps.accessibilityValue \(count) \(sentence)")
    }
}
