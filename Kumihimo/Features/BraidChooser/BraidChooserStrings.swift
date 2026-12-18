/// The list of braids a project starts from, or is changed to (Task 107).
enum BraidChooserStrings {
    static let title = "組み方を選ぶ"
    static let coloursOnlyTitle = "台の種類と使用する糸の本数から選ぶ"
    static let coloursOnlyMessage = "組み方はあとで選べます"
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
}
