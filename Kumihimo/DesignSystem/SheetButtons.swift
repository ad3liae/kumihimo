import SwiftUI

/// **A sheet's way out and its confirming, as the system draws them** (Task 115, the
/// author: 「特殊なUIボタンはできるだけ導入したくない」). A sheet that only closes has ×
/// at its top left; one that also confirms has ✓ at its top right as well. From iOS 26
/// they take the system's close and confirm roles; before it, they are the same buttons
/// with the same symbols, drawn as the bar draws any.
enum SheetButtonStrings {
    static let close = String(localized: "common.close")
}

/// × at a sheet's top left (`.cancellationAction`). VoiceOver reads 「閉じる」.
struct SheetCloseButton: View {
    let action: () -> Void

    var body: some View {
        if #available(iOS 26.0, *) {
            Button(role: .close, action: action) { label }
        } else {
            Button(action: action) { label }
        }
    }

    private var label: some View {
        Label(SheetButtonStrings.close, systemImage: "xmark").labelStyle(.iconOnly)
    }
}

/// ✓ at a sheet's top right (`.confirmationAction`), for the one thing the sheet is for.
/// VoiceOver reads its `title`.
struct SheetConfirmButton: View {
    let title: String
    let action: () -> Void

    var body: some View {
        if #available(iOS 26.0, *) {
            Button(role: .confirm, action: action) { label }
        } else {
            Button(action: action) { label }
        }
    }

    private var label: some View {
        Label(title, systemImage: "checkmark").labelStyle(.iconOnly)
    }
}
