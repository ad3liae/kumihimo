import Foundation

/// The words of the braiding mode (Task 108). The hand's own are `BraidStepsStrings`'.
///
/// **「段」 is counted here and nowhere else in the steps**: the brief asks for 「12 段目」.
/// It is the dan whose hands 「3 / 4 手目」 counts, whatever a page of the textbook calls
/// one.
enum BraidingStrings {
    static let begin = String(localized: "braiding.begin")

    static func dan(_ number: Int) -> String { String(localized: "braiding.dan \(plain(number))") }

    /// **Where the hands are**: the dan, or the hand-over's name where they are a
    /// hand-over's (「持ち替え」), which the book counts in no dan (Task 113 追補1).
    static func heading(dan number: Int, handOver: String?) -> String { handOver ?? dan(number) }

    /// **Between the dan and the hand of it, on one line**: in English "Round 12 · Move 3
    /// of 4" (Task 118), and nothing in Japanese, where a space parts them.
    static let separator = String(localized: "braiding.separator")

    static let pace = String(localized: "braiding.pace")
    static func paceName(_ pace: BraidingPace) -> String {
        pace == .byTaps ? String(localized: "braiding.pace.taps") : String(localized: "braiding.pace.auto \(pace.rawValue)")
    }
    static func paceChoice(_ pace: BraidingPace) -> String {
        pace == .byTaps
            ? String(localized: "braiding.paceChoice.taps")
            : String(localized: "braiding.paceChoice.auto \(pace.rawValue)")
    }

    /// **What a tap does, said in a line at the foot** (Task 115): there is no button
    /// for it.
    static let tapForward = String(localized: "braiding.tapForward")
    static let tapPause = String(localized: "braiding.tapPause")
    static let tapResume = String(localized: "braiding.tapResume")

    /// The button at the top right, which asks first.
    static let startAgain = String(localized: "braiding.startAgain")
    static let startAgainTitle = String(localized: "braiding.startAgain.title")
    static func startAgainMessage(dan: Int, hand: Int, handOver: String? = nil) -> String {
        String(localized: "braiding.startAgain.message \(place(dan: dan, handOver: handOver)) \(hand)")
    }
    static let startAgainConfirm = String(localized: "braiding.startAgain.confirm")
    static let cancel = String(localized: "common.cancel")

    /// VoiceOver: the dan, then what the steps read for the stand. No count for a setting.
    static func accessibilityValue(dan: Int, handOver: String? = nil, count: String?, sentence: String) -> String {
        let hand = BraidStepsStrings.accessibilityValue(count: count, sentence: sentence)
        return String(localized: "braiding.accessibilityValue \(place(dan: dan, handOver: handOver)) \(hand)")
    }

    /// 「6段目」, or 「6段目のあとの持ち替え」.
    private static func place(dan: Int, handOver: String?) -> String {
        guard let handOver else { return String(localized: "braiding.place \(plain(dan))") }
        return String(localized: "braiding.place.handOver \(plain(dan)) \(handOver)")
    }

    /// A dan's number with its digits together: 「1000 段目」, not 「1,000」.
    private static func plain(_ number: Int) -> String { String(number) }

    /// Saving first, so that there is a project to keep the dans in.
    static let saveFirstNote = String(localized: "braiding.saveFirst.note")
    static let saveFirstTitle = String(localized: "braiding.saveFirst.title")
    static let saveFirstMessage = String(localized: "braiding.saveFirst.message")
    static let overwriteAndBegin = String(localized: "braiding.overwriteAndBegin")
    static let saveAsAndBegin = String(localized: "editor.saveAs")

    static let keepErrorTitle = String(localized: "braiding.keepError.title")
    static let keepErrorMessage = String(localized: "braiding.keepError.message")
}
