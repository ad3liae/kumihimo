/// The list of braids a project starts from, or is changed to (Task 107).
enum BraidChooserStrings {
    static let title = "組み方を選ぶ"
    static let coloursOnlyTitle = "組み方を決めずに配色だけ試す"
    static let coloursOnlyMessage = "台と糸の本数を選んで、色だけを並べます"
    static let startHint = "見本の配色で始めます"

    /// 「8本・丸台」: the one way the thread count and the stand are said together.
    static func facts(threadCount: Int, standKind: BraidStandKind) -> String {
        ProjectEditorStrings.threadCountValue(threadCount) + "・" + ProjectEditorStrings.standName(standKind)
    }

    static func cordShape(_ shape: BraidCordShape) -> String {
        switch shape {
        case .round: "丸い紐"
        case .flat: "平たい紐"
        case .square: "四角い紐"
        case .twistedFlat: "ねじれた平紐"
        }
    }

    static func changeTitle(to name: String) -> String { "組み方を\(name)に変えますか？" }
    static func changeMessage(from old: String, to new: String) -> String {
        "\(old)から\(new)に変わるので、いまの配色は消えて、見本の配色に入れ替わります。"
    }
    static let change = "変える"
}
