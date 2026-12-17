/// The words of the braiding mode (Task 108). The hand's own are `BraidStepsStrings`'.
///
/// **「段」 is counted here and nowhere else in the steps**: the brief asks for 「12 段目」.
/// It is the dan whose hands 「3 / 4 手目」 counts, whatever a page of the textbook calls
/// one.
enum BraidingStrings {
    static let begin = "組みはじめる"

    static func dan(_ number: Int) -> String { "\(number) 段目" }

    /// **Where the hands are**: the dan, or the hand-over's name where they are a
    /// hand-over's (「持ち替え」), which the book counts in no dan (Task 113 追補1).
    static func heading(dan number: Int, handOver: String?) -> String { handOver ?? dan(number) }

    static let pace = "進め方"
    static func paceName(_ pace: BraidingPace) -> String {
        pace == .byTaps ? "タップで進む" : "自動 \(pace.rawValue)秒"
    }
    static func paceChoice(_ pace: BraidingPace) -> String {
        pace == .byTaps ? "タップで1手ずつ" : "自動で進む（1手 \(pace.rawValue)秒）"
    }

    /// **What a tap does, said in a line at the foot** (Task 115): there is no button
    /// for it.
    static let tapForward = "画面のどこをタップしても1手進みます"
    static let tapPause = "タップで一時停止"
    static let tapResume = "タップで動かす"

    /// The button at the top right, which asks first.
    static let startAgain = "最初から"
    static let startAgainTitle = "最初からにしますか？"
    static func startAgainMessage(dan: Int, hand: Int, handOver: String? = nil) -> String {
        "\(place(dan: dan, handOver: handOver))の\(hand)手目まで来た記録が消えます。"
    }
    static let startAgainConfirm = "最初からにする"
    static let cancel = "キャンセル"

    /// VoiceOver: the dan, then what the steps read for the stand.
    static func accessibilityValue(dan: Int, handOver: String? = nil, count: String, sentence: String) -> String {
        "\(place(dan: dan, handOver: handOver))、\(BraidStepsStrings.accessibilityValue(count: count, sentence: sentence))"
    }

    /// 「6段目」, or 「6段目のあとの持ち替え」.
    private static func place(dan: Int, handOver: String?) -> String {
        handOver.map { "\(dan)段目のあとの\($0)" } ?? "\(dan)段目"
    }

    /// Saving first, so that there is a project to keep the dans in.
    static let saveFirstNote = "どこまで組んだかを残せるように、先に作品を保存します。保存すると、組みはじめます。"
    static let saveFirstTitle = "変更を保存してから組みはじめます"
    static let saveFirstMessage = "どこまで組んだかは、保存した作品に残します。"
    static let overwriteAndBegin = "上書き保存して始める"
    static let saveAsAndBegin = "名前をつけて保存…"

    static let keepErrorTitle = "どこまで組んだかを保存できませんでした"
    static let keepErrorMessage = "編集画面を閉じると、この回に組んだ分の記録が消えます。もう一度お試しください。"
}
