enum ProjectEditorAccessibilityIdentifiers {
    static let standPicker = "project-editor.stand-picker"
    static let threadCountPicker = "project-editor.thread-count-picker"
    static let undecidedPresetButton = "project-editor.preset-undecided"
    static let otherBraids = "project-editor.other-braids"
    static let unhandledBraid = "project-editor.unhandled-braid"
    static let braidNotes = "braid-detail.notes"
    static let colorsUsed = "project-editor.colors-used"

    static func presetButton(_ id: BraidPresetID) -> String {
        "project-editor.preset-\(id.rawValue)"
    }

    /// A row of the colours used (Task 119).
    static func colorUse(_ id: ThreadColorID) -> String {
        "project-editor.color-use-\(id.rawValue)"
    }

    /// A card under the stand of a project with its braid (Task 116).
    static func otherBraid(_ id: BraidPresetID) -> String {
        "project-editor.other-braid-\(id.rawValue)"
    }
}
