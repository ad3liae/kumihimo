import Foundation
import SwiftData

@Model
final class KumihimoProject {
    static let defaultName = String(localized: "project.defaultName")
    /// **What is written where a braid's name would be, the same in every language**
    /// (Task 118, `BraidPreset.savedName`); the screens say `undecidedBraidDisplayName`.
    static let undecidedBraidName = "組み方未選択"
    static let undecidedBraidDisplayName = String(localized: "project.undecidedBraid")

    @Attribute(.unique) var id: UUID
    var name: String
    var braidTypeName: String
    /// **The braid, by its recipe's identifier.**
    ///
    /// `originalName` keeps the column the older builds wrote, so existing saves
    /// open untouched; what changed is what the name says it holds. Read it through
    /// `BraidSavedBraid`, never directly.
    @Attribute(originalName: "selectedBraidPresetID") var selectedBraidRecipeID: String?
    var threadCount: Int
    /// **The stand, by its kind's raw value** (Task 058). Read it through
    /// `standKind`.
    ///
    /// The default is what lets a save written before there was a stand to choose
    /// — one with no such column — open on a round stand, which is what every
    /// braid it could have named was set up on.
    private var standKindRawValue: String = BraidStandKind.round.rawValue
    private var threadAssignmentsData: Data = Data()
    var thumbnailData: Data?
    /// **How far it has been braided** (Task 108). Read it through `braidingProgress`.
    /// The defaults are what a save written before there was a count opens with: not
    /// begun.
    private var braidedDans: Int = 0
    private var braidedHands: Int = 0
    var createdAt: Date
    var updatedAt: Date

    init(
        id: UUID = UUID(),
        name: String,
        braidTypeName: String = undecidedBraidName,
        selectedBraidRecipeID: String? = nil,
        threadCount: Int,
        standKind: BraidStandKind = .round,
        threadAssignments: [ThreadAssignment]? = nil,
        thumbnailData: Data? = nil,
        createdAt: Date = .now,
        updatedAt: Date = .now
    ) {
        self.id = id
        self.name = Self.validName(name)
        self.braidTypeName = braidTypeName
        self.selectedBraidRecipeID = selectedBraidRecipeID
        self.threadCount = max(1, threadCount)
        self.standKindRawValue = standKind.rawValue
        self.threadAssignmentsData = Self.encodeAssignments(
            threadAssignments ?? Self.defaultAssignments(count: max(1, threadCount))
        )
        self.thumbnailData = thumbnailData
        self.createdAt = createdAt
        self.updatedAt = updatedAt
    }

    /// The stand this project is braided on. **A value this build does not know
    /// reads as round**, the same as a save that has none.
    var standKind: BraidStandKind {
        get { BraidStandKind(rawValue: standKindRawValue) ?? .round }
        set { standKindRawValue = newValue.rawValue }
    }

    var braidingProgress: BraidingProgress {
        get { BraidingProgress(dans: braidedDans, hands: braidedHands) }
        set {
            braidedDans = newValue.dans
            braidedHands = newValue.hands
        }
    }

    var threadAssignments: [ThreadAssignment] {
        get {
            (try? validatedThreadAssignments()) ?? []
        }
        set {
            threadAssignmentsData = Self.encodeAssignments(newValue)
        }
    }

    func validatedThreadAssignments() throws -> [ThreadAssignment] {
        guard threadCount > 0 else {
            throw KumihimoProjectDataError.invalidThreadAssignments
        }

        let assignments: [ThreadAssignment]
        do {
            assignments = try JSONDecoder().decode(
                [ThreadAssignment].self,
                from: threadAssignmentsData
            )
        } catch {
            throw KumihimoProjectDataError.invalidThreadAssignments
        }

        let sortedAssignments = assignments.sorted { $0.position < $1.position }
        guard
            sortedAssignments.count == threadCount,
            sortedAssignments.map(\.position) == Array(1...threadCount),
            sortedAssignments.allSatisfy({ ThreadColorCatalog.contains($0.colorID) })
        else {
            throw KumihimoProjectDataError.invalidThreadAssignments
        }
        return sortedAssignments
    }

    /// The recipe this project names, or `nil` when this build has no such recipe.
    var braidRecipe: BraidRecipe? {
        selectedBraidRecipeID.flatMap(BraidSavedBraid.recipe(fromSaved:))
    }

    /// The preset the screens should show as chosen.
    var braidPresetID: BraidPresetID? {
        selectedBraidRecipeID.flatMap(BraidSavedBraid.preset(fromSaved:))
    }

    /// What the braid is called on the screen: its own name in the app's language, and
    /// for one this build does not have, the name it was saved with.
    var braidDisplayName: String {
        guard selectedBraidRecipeID != nil else { return Self.undecidedBraidDisplayName }
        return braidPresetID.flatMap(BraidPresetCatalog.preset(for:))?.displayName ?? braidTypeName
    }

    private static func validName(_ name: String) -> String {
        let trimmedName = name.trimmingCharacters(in: .whitespacesAndNewlines)
        return trimmedName.isEmpty ? defaultName : trimmedName
    }

    private static func defaultAssignments(count: Int) -> [ThreadAssignment] {
        (1...count).map {
            ThreadAssignment(position: $0, colorID: ThreadColorCatalog.defaultColor.id)
        }
    }

    /// **A colour is written with the ID it has now** (Task 063): a project that
    /// opened with one of the twelve former IDs is saved with the one it is read
    /// as, and reads back the same colour.
    private static func encodeAssignments(_ assignments: [ThreadAssignment]) -> Data {
        let current = assignments.map {
            ThreadAssignment(position: $0.position, colorID: ThreadColorCatalog.currentID(for: $0.colorID))
        }
        return (try? JSONEncoder().encode(current)) ?? Data()
    }
}

enum KumihimoProjectDataError: Error, Equatable {
    case invalidThreadAssignments
}
