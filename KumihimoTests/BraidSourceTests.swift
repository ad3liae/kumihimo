import Foundation
import Testing
@testable import Kumihimo

/// Task 070: **the step animation and the notes name the book by its published
/// title** — 『かわいい組ひもの教科書』 and its pages, for every braid but 内記組, whose
/// hands are 『うつくしい組ひもと小物のレシピ』's (Task 131).
struct BraidSourceTests {
    /// The textbook's pages for each braid's steps (Tasks 066–069).
    private static let textbookPages: [String: ClosedRange<Int>] = [
        "yatsu-kongo-s-8": 37...37,
        "yatsu-kongo-z-8": 36...36,
        "yatsu-kongo-gaeshi-8": 38...39,
        "maru-yotsu-4": 52...52,
        "maru-genji-16": 94...95,
        "hira-genji-16": 96...97,
        "kaku-yatsu-8": 58...59,
        "edo-yatsu-8": 64...65,
        "yatsuse-8": 66...67,
        "kara-yatsu-8": 60...61,
        "kawari-kara-yatsu-8": 62...63,
        "kusari-tsunagi-8": 54...55,
        "yatsu-tsukushi-8": 56...57,
        "edo-genji-12": 74...75,
        "juni-hirakara-12": 72...73,
        "ayasugi-12": 76...77,
        "juni-kongo-s-12": 41...41,
        "juni-kongo-z-12": 40...40,
        "juni-kongo-gaeshi-12": 42...43,
        "juroku-kongo-s-16": 45...45,
        "juroku-kongo-z-16": 44...44,
        "juroku-kongo-gaeshi-16": 46...47,
        "jyuroku-kongo-nejiri-16": 88...88,
        "jyuroku-kongo-nejiri-s-16": 89...89,
    ]
    /// The recipe book's, for those whose hands are its own.
    private static let recipeBookPages: [String: ClosedRange<Int>] = ["marukara-16": 66...66, "hirakara-16": 67...67, "naiki-16": 68...69]

    /// The names this repository has called the books by, never shown.
    private static let internalNames = ["bookA", "bookC", "book A", "book C", "組ひもディスクの本", "レシピ本"]

    @Test func everyRecipeCitesItsBookAtItsPages() {
        #expect(Set(BraidMethodCatalog.recipes.map(\.id))
                == Set(Self.textbookPages.keys).union(Self.recipeBookPages.keys))
        for recipe in BraidMethodCatalog.recipes {
            let recipes = Self.recipeBookPages[recipe.id]
            #expect(recipe.source?.book == (recipes == nil ? .textbook : .recipeBook), "\(recipe.id)")
            #expect(recipe.source?.pages == recipes ?? Self.textbookPages[recipe.id], "\(recipe.id)")
        }
    }

    /// The published titles (`docs/sources.md`).
    @Test func theBooksAreCalledByTheirTitles() {
        #expect(BraidBook.textbook.title == "かわいい組ひもの教科書")
        #expect(BraidBook.recipeBook.title == "うつくしい組ひもと小物のレシピ")
        #expect(BraidBook.kumihimoOnTheDisk.title == "ディスクで組紐、はじめませんか")
    }

    /// 「出典：『かわいい組ひもの教科書』p.94–95」 for a spread, 「p.52」 for a page.
    /// (The detail's narrow column broke it between its parts, and VoiceOver read it
    /// there; both went with the detail, Task 116.)
    @Test func theLineUnderTheStepsNamesTheBookAndItsPages() {
        #expect(BraidStepsStrings.source(BraidSource(book: .textbook, pages: 94...95))
                == "出典：『かわいい組ひもの教科書』p.94–95")
        #expect(BraidStepsStrings.source(BraidSource(book: .textbook, page: 52))
                == "出典：『かわいい組ひもの教科書』p.52")
    }

    /// **No notice uses a name of this repository's for a book**, and 「教科書」
    /// appears only inside the book's full title.
    @Test(arguments: BraidPresetCatalog.presets)
    func noNoticeUsesAnInternalName(preset: BraidPreset) {
        let notice = preset.prototypeNotice
        for name in Self.internalNames {
            #expect(!notice.contains(name), "\(preset.id.rawValue): \(name)")
        }
        let withoutTheTitle = notice.replacingOccurrences(of: "『\(BraidBook.textbook.title)』", with: "")
        #expect(!withoutTheTitle.contains("教科書"), "\(preset.id.rawValue)")
    }

    /// **Every notice cites what the step animation does**: the same book and pages.
    @Test(arguments: BraidPresetCatalog.presets)
    func aNoticeCitesTheRecipesSource(preset: BraidPreset) throws {
        let recipe = try #require(BraidMethodCatalog.recipe(for: preset.id))
        let source = try #require(recipe.source)
        #expect(preset.prototypeNotice.contains(BraidStepsStrings.citation(source)),
                "\(preset.id.rawValue)")
    }
}
