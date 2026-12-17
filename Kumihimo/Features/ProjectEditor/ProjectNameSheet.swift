import SwiftUI

struct ProjectNameSheet: View {
    let title: String
    /// Why it is asked now, where that is not plain.
    var note: String?
    @Binding var name: String
    @Binding var showsSaveError: Bool
    let isSaving: Bool
    let cancel: () -> Void
    let save: () -> Void
    let retry: () -> Void

    @FocusState private var isNameFocused: Bool

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    TextField(ProjectEditorStrings.projectName, text: $name)
                        .textInputAutocapitalization(.sentences)
                        .submitLabel(.done)
                        .focused($isNameFocused)
                        .onSubmit {
                            if isNameValid && !isSaving {
                                save()
                            }
                        }
                } footer: {
                    if let note { Text(note) }
                }
            }
            .navigationTitle(title)
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                // × to give it up, ✓ to save (Task 115): the one sheet with something to confirm.
                ToolbarItem(placement: .cancellationAction) {
                    SheetCloseButton(action: cancel)
                        .disabled(isSaving)
                }
                ToolbarItem(placement: .confirmationAction) {
                    SheetConfirmButton(title: ProjectEditorStrings.save, action: save)
                        .disabled(!isNameValid || isSaving)
                }
            }
            .onAppear { isNameFocused = true }
        }
        .interactiveDismissDisabled(isSaving)
        .alert(ProjectEditorStrings.saveErrorTitle, isPresented: $showsSaveError) {
            Button(ProjectEditorStrings.dismiss, role: .cancel) {}
            Button(ProjectEditorStrings.retry, action: retry)
        } message: {
            Text(ProjectEditorStrings.saveErrorMessage)
        }
    }

    private var isNameValid: Bool {
        !name.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }
}
