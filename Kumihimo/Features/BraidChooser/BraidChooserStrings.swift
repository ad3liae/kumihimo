import Foundation

/// The list of braids a project starts from, or is changed to (Task 107).
enum BraidChooserStrings {
    static let title = String(localized: "chooser.title")
    static let coloursOnlyTitle = String(localized: "chooser.coloursOnly.title")
    static let coloursOnlyMessage = String(localized: "chooser.coloursOnly.message")
    static let startHint = String(localized: "chooser.start.hint")

    /// 「8本・丸台」: the one way the thread count and the stand are said together.
    static func facts(threadCount: Int, standKind: BraidStandKind) -> String {
        String(localized: "chooser.facts \(ProjectEditorStrings.threadCountValue(threadCount)) \(ProjectEditorStrings.standName(standKind))")
    }

    /// "Maru Yotsu, Round 4-strand": a braid's name and what it means, read aloud.
    static func name(_ name: String, gloss: String) -> String {
        String(localized: "chooser.nameWithGloss \(name) \(gloss)")
    }

    /// A braid's card read aloud: 「丸四つ、4本・丸台、丸い紐」.
    static func cardAccessibilityLabel(name: String, facts: String, shape: String) -> String {
        String(localized: "chooser.card.accessibilityLabel \(name) \(facts) \(shape)")
    }

    static func cordShape(_ shape: BraidCordShape) -> String {
        switch shape {
        case .round: String(localized: "cordShape.round")
        case .flat: String(localized: "cordShape.flat")
        case .square: String(localized: "cordShape.square")
        case .twistedFlat: String(localized: "cordShape.twistedFlat")
        }
    }
}
