import Foundation
import Testing
@testable import Kumihimo

/// Task 118: the app in English.
struct EnglishWordsTests {
    // MARK: Whatever language the tests run in

    /// **Nothing is left untranslated**: the two languages have the same words in the
    /// app as built, where one with no English would be missing, and no Japanese is left
    /// in the English but the books' own titles.
    @Test func everyWordHasItsEnglish() throws {
        let (japanese, english) = (try words("ja"), try words("en"))
        #expect(japanese.count > 200)
        #expect(Set(japanese.keys).symmetricDifference(english.keys) == [])
        for (key, word) in english {
            #expect(!word.isEmpty, "\(key)")
            if !key.hasPrefix("book.") {
                #expect(word.range(of: "[\\p{Han}\\p{Hiragana}\\p{Katakana}]", options: .regularExpression) == nil, "\(key): \(word)")
            }
        }
        #expect(try words("ja", "InfoPlist")["CFBundleDisplayName"] == "組ひも")
        #expect(try words("en", "InfoPlist")["CFBundleDisplayName"] == "Kumihimo")
    }

    /// **A device in neither language reads English**: the system falls back to the app's
    /// development region, which the target sets apart from the catalogue's Japanese.
    @Test func anotherLanguageFallsBackToEnglish() {
        #expect(Bundle.main.developmentLocalization == "en")
    }

    /// **What a project is saved under is the Japanese name in every language**, as the
    /// projects saved before there was an English have it, so that they open in both.
    @Test func aProjectIsSavedUnderTheJapaneseName() throws {
        let japanese = try words("ja")
        for preset in BraidPresetCatalog.presets {
            #expect(preset.savedName == japanese["braid.\(preset.id.rawValue).name"], "\(preset.id.rawValue)")
        }
        #expect(KumihimoProject.undecidedBraidName == japanese["project.undecidedBraid"])
    }

    /// A language's words as the app carries them, by their keys: the plain ones, and those
    /// that change with a number by the form for many.
    private func words(_ language: String, _ table: String = "Localizable") throws -> [String: String] {
        let folder = try #require(Bundle.main.url(forResource: language, withExtension: "lproj"))
        func read(_ name: String) throws -> [String: Any]? {
            guard let data = try? Data(contentsOf: folder.appending(path: name)) else { return nil }
            return try PropertyListSerialization.propertyList(from: data, format: nil) as? [String: Any]
        }
        var words = try #require(try read("\(table).strings") as? [String: String])
        for (key, entry) in try read("\(table).stringsdict") ?? [:] {
            let forms = try #require(entry as? [String: Any])
            words[key] = forms.values
                .compactMap { ($0 as? [String: String])?["other"] ?? $0 as? String }
                .sorted().joined(separator: " ")
        }
        return words
    }

    // MARK: In English only

    /// A round of each braid whose moves say something no other's do.
    private static let moves: [(String, [String])] = [
        ("yatsu-kongo-s-8", [
            "Move the thread at 5 counterclockwise to the spot beside 2",
            "Move the thread at 1 counterclockwise to the spot beside 6",
            "Move the thread at 3 counterclockwise to the spot beside 8",
            "Move the thread at 7 counterclockwise to the spot beside 4",
        ]),
        ("maru-genji-16", [
            "Move the leftmost and rightmost South threads to the center of North (left hand, right hand)",
            "Move the leftmost and rightmost North threads to the center of South (left hand, right hand)",
            "Move the farthest and nearest East threads to the center of West (right hand, left hand)",
            "Move the farthest and nearest West threads to the center of East (right hand, left hand)",
        ]),
        ("edo-yatsu-8", [
            "Move the thread at 1 clockwise to the spot beside 3",
            "Move the thread at 7 clockwise to 1",
            "Move the thread at 5 clockwise to 7",
            "Move the thread at 3 clockwise to 5",
            "Slide the thread at 1 clockwise by one spot",
            "Move the thread at 2 counterclockwise to the spot beside 8",
            "Move the thread at 4 counterclockwise to 2",
            "Move the thread at 6 counterclockwise to 4",
            "Move the thread at 8 counterclockwise to 6",
            "Slide the thread at 2 counterclockwise by one spot",
        ]),
        ("yatsuse-8", [
            "Slide the threads at 3 and 7 counterclockwise by one spot",
            "Move the thread at 1 clockwise to 3",
            "Move the thread at 5 clockwise to 7",
            "Move the thread at the spot beside 3 clockwise to 5",
            "Move the thread at the spot beside 7 clockwise to 1",
            "Slide the threads at 4 and 8 clockwise by one spot",
            "Move the thread at 2 counterclockwise to 8",
            "Move the thread at 6 counterclockwise to 4",
            "Move the thread at the spot beside 4 counterclockwise to 2",
            "Move the thread at the spot beside 8 counterclockwise to 6",
        ]),
        ("kara-yatsu-8", [
            "Move the thread at 1 clockwise to the spot beside 4",
            "Move the thread at 2 counterclockwise to the spot beside 7",
            "Move the thread at 5 clockwise to the spot beside 8",
            "Move the thread at 6 counterclockwise to the spot beside 3",
            "Move the thread at 3 clockwise to 5, and the thread at 8 counterclockwise to 6",
            "Move the thread at 4 counterclockwise to 2, and the thread at 7 clockwise to 1",
            "Slide the threads at 2 and 6 clockwise and the threads at 1 and 5 counterclockwise by one spot",
        ]),
        // 唐八つ組's, the fifth and the sixth the other way about (Task 134).
        ("kawari-kara-yatsu-8", [
            "Move the thread at 1 clockwise to the spot beside 4",
            "Move the thread at 2 counterclockwise to the spot beside 7",
            "Move the thread at 5 clockwise to the spot beside 8",
            "Move the thread at 6 counterclockwise to the spot beside 3",
            "Move the thread at 4 counterclockwise to 2, and the thread at 7 clockwise to 1",
            "Move the thread at 3 clockwise to 5, and the thread at 8 counterclockwise to 6",
            "Slide the threads at 2 and 6 clockwise and the threads at 1 and 5 counterclockwise by one spot",
        ]),
        ("yatsu-tsukushi-8", [
            "Move the North thread to South, and the South thread to North (clockwise, at the same time)",
            "Move the West thread to East, and the East thread to West (counterclockwise, at the same time)",
            "Move the North thread to South, and the South thread to North (clockwise, at the same time)",
            "Move the West thread to East, and the East thread to West (counterclockwise, at the same time)",
            "Move the Northwest thread to Southeast, and the Southeast thread to Northwest (clockwise, at the same time)",
            "Move the Southwest thread to Northeast, and the Northeast thread to Southwest (counterclockwise, at the same time)",
        ]),
        ("edo-genji-12", [
            "Move the leftmost and rightmost South threads to the center of North (left hand, right hand)",
            "Move the leftmost and rightmost North threads to the left and right ends of South (left hand, right hand)",
            "Move the farthest and nearest East threads to the center of West (right hand, left hand)",
            "Move the farthest and nearest West threads to the center of East (right hand, left hand)",
        ]),
        ("juni-hirakara-12", [
            "Move the second-from-left North thread to the near end of East, and the second-from-right North thread to the near end of West (right hand, left hand; left hand on top)",
            "Move the second-from-right South thread to the far end of West, and the second-from-left South thread to the far end of East (left hand, right hand; right hand on top)",
            "Move the second-from-near West thread to the left end of North, and the second-from-near East thread to the right end of North (left hand, right hand)",
            "Move the middle West thread to the left end of South, and the middle East thread to the right end of South (left hand, right hand)",
        ]),
        ("ayasugi-12", (0..<3).flatMap { _ in [
            "Move the leftmost North thread to the center of South, and the rightmost South thread to the center of North (clockwise, at the same time)",
            "Move the rightmost North thread to the center of South, and the leftmost South thread to the center of North (counterclockwise, at the same time)",
        ] }),
        ("juni-kongo-s-12", [
            "Move the thread at 7 counterclockwise to the spot beside 2, and the thread at 1 counterclockwise to the spot beside 8",
            "Move the thread at 5 counterclockwise to the spot beside 12, and the thread at 11 counterclockwise to the spot beside 6",
            "Move the thread at 9 counterclockwise to the spot beside 4, and the thread at 3 counterclockwise to the spot beside 10",
        ]),
        ("juroku-kongo-s-16", [
            "Move the thread at 9 counterclockwise to the spot beside 2, and the thread at 1 counterclockwise to the spot beside 10",
            "Move the thread at 7 counterclockwise to the spot beside 16, and the thread at 15 counterclockwise to the spot beside 8",
            "Move the thread at 5 counterclockwise to the spot beside 14, and the thread at 13 counterclockwise to the spot beside 6",
            "Move the thread at 3 counterclockwise to the spot beside 12, and the thread at 11 counterclockwise to the spot beside 4",
        ]),
        ("marukara-16", [
            "Move the second-from-left North thread to the far end of East, and the second-from-right South thread to the near end of West (clockwise, at the same time)",
            "Move the middle East thread to the right end of South, and the middle West thread to the left end of North (clockwise, at the same time)",
            "Move the second-from-right North thread to the far end of West, and the second-from-left South thread to the near end of East (counterclockwise, at the same time)",
            "Move the middle East thread to the right end of North, and the middle West thread to the left end of South (counterclockwise, at the same time)",
        ]),
        ("hirakara-16", [
            "Move the second-from-left North thread to the near end of East, and the second-from-right North thread to the near end of West (right hand, left hand; left hand on top)",
            "Move the second-from-right South thread to the far end of West, and the second-from-left South thread to the far end of East (left hand, right hand; right hand on top)",
            "Move the third-from-near West thread to the left end of North, and the third-from-near East thread to the right end of North (left hand, right hand)",
            "Move the middle West thread to the left end of South, and the middle East thread to the right end of South (left hand, right hand)",
        ]),
        ("naiki-16", [
            "Move the thread at 1 clockwise to the spot beside 3, and the thread at 9 clockwise to the spot beside 11",
            "Move the thread at 3 clockwise to the spot beside 5, and the thread at 11 clockwise to the spot beside 13",
            "Move the thread at 5 clockwise to the spot beside 7, and the thread at 13 clockwise to the spot beside 15",
            "Move the thread at 15 clockwise to 1, and the thread at 7 clockwise to 9",
            "Move the thread at 2 counterclockwise to the spot beside 16, and the thread at 10 counterclockwise to the spot beside 8",
            "Move the thread at 16 counterclockwise to the spot beside 14, and the thread at 8 counterclockwise to the spot beside 6",
            "Move the thread at 14 counterclockwise to the spot beside 12, and the thread at 6 counterclockwise to the spot beside 4",
            "Move the thread at 4 counterclockwise to 2, and the thread at 12 counterclockwise to 10",
        ]),
    ]

    /// **Every move of a round, as it is read beside the stand.** Run with
    /// `-testLanguage en -testRegion US`; skipped in Japanese, whose sentences
    /// `BraidStepStageTests` has.
    @Test(.enabled(if: Bundle.main.preferredLocalizations.first == "en"), arguments: moves)
    func everyMoveReadsInEnglish(braid: String, moves: [String]) throws {
        let recipe = try #require(BraidMethodCatalog.recipes.first { $0.id == braid })
        let stand = try #require(BraidMethodCatalog.stand(for: recipe))
        let stage = try #require(BraidStepStage(recipe: recipe, stand: stand))
        let round = (0..<stage.stepCount).map { stage.stations(ofStep: $0) }
        #expect(round.filter { !$0.isSetting }.map(\.sentence) == moves)
        // A dan that ends in the starting form has nothing to line up.
        let linesUp = !round.contains(where: \.endsInTheStartingForm)
        #expect(round.filter(\.isSetting).map(\.sentence) == (linesUp ? ["Line up the threads"] : []))
        #expect([BraidingStrings.dan(12), BraidingStrings.separator, BraidStepsStrings.count(3, of: 4)]
            == ["Round 12", "·", "Move 3 of 4"])
    }

    /// Task 121: **a stand's name begins with a capital on its button, and nowhere else.**
    @Test(.enabled(if: Bundle.main.preferredLocalizations.first == "en"))
    func aStandIsCapitalOnItsButtonOnly() {
        #expect(BraidStandKind.allCases.map(ProjectEditorStrings.standLabel) == ["Marudai", "Kakudai"])
        #expect(BraidStandKind.allCases.map(ProjectEditorStrings.standName) == ["marudai", "kakudai"])
    }
}
