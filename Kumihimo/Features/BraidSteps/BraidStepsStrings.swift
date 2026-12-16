import Foundation

/// The words of the step animation (Task 061). **「段」 is not one of them**: the
/// textbook uses it for a cycle on one page and half a cycle on another
/// (`docs/sources.md`), so the unit is 「手」.
enum BraidStepsStrings {
    static let play = "再生"
    static let pause = "一時停止"
    static let stepBack = "1手戻る"
    static let stepForward = "1手進む"
    static let standAccessibilityLabel = "丸台を上から見た、玉を動かす手順"
    /// **A thread by the place on the stand it began at, and its colour** (Task
    /// 106): 「組みはじめ 場所7の糸（511 紫）」. Where it began is the place its
    /// colour is set out at, and 「組みはじめ」 tells it from the hand's 「場所5の糸」,
    /// the thread there now. Read by VoiceOver too.
    static func thread(begunAt place: Int, color: ThreadColor?) -> String {
        threadInLines(begunAt: place, color: color).joined()
    }

    /// The same in two, the colour apart, for a line too short for it all.
    static func threadInLines(begunAt place: Int, color: ThreadColor?) -> [String] {
        ["組みはじめ 場所\(place)の糸"] + (color.map { ["（\($0.code) \($0.name)）"] } ?? [])
    }

    static let ballAccessibilityHint = "この糸を選びます。選んだ糸の色は「色を変える」で変えられます"

    /// A braid whose steps cannot be worked out. **Short**, because it stands
    /// where the stand would be.
    static let nothingToShow = "この組み方の手順はまだ描けません"

    /// **Setting every thread back in the starting form once a dan is done**
    /// (Task 068): not a hand, and 「段」 is not said.
    static let setting = "位置をそろえる"

    /// **The book the steps come from, by its title** (Task 070):
    /// 「出典：『かわいい組ひもの教科書』p.94–95」.
    static func source(_ source: BraidSource) -> String {
        "出典：\(citation(source))"
    }

    /// The same, **broken only between its parts** — 「出典：」, the title, the
    /// pages — for a column too narrow for one line, so the title is not split.
    static func sourceInLines(_ source: BraidSource) -> String {
        "出典：\n『\(source.book.title)』\n\(pages(source))"
    }

    /// 「『かわいい組ひもの教科書』p.94–95」, the way the braid's notice cites it
    /// too; 「p.52」 for one page.
    static func citation(_ source: BraidSource) -> String {
        "『\(source.book.title)』\(pages(source))"
    }

    private static func pages(_ source: BraidSource) -> String {
        let pages = source.pages
        return pages.count == 1 ? "p.\(pages.lowerBound)" : "p.\(pages.lowerBound)–\(pages.upperBound)"
    }

    /// What VoiceOver reads for the source: pages, not 「p.」.
    static func sourceAccessibilityLabel(_ source: BraidSource) -> String {
        let pages = source.pages
        let numbers = pages.count == 1 ? "\(pages.lowerBound)" : "\(pages.lowerBound)から\(pages.upperBound)"
        return "出典、\(source.book.title)、\(numbers)ページ"
    }

    /// 「3 / 4 手目」: the hand shown, counted from 1, of its dan (Task 068 追補1).
    static func count(_ hand: Int, of total: Int) -> String { "\(hand) / \(total) 手目" }

    /// **A dan the book works several times running, said once** (Task 068
    /// 追補1): 「Sの組み（この4手を6回くり返す）」. The name alone otherwise.
    static func danName(_ name: String?, hands: Int, repeats: Int) -> String? {
        guard repeats > 1 else { return name }
        return "\(name ?? "")（この\(hands)手を\(repeats)回くり返す）"
    }

    /// **A dan worked again, fast-forwarded** (Task 069): 「Sの組み（この4手を
    /// くり返す 2 / 6）」, the time going on as it plays.
    static func repeating(_ name: String?, hands: Int, time: Int, of times: Int) -> String {
        "\(name ?? "")（この\(hands)手をくり返す \(time) / \(times)）"
    }

    /// **The fast-forward not played out**, with 「視差効果を減らす」 (Task
    /// 069): 「Sの組み（この4手を6回くり返した）」.
    static func repeated(_ name: String?, hands: Int, times: Int) -> String {
        "\(name ?? "")（この\(hands)手を\(times)回くり返した）"
    }

    /// 「Sの組み：…」, or the sentence alone.
    static func named(_ name: String?, _ sentence: String) -> String {
        guard let name else { return sentence }
        return "\(name)：\(sentence)"
    }

    /// A face of the round stand, as the stand is labelled: 「1面」, so that it
    /// is not read as the colouring screen's place 1 (Task 068 追補1).
    static func face(_ number: Int) -> String { "\(number)面" }

    static func way(_ way: BraidStepWay) -> String {
        switch way {
        case .clockwise: "右回り"
        case .anticlockwise: "左回り"
        case .across: "中央を横切って"
        }
    }

    /// **Where a thread stands, in the hand's words** (Task 066): 「場所5」 on a
    /// place where a thread began, 「場所2の隣」 beside one.
    struct Spot: Equatable {
        let place: Int
        let isBeside: Bool

        var words: String { isBeside ? "場所\(place)の隣" : "場所\(place)" }
    }

    /// **A hand on the disk as one sentence, as the picture shows it** (Task
    /// 066, Task 067): 「場所5の糸を、左回りに場所2の隣へ」; a hand of two
    /// 「場所1の糸を左回りに場所3の隣へ、場所3の糸を左回りに場所1の隣へ」; a
    /// hand-over 「場所2の糸を、隣の糸を越えて場所1の隣へ」.
    ///
    /// **A braid of several tables says which, in the book's words** (Task
    /// 062): 「Sの組み：…」, and 「持ち替え：…」 for a hand-over — the names the
    /// tables carry; `name` is `nil` where none is said.
    static func diskSentence(
        carries: [(from: Spot, to: Spot, way: BraidStepWay)], isHandOver: Bool, name: String?
    ) -> String {
        let said: String
        if isHandOver, carries.count == 1, let carry = carries.first {
            said = "\(carry.from.words)の糸を、隣の糸を越えて\(carry.to.words)へ"
        } else if carries.count == 1, let carry = carries.first {
            said = "\(carry.from.words)の糸を、\(way(carry.way))\(particle(carry.way))\(carry.to.words)へ"
        } else {
            said = carries
                .map { "\($0.from.words)の糸を\(way($0.way))\(particle($0.way))\($0.to.words)へ" }
                .joined(separator: "、")
        }
        return named(name, said)
    }

    /// **A hand on a round stand's faces, in the book's own words** (Task 067):
    /// 「3面の左端と右端の糸を、1面の中央へ（左手・右手）」; 「3面の左端の糸を1面の
    /// 左端の糸の右側へ、3面の右端の糸を1面の右端の糸の左側へ（左手・右手）」.
    /// Carried round the rim, the way and 「同時に」 instead of the hands (Task
    /// 068, 丸四つ組 p.52): 「1面の糸を3面へ、3面の糸を1面へ（時計回り、同時に）」.
    static func standSentence(_ hand: BraidStandHands.StandHand) -> String {
        let carries = hand.carries
        guard let first = carries.first else { return "" }
        let aside = hand.way == .across
            ? carries.map { $0.hand == .left ? "左手" : "右手" }.joined(separator: "・")
            : "\(roundWay(hand.way))、同時に"
        let fromOneFace = carries.allSatisfy { $0.face == first.face }
        let toOneFace = carries.allSatisfy { $0.toFace == first.toFace }
        let picks = carries.map { pick($0.end, $0.fromTheEnd) }.joined(separator: "と")
        if fromOneFace, toOneFace, carries.allSatisfy({ if case .centre = $0.spot { true } else { false } }) {
            return "\(first.face)面の\(picks)の糸を、\(first.toFace)面の中央へ（\(aside)）"
        }
        let ends = carries.compactMap { carry -> String? in
            if case .end(let end) = carry.spot { return pick(end, 0) }
            return nil
        }
        if fromOneFace, toOneFace, ends.count == carries.count {
            return "\(first.face)面の\(picks)の糸を、\(first.toFace)面の\(ends.joined(separator: "と"))へ（\(aside)）"
        }
        return carries
            .map { "\(taken($0))を\(laid($0))へ" }
            .joined(separator: "、") + "（\(aside)）"
    }

    /// 「3面の左端の糸」, 「2面の中央の糸」, or 「1面の糸」 for a face's one thread.
    private static func taken(_ carry: BraidStandHands.Carry) -> String {
        if carry.isTheMiddle { return "\(carry.face)面の中央の糸" }
        guard let end = carry.end else { return "\(carry.face)面の糸" }
        return "\(carry.face)面の\(pick(end, carry.fromTheEnd))の糸"
    }

    /// 「1面の中央」, or 「3面」 for a face its thread has just left.
    private static func laid(_ carry: BraidStandHands.Carry) -> String {
        if carry.spot == .face { return "\(carry.toFace)面" }
        return "\(carry.toFace)面の\(spot(carry.spot))"
    }

    /// 「時計回り」「反時計回り」, the textbook's words for a round stand.
    private static func roundWay(_ way: BraidStepWay) -> String {
        switch way {
        case .clockwise: "時計回り"
        case .anticlockwise: "反時計回り"
        case .across: "中央を横切って"
        }
    }

    /// 「左端」「左から2番目」「奥」「奥から2番目」.
    private static func pick(_ end: BraidStandHands.End?, _ fromTheEnd: Int) -> String {
        guard let end else { return "" }
        let name = endName(end)
        guard fromTheEnd > 0 else { return end == .left || end == .right ? "\(name)端" : name }
        return "\(name)から\(fromTheEnd + 1)番目"
    }

    private static func endName(_ end: BraidStandHands.End) -> String {
        switch end {
        case .left: "左"
        case .right: "右"
        case .far: "奥"
        case .near: "手前"
        }
    }

    /// 「中央」「左端の糸の右側」「左端」.
    private static func spot(_ spot: BraidStandHands.Spot) -> String {
        switch spot {
        case .face: ""
        case .centre: "中央"
        case .insideEnd(let end): "\(pick(end, 0))の糸の\(endName(end.opposite))側"
        case .end(let end): pick(end, 0)
        }
    }

    /// 「右回りに」, but 「中央を横切って」 with nothing after it.
    private static func particle(_ way: BraidStepWay) -> String {
        way == .across ? "" : "に"
    }

    /// What VoiceOver reads for the stand: the count, then the hand — the hand
    /// alone while fast-forwarding.
    static func accessibilityValue(count: String?, sentence: String) -> String {
        guard let count else { return sentence }
        return "\(count)。\(sentence)"
    }
}
