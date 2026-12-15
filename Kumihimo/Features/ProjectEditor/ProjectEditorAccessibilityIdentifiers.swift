enum ProjectEditorAccessibilityIdentifiers {
    static let standPicker = "project-editor.stand-picker"
    static let threadCountPicker = "project-editor.thread-count-picker"
    static let undecidedPresetButton = "project-editor.preset-undecided"
    static let unhandledBraid = "project-editor.unhandled-braid"

    static func presetButton(_ id: BraidPresetID) -> String {
        "project-editor.preset-\(id.rawValue)"
    }

    static func thumbnail3DButton(_ id: BraidPresetID) -> String {
        "project-editor.preset-\(id.rawValue)-thumbnail-3d"
    }
}
