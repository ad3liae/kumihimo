enum ProjectEditorAccessibilityIdentifiers {
    static let standPicker = "project-editor.stand-picker"
    static let threadCountPicker = "project-editor.thread-count-picker"
    static let undecidedPresetButton = "project-editor.preset-undecided"
    static let showSteps = "project-editor.show-steps"
    static let compareSection = "project-editor.compare"
    static let chooseFromAllBraids = "project-editor.choose-from-all-braids"
    static let unhandledBraid = "project-editor.unhandled-braid"
    static let selectedThread = "braid-detail.selected-thread"
    static let changeThreadColor = "braid-detail.change-thread-color"
    static let braidNotes = "braid-detail.notes"

    static func presetButton(_ id: BraidPresetID) -> String {
        "project-editor.preset-\(id.rawValue)"
    }

    static func thumbnail3DButton(_ id: BraidPresetID) -> String {
        "project-editor.preset-\(id.rawValue)-thumbnail-3d"
    }
}
