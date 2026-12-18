import Foundation

enum ProjectEditorStrings {
    static let newProjectTitle = "新しい組ひも"
    static let save = "保存"
    static let overwrite = "上書き保存"
    static let saveAs = "名前をつけて保存…"
    static let saveNewTitle = "作品を保存"
    static let saveAsTitle = "名前をつけて保存"
    static let projectName = "作品名"
    static let cancel = "キャンセル"
    static let standSection = "組ひも台"
    static let stand = "台"
    static let threadCountSection = "糸の本数"
    static let threadCount = "本数"
    static let colorPlacementSection = "色の配置"
    static let boardAccessibilityLabel = "組ひも台の糸配置"
    static let chooseColorTitle = "糸の色"
    static let simulationSection = "組み方別のシミュレーション結果"
    /// The editor of a project with its braid: the other braids of its stand and thread
    /// count, under the stand (Task 116; until then 「この配色でほかの組み方と比べる」, shut,
    /// Task 107).
    static let otherBraidsSection = "この配色のほかの組み方"
    /// Under the heading where there is no card, as for the one braid of four threads.
    static func onlyBraid(facts: String) -> String { "\(facts)の組み方は、いまのところこれだけです。" }
    static let otherBraidHint = "この組み方に切り替えます"
    /// Beside 「組みはじめる」 while the project has never been saved (Task 116).
    static let braidingNotKeptNote = "保存すると、どこまで組んだかが残ります"
    static let chooseFromAllBraids = "すべての組み方から選ぶ…"
    static let simulationCalculating = "完成イメージを計算中"
    static let simulationFailedTitle = "完成イメージを生成できませんでした"
    static let simulationFailedMessage = "配色はこのまま保存できます。"
    static let noCompatiblePresetTitle = "この台と本数の組み方はまだありません"
    /// **What to try instead depends on the stand.** On a round stand another
    /// thread count has braids; a square stand has none yet at any count, so
    /// pointing it at sixteen would send the reader nowhere.
    static func noCompatiblePresetMessage(standKind: BraidStandKind) -> String {
        switch standKind {
        case .round:
            "4本・8本・16本を選ぶと、完成イメージを表示できます。配色はこのまま保存できます。"
        case .square:
            "丸台を選ぶと、完成イメージを表示できます。配色はこのまま保存できます。"
        }
    }
    /// The card for choosing no braid (Task 058 追補1). What a project saved this
    /// way is called on the home screen is `KumihimoProject.undecidedBraidName`.
    static let noBraidTitle = "組み方を選ばない"
    static let noBraidMessage = "台と本数、色の組み合わせだけを保存します"
    /// A braid a project was saved with and the app has since let go of (Task 098).
    static let unhandledBraidMessage = "この組みは今は扱っていません。組み方・本数・台を変えるまで、保存した内容はそのまま残ります。"
    static let selectionSelected = "選択中"
    static let selectionNotSelected = "未選択"
    /// A braid the app cannot draw in three dimensions yet. **Short**, because it
    /// sits in the space where the braid would be.
    static let nothingDrawsThisBraid = "この組み方の立体はまだ描けません"

    static let solidGestureHelp = "糸をタップで選択・1本指で左右に回転・ピンチで拡大縮小・ダブルタップで正面に戻ります"
    static let solidAccessibilityHint = "横ドラッグで回転、ピンチで拡大縮小、ダブルタップで正面に戻ります。操作のメニューからも回転できます。糸は台の玉から選べます"
    /// The ⓘ beside the braid's name: how far the braid has been checked, and how
    /// to turn the solid (Task 106).
    static let braidNotes = "この組みについて"
    static let selectThreadHint = "紐の糸をタップすると、色を変えられます"
    static let solidRenderComplete = "表示完了"
    static let solidRenderPending = "表示準備中"
    /// Built from the name the recipe carries, so a new braid needs no new wording.
    static func surfaceAccessibilityLabel(_ name: String) -> String { "\(name)の立体完成イメージ" }

    /// The canvas's custom actions for VoiceOver (Task 060). There are no
    /// buttons with these names any more.
    static let rotateLeft = "左へ回転"
    static let rotateRight = "右へ回転"
    static let resetView = "正面に戻す"
    static let reduceThreadCountTitle = "糸の本数を減らしますか？"
    static let reduceThreadCountMessage = "減らした位置の色は失われます。"
    static let reduce = "減らす"
    static let saveErrorTitle = "保存できませんでした"
    static let saveErrorMessage = "編集内容は残っています。もう一度お試しください。"
    static let retry = "再試行"
    static let dismiss = "閉じる"
    static let loadErrorTitle = "作品を読み込めませんでした"
    static let loadErrorMessage = "作品が削除されたか、保存データを読み込めませんでした。"
    static let loading = "読み込み中"

    /// **The one place a stand's name is written.** The home screen's rows read it
    /// from here too.
    static func standName(_ kind: BraidStandKind) -> String {
        switch kind {
        case .round: "丸台"
        case .square: "角台"
        }
    }

    static func threadCountValue(_ count: Int) -> String { "\(count)本" }
    static func copyName(from name: String) -> String { "\(name)のコピー" }
    /// 「糸3、501、オフホワイト」: the colour read as the sheet reads it.
    static func threadAccessibilityLabel(position: Int, colorName: String) -> String {
        "糸\(position)、\(colorName)"
    }
    static func threadColorTitle(position: Int) -> String { "糸\(position)の色" }
    /// 「501、オフホワイト」: the maker's number, then what it is called here.
    static func threadColorAccessibilityLabel(_ color: ThreadColor) -> String {
        "\(color.code)、\(color.name)"
    }
    /// The colours' maker and yarn, at the head of the sheet (Task 065).
    static let threadColorCatalogueName = "ハマナカ アメリーエフ《合太》"
    /// **The names are ours, not the maker's**, which gives numbers only; the
    /// foot of the sheet says so.
    static let threadColorNamesNote = "番号はハマナカの色番号です。呼び名は目安で、公式の色名ではありません。"
    static let threadAccessibilityHint = "ダブルタップで色を変更"
}
