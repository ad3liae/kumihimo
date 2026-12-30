import Foundation

/// **What a braid's section is, said as data**: nothing drawn reads it — the
/// solid and the card take their shape and their turn from the solved outline
/// (`BraidSolidLayout`).
enum BraidCrossSectionProfile: Equatable, Sendable {
    case round
    /// 角八つ組 (Task 102).
    case square
    case flat(widthToThicknessRatio: Float)
}

enum BraidVerificationLevel: Int, Comparable, Sendable {
    case movementRules = 1
    case referenceSurface = 2
    case physicalSamples = 3

    static func < (lhs: Self, rhs: Self) -> Bool { lhs.rawValue < rhs.rawValue }
}

struct BraidPreset: Identifiable, Equatable, Sendable {
    let id: BraidPresetID
    /// **What a saved project writes beside the braid's key, the same in every
    /// language** (Task 118): the Japanese name, as every project saved until now has
    /// it. A project saved in one language opens in the other. Never shown for a braid
    /// the app has — `displayName` is.
    let savedName: String
    /// What the braid is called on the screen, in the app's language: its Japanese
    /// name, in English written in Roman letters.
    let displayName: String
    /// **What that name means, said small under it** (Task 118): "Round 4-strand" under
    /// "Maru Yotsu". `nil` in Japanese, whose name says it.
    var gloss: String?
    let supportedThreadCounts: Set<Int>
    let crossSectionProfile: BraidCrossSectionProfile
    let verificationLevel: BraidVerificationLevel
    /// What has and has not been checked about this braid's picture. **Carried by
    /// the preset** so a view does not have to know which braid it is showing.
    let prototypeNotice: String

    func supports(threadCount: Int) -> Bool {
        supportedThreadCounts.contains(threadCount)
    }

    /// The kind of stand this braid is set up on, **read off its recipe's stand**
    /// rather than written on the preset (Task 058). `nil` for a preset with no
    /// recipe, which no stand offers.
    var standKind: BraidStandKind? {
        BraidMethodCatalog.recipe(for: id)
            .flatMap(BraidMethodCatalog.stand(for:))?
            .kind
    }

    func supports(standKind: BraidStandKind) -> Bool {
        self.standKind == standKind
    }

    /// How many threads the braid is made with, off its recipe. `nil` with none.
    var threadCount: Int? {
        BraidMethodCatalog.recipe(for: id)?.colouring.count
    }

    /// What kind of cord the braid comes out as. **Read off what a cut across it is
    /// and whether the solved section goes round**, not written braid by braid
    /// (Task 107): a flat cut that goes round along the braid is a twisted cord, and
    /// a round one that does is still a round cord.
    var cordShape: BraidCordShape {
        switch crossSectionProfile {
        case .round: .round
        case .square: .square
        case .flat:
            BraidMethodCatalog.recipe(for: id).flatMap(BraidSilkLibrary.section(for:))
                .map { $0.turn == 0 ? .flat : .twistedFlat } ?? .flat
        }
    }
}

/// A finished cord, as a person choosing a braid tells one from another.
enum BraidCordShape: Equatable, Sendable {
    case round
    case flat
    case square
    case twistedFlat
}

extension BraidPresetID {
    static let maruGenji16 = BraidPresetID(rawValue: "maru-genji-16")
    static let hiraGenji16 = BraidPresetID(rawValue: "hira-genji-16")
    static let yatsuKongoS8 = BraidPresetID(rawValue: "yatsu-kongo-s-8")
    static let yatsuKongoZ8 = BraidPresetID(rawValue: "yatsu-kongo-z-8")
    static let yatsuKongoGaeshi8 = BraidPresetID(rawValue: "yatsu-kongo-gaeshi-8")
    static let maruYotsu4 = BraidPresetID(rawValue: "maru-yotsu-4")
    static let kakuYatsu8 = BraidPresetID(rawValue: "kaku-yatsu-8")
    static let edoYatsu8 = BraidPresetID(rawValue: "edo-yatsu-8")
    static let yatsuse8 = BraidPresetID(rawValue: "yatsuse-8")
    static let karaYatsu8 = BraidPresetID(rawValue: "kara-yatsu-8")
    static let kawariKaraYatsu8 = BraidPresetID(rawValue: "kawari-kara-yatsu-8")
    static let kusariTsunagi8 = BraidPresetID(rawValue: "kusari-tsunagi-8")
    static let yatsuTsukushi8 = BraidPresetID(rawValue: "yatsu-tsukushi-8")
    static let edoGenji12 = BraidPresetID(rawValue: "edo-genji-12")
    static let juniHirakara12 = BraidPresetID(rawValue: "juni-hirakara-12")
    static let ayasugi12 = BraidPresetID(rawValue: "ayasugi-12")
    static let juniKongoS12 = BraidPresetID(rawValue: "juni-kongo-s-12")
    static let juniKongoZ12 = BraidPresetID(rawValue: "juni-kongo-z-12")
    static let juniKongoGaeshi12 = BraidPresetID(rawValue: "juni-kongo-gaeshi-12")
    static let jurokuKongoS16 = BraidPresetID(rawValue: "juroku-kongo-s-16")
    static let jurokuKongoZ16 = BraidPresetID(rawValue: "juroku-kongo-z-16")
    static let jurokuKongoGaeshi16 = BraidPresetID(rawValue: "juroku-kongo-gaeshi-16")
    static let jurokuKongoNejiriZ16 = BraidPresetID(rawValue: "jyuroku-kongo-nejiri-16")
    static let jurokuKongoNejiriS16 = BraidPresetID(rawValue: "jyuroku-kongo-nejiri-s-16")
    static let naiki16 = BraidPresetID(rawValue: "naiki-16")
    static let marukara16 = BraidPresetID(rawValue: "marukara-16")
    static let hirakara16 = BraidPresetID(rawValue: "hirakara-16")
}

enum BraidPresetCatalog {
    /// A gloss, or `nil` where the catalogue's is empty: Japanese has none.
    private static func gloss(_ words: String) -> String? { words.isEmpty ? nil : words }

    /// **Where the steps are from, and what the solid is**: a shape worked out, not
    /// a photograph's (Task 098). What it does not say is how tight the braider
    /// pulls.
    ///
    /// The steps are the textbook's but for `book`'s (内記組, Task 131).
    /// `nameFrom` is the book and page a braid's name is from, when the textbook
    /// prints the braid under another (Task 104). `solid` says what was solved
    /// for, where the silks were not all pulled alike (Task 110). `threadsFrom` is the
    /// book and page whose threads and weights those are (Task 126). `fittedTo` is the book by
    /// whose photographs a dan's length and its turn were settled (Task 139).
    private static func notice(
        in book: BraidBook = .textbook, pages: String, nameFrom name: (book: BraidBook, page: String)? = nil,
        threadsFrom threads: (book: BraidBook, page: String)? = nil,
        solid: String = String(localized: "notice.solid.alike"), fittedTo photographs: BraidBook? = nil
    ) -> String {
        let steps = String(localized: "notice.steps \(book.title) \(pages)")
        let named = name.map { String(localized: "notice.name \($0.book.title) \($0.page)") }
        let hung = threads.map { String(localized: "notice.threads \($0.book.title) \($0.page)") }
        let fitted = photographs.map { String(localized: "notice.fitted \($0.title)") }
        return [named, hung, solid, fitted].compactMap { $0 }
            .reduce(steps) { String(localized: "notice.joined \($0) \($1)") }
    }

    static let maruGenji = BraidPreset(
        id: .maruGenji16,
        savedName: "丸源氏",
        displayName: String(localized: "braid.maru-genji-16.name"),
        gloss: gloss(String(localized: "braid.maru-genji-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .round,
        verificationLevel: .physicalSamples,
        prototypeNotice: notice(pages: String(localized: "braid.maru-genji-16.pages"))
    )

    static let hiraGenji = BraidPreset(
        id: .hiraGenji16,
        savedName: "平源氏",
        displayName: String(localized: "braid.hira-genji-16.name"),
        gloss: gloss(String(localized: "braid.hira-genji-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .flat(widthToThicknessRatio: 6),
        verificationLevel: .referenceSurface,
        prototypeNotice: notice(pages: String(localized: "braid.hira-genji-16.pages"))
    )

    /// The eight-bobbin braids, S and Z.
    ///
    /// **The notice names the book by its title** (Task 070): the tables are the
    /// textbook's p.37 and p.36 (Task 053), and book C Fig.129 prints the same Z,
    /// which the notice does not say.
    static let yatsuKongoS = BraidPreset(
        id: .yatsuKongoS8,
        savedName: "八つ金剛S",
        displayName: String(localized: "braid.yatsu-kongo-s-8.name"),
        gloss: gloss(String(localized: "braid.yatsu-kongo-s-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.yatsu-kongo-s-8.pages"))
    )

    static let yatsuKongoZ = BraidPreset(
        id: .yatsuKongoZ8,
        savedName: "八つ金剛Z",
        displayName: String(localized: "braid.yatsu-kongo-z-8.name"),
        gloss: gloss(String(localized: "braid.yatsu-kongo-z-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.yatsu-kongo-z-8.pages"))
    )

    /// 八つ金剛返し組 (Task 113): S and Z by turns, six dan each. Taken out with the
    /// braids not yet solved (Task 098) and back with its shape (Task 112).
    static let yatsuKongoGaeshi = BraidPreset(
        id: .yatsuKongoGaeshi8,
        savedName: "八つ金剛返し",
        displayName: String(localized: "braid.yatsu-kongo-gaeshi-8.name"),
        gloss: gloss(String(localized: "braid.yatsu-kongo-gaeshi-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.yatsu-kongo-gaeshi-8.pages"))
    )

    /// 丸四つ組 (Task 054), the first braid of four threads. **Read off book A
    /// p.56's picture**, which prints each step's two threads, one to a hand,
    /// and not which goes first; book C has no figure of it. **The notice cites
    /// the textbook's p.52 alone** (Task 070), which moves the two 「同時に」.
    static let maruYotsu = BraidPreset(
        id: .maruYotsu4,
        savedName: "丸四つ",
        displayName: String(localized: "braid.maru-yotsu-4.name"),
        gloss: gloss(String(localized: "braid.maru-yotsu-4.gloss")),
        supportedThreadCounts: [4],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.maru-yotsu-4.pages"))
    )

    /// 角八つ組 (Task 102), the first braid with corners. **`.movementRules`**,
    /// as for the other braids whose hands are the textbook's and whose solid
    /// has been held against the books' photographs only
    /// (`docs/tasks/101-kaku-yatsu-from-silks.md`), not against a braid in the
    /// hand.
    static let kakuYatsu = BraidPreset(
        id: .kakuYatsu8,
        savedName: "角八つ",
        displayName: String(localized: "braid.kaku-yatsu-8.name"),
        gloss: gloss(String(localized: "braid.kaku-yatsu-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .square,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.kaku-yatsu-8.pages"))
    )

    /// 江戸八つ組 (Task 123). Taken out with the braids not yet solved (Task 098)
    /// and back with its shape. **`.round`**: a cut across the solved shape is a
    /// little oval (3.35 D by 3.69 D at its widest, Task 123), round enough to be
    /// called round, as the books' photographs of it are.
    static let edoYatsu = BraidPreset(
        id: .edoYatsu8,
        savedName: "江戸八つ",
        displayName: String(localized: "braid.edo-yatsu-8.name"),
        gloss: gloss(String(localized: "braid.edo-yatsu-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.edo-yatsu-8.pages"))
    )

    /// 八つ瀬組 (Task 124). **`.flat`**: a cut across the solved shape is 5.41 D by
    /// 2.48 D, and the textbook's photographs show a flat cord, about 2.0 to 2.4 times as
    /// wide as it is thick. Its silks are all pulled alike: the hands alone make it
    /// flat.
    static let yatsuse = BraidPreset(
        id: .yatsuse8,
        savedName: "八つ瀬",
        displayName: String(localized: "braid.yatsuse-8.name"),
        gloss: gloss(String(localized: "braid.yatsuse-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .flat(widthToThicknessRatio: 2.18),
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.yatsuse-8.pages"))
    )

    /// 唐八つ組 (Task 125). **`.flat`**: a cut across the solved shape is 5.05 D by 2.92 D
    /// (the textbook's 「断面が長方形の厚い平組」), thicker than 八つ瀬組's 5.41 by 2.48. Its
    /// silks are all pulled alike: the hands alone make it flat.
    static let karaYatsu = BraidPreset(
        id: .karaYatsu8,
        savedName: "唐八つ",
        displayName: String(localized: "braid.kara-yatsu-8.name"),
        gloss: gloss(String(localized: "braid.kara-yatsu-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .flat(widthToThicknessRatio: 1.73),
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.kara-yatsu-8.pages"))
    )

    /// 変わり唐八つ組 (Task 134): 唐八つ組 with its fifth and sixth hands the other way about.
    /// **`.flat`**: a cut across the solved shape is 4.76 D by 3.09 D, a little
    /// thicker than 唐八つ組's. Its silks are all pulled alike.
    static let kawariKaraYatsu = BraidPreset(
        id: .kawariKaraYatsu8,
        savedName: "変わり唐八つ",
        displayName: String(localized: "braid.kawari-kara-yatsu-8.name"),
        gloss: gloss(String(localized: "braid.kawari-kara-yatsu-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .flat(widthToThicknessRatio: 1.54),
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.kawari-kara-yatsu-8.pages"))
    )

    /// 鎖つなぎ組 (Task 133), which the textbook recommends to someone working a round stand for
    /// the first time. **`.round`**, as the book calls it, with the hollows and swellings of its
    /// eight lines of stitches.
    static let kusariTsunagi = BraidPreset(
        id: .kusariTsunagi8,
        savedName: "鎖つなぎ",
        displayName: String(localized: "braid.kusari-tsunagi-8.name"),
        gloss: gloss(String(localized: "braid.kusari-tsunagi-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.kusari-tsunagi-8.pages"))
    )

    /// 八つ土筆組 (Task 133), 鎖つなぎ組's neighbour in the textbook: the same stand, its upright and
    /// flat threads worked twice a dan.
    static let yatsuTsukushi = BraidPreset(
        id: .yatsuTsukushi8,
        savedName: "八つ土筆",
        displayName: String(localized: "braid.yatsu-tsukushi-8.name"),
        gloss: gloss(String(localized: "braid.yatsu-tsukushi-8.gloss")),
        supportedThreadCounts: [8],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.yatsu-tsukushi-8.pages"))
    )

    /// 江戸源氏組 (Task 126), the first braid of twelve threads since Task 098. **`.flat`**: a cut
    /// across the solved shape is 4.53 D by 2.68 D, the textbook's 「厚い平組」. Its four threads of
    /// 1面 and 3面 are four and a half times as thick as the others, and hang from 240 g where
    /// they hang from 100 g: the recipe book's materials (p.59), a little over half as much
    /// to a silk. **With every silk pulled alike the cord comes out flatter than the
    /// textbook's photograph of its edge** (Task 126), and the notice says what it was
    /// solved for.
    static let edoGenji = BraidPreset(
        id: .edoGenji12,
        savedName: "江戸源氏",
        displayName: String(localized: "braid.edo-genji-12.name"),
        gloss: gloss(String(localized: "braid.edo-genji-12.gloss")),
        supportedThreadCounts: [12],
        crossSectionProfile: .flat(widthToThicknessRatio: 1.69),
        verificationLevel: .movementRules,
        prototypeNotice: notice(
            pages: String(localized: "braid.edo-genji-12.pages"),
            threadsFrom: (book: .recipeBook, page: String(localized: "braid.edo-genji-12.threadPages")),
            solid: String(localized: "notice.solid.edoGenji")
        )
    )

    /// 十二平唐組 (Task 127). **`.flat`**: a cut across the solved shape is 5.88 D by 3.37 D.
    /// Its threads are all alike and pulled alike, so the notice is the common one.
    static let juniHirakara = BraidPreset(
        id: .juniHirakara12,
        savedName: "十二平唐",
        displayName: String(localized: "braid.juni-hirakara-12.name"),
        gloss: gloss(String(localized: "braid.juni-hirakara-12.gloss")),
        supportedThreadCounts: [12],
        crossSectionProfile: .flat(widthToThicknessRatio: 1.75),
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.juni-hirakara-12.pages"))
    )

    /// 綾杉組 (Task 128). **`.square`**: a cut across the solved shape is a square with a column of
    /// threads at each corner. The textbook calls the braid a thick flat one (「厚い平組」); its
    /// photographs show no edge to measure, and solved with every thread pulled alike it does
    /// not come out flat.
    static let ayasugi = BraidPreset(
        id: .ayasugi12,
        savedName: "綾杉",
        displayName: String(localized: "braid.ayasugi-12.name"),
        gloss: gloss(String(localized: "braid.ayasugi-12.gloss")),
        supportedThreadCounts: [12],
        crossSectionProfile: .square,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.ayasugi-12.pages"))
    )

    /// 十二金剛組 S and Z (Task 130), the last of the braids taken out in Task 098 to come back
    /// with their shape. **The identifiers and the saved names are the ones they had.**
    static let juniKongoS = BraidPreset(
        id: .juniKongoS12,
        savedName: "十二金剛S",
        displayName: String(localized: "braid.juni-kongo-s-12.name"),
        gloss: gloss(String(localized: "braid.juni-kongo-s-12.gloss")),
        supportedThreadCounts: [12],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.juni-kongo-s-12.pages"))
    )

    static let juniKongoZ = BraidPreset(
        id: .juniKongoZ12,
        savedName: "十二金剛Z",
        displayName: String(localized: "braid.juni-kongo-z-12.name"),
        gloss: gloss(String(localized: "braid.juni-kongo-z-12.gloss")),
        supportedThreadCounts: [12],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.juni-kongo-z-12.pages"))
    )

    /// 十二金剛返し組 (Task 140): S and Z by turns, six dan each, the textbook's p.42–43. **Nothing is
    /// fitted to a photograph**: a dan's length is 十二金剛組's (Task 138, 139), and its turn is as it was solved.
    static let juniKongoGaeshi = BraidPreset(
        id: .juniKongoGaeshi12,
        savedName: "十二金剛返し",
        displayName: String(localized: "braid.juni-kongo-gaeshi-12.name"),
        gloss: gloss(String(localized: "braid.juni-kongo-gaeshi-12.gloss")),
        supportedThreadCounts: [12],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.juni-kongo-gaeshi-12.pages"))
    )

    /// 十六金剛組 S and Z (Task 129), taken out with the braids not yet solved (Task 098) and back
    /// with their shape. **The identifiers and the saved names are the ones they had.** A dan's length
    /// and its turn are the recipe book's photographs' (p.20, Task 139), and the notice says so.
    static let jurokuKongoS = BraidPreset(
        id: .jurokuKongoS16,
        savedName: "十六金剛S",
        displayName: String(localized: "braid.juroku-kongo-s-16.name"),
        gloss: gloss(String(localized: "braid.juroku-kongo-s-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.juroku-kongo-s-16.pages"), fittedTo: .recipeBook)
    )

    static let jurokuKongoZ = BraidPreset(
        id: .jurokuKongoZ16,
        savedName: "十六金剛Z",
        displayName: String(localized: "braid.juroku-kongo-z-16.name"),
        gloss: gloss(String(localized: "braid.juroku-kongo-z-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.juroku-kongo-z-16.pages"), fittedTo: .recipeBook)
    )

    /// 十六金剛返し組 (Task 137): S and Z by turns, six dan each. **The steps are the textbook's alone**
    /// (追補1): the recipe book's p.64 turns another way, at one stitch. The recipe book is cited for its
    /// photographs only, as for S and Z (Task 139).
    static let jurokuKongoGaeshi = BraidPreset(
        id: .jurokuKongoGaeshi16,
        savedName: "十六金剛返し",
        displayName: String(localized: "braid.juroku-kongo-gaeshi-16.name"),
        gloss: gloss(String(localized: "braid.juroku-kongo-gaeshi-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.juroku-kongo-gaeshi-16.pages"), fittedTo: .recipeBook)
    )

    /// 十六金剛ねじり組 (Task 104), Z and S. **The name is the recipe book's**
    /// (p.65; the author, 2026-12-16), so the notice cites it beside the
    /// textbook's hands; the textbook's own name for the braid is kept off the
    /// screen (`docs/sources.md`).
    ///
    /// **`.flat`**: a cut across it is flat, 8.58 D by 3.75 D, and this says what
    /// a cut is. That the flat side goes round along the braid is the solved
    /// section's own turn, not another kind of cut.
    ///
    /// **Solved with its crossing threads (5, 6, 13, 14) pulled half as hard as
    /// the others**, the only braid whose silks are not all pulled alike. The
    /// author chose the half by the recipe book's photograph (p.20, Task 110); it
    /// is no evidence of how hard a real braid's threads are pulled. The notice
    /// says so in its place (`crossingThreadsPulledHalf`).
    static let jurokuKongoNejiriZ = BraidPreset(
        id: .jurokuKongoNejiriZ16,
        savedName: "十六金剛ねじりZ",
        displayName: String(localized: "braid.jyuroku-kongo-nejiri-16.name"),
        gloss: gloss(String(localized: "braid.jyuroku-kongo-nejiri-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .flat(widthToThicknessRatio: 2.29),
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.jyuroku-kongo-nejiri-16.pages"), nameFrom: nejirisName, solid: crossingThreadsPulledHalf)
    )

    static let jurokuKongoNejiriS = BraidPreset(
        id: .jurokuKongoNejiriS16,
        savedName: "十六金剛ねじりS",
        displayName: String(localized: "braid.jyuroku-kongo-nejiri-s-16.name"),
        gloss: gloss(String(localized: "braid.jyuroku-kongo-nejiri-s-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .flat(widthToThicknessRatio: 2.29),
        verificationLevel: .movementRules,
        prototypeNotice: notice(pages: String(localized: "braid.jyuroku-kongo-nejiri-s-16.pages"), nameFrom: nejirisName, solid: crossingThreadsPulledHalf)
    )

    private static let crossingThreadsPulledHalf = String(localized: "notice.solid.crossingHalf")
    private static let nejirisName = (
        book: BraidBook.recipeBook, page: String(localized: "braid.jyuroku-kongo-nejiri.namePages")
    )

    /// 内記組 (Task 131), the first braid whose steps are the recipe book's. **`.flat`**: a cut across
    /// the solved shape is 7.95 D by 2.40 D. The hands make a tube, which kept no hollow open however
    /// it was solved; the books' photographs are of it pressed flat, and so is the solid. The notice
    /// says both.
    static let naiki = BraidPreset(
        id: .naiki16,
        savedName: "内記",
        displayName: String(localized: "braid.naiki-16.name"),
        gloss: gloss(String(localized: "braid.naiki-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .flat(widthToThicknessRatio: 3.31),
        verificationLevel: .movementRules,
        prototypeNotice: notice(
            in: .recipeBook, pages: String(localized: "braid.naiki-16.pages"),
            solid: String(localized: "notice.solid.pressedFlat")
        )
    )

    /// 丸唐組 (Tasks 135 and 136), whose steps are the recipe book's. **`.round`**, as its name calls
    /// it. The threads' pull alone leaves it a flat shape or a three-cornered one, as it was begun;
    /// the cord of the book's photograph looks round, and the solid is the shape held round from
    /// all sides (the author's choice). The notice says so.
    static let marukara = BraidPreset(
        id: .marukara16,
        savedName: "丸唐",
        displayName: String(localized: "braid.marukara-16.name"),
        gloss: gloss(String(localized: "braid.marukara-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(
            in: .recipeBook, pages: String(localized: "braid.marukara-16.pages"),
            solid: String(localized: "notice.solid.heldRound")
        )
    )

    /// 平唐組 (Task 135), whose steps are the recipe book's: 「断面が長方形のひも」. **`.flat`**: a cut
    /// across the solved shape is 6.56 D by 3.64 D.
    static let hirakara = BraidPreset(
        id: .hirakara16,
        savedName: "平唐",
        displayName: String(localized: "braid.hirakara-16.name"),
        gloss: gloss(String(localized: "braid.hirakara-16.gloss")),
        supportedThreadCounts: [16],
        crossSectionProfile: .flat(widthToThicknessRatio: 1.80),
        verificationLevel: .movementRules,
        prototypeNotice: notice(in: .recipeBook, pages: String(localized: "braid.hirakara-16.pages"))
    )

    static let presets = [
        maruGenji, hiraGenji, marukara, hirakara, yatsuKongoS, yatsuKongoZ, yatsuKongoGaeshi, maruYotsu, kakuYatsu, edoYatsu,
        yatsuse, karaYatsu, kawariKaraYatsu, kusariTsunagi, yatsuTsukushi, edoGenji, juniHirakara, ayasugi,
        juniKongoS, juniKongoZ, juniKongoGaeshi, jurokuKongoS, jurokuKongoZ, jurokuKongoGaeshi, jurokuKongoNejiriZ,
        jurokuKongoNejiriS, naiki,
    ]

    /// Every braid, **fewest threads first**, and those of as many in the order above:
    /// the list a new project starts from (Task 107).
    static var fewestThreadsFirst: [BraidPreset] {
        Dictionary(grouping: presets) { $0.threadCount ?? .max }
            .sorted { $0.key < $1.key }
            .flatMap(\.value)
    }

    /// The braids that take this many threads, **whatever the stand**.
    static func availablePresets(threadCount: Int) -> [BraidPreset] {
        presets.filter { $0.supports(threadCount: threadCount) }
    }

    /// The braids the editor offers: this many threads, **on this kind of stand**
    /// (Task 058).
    static func availablePresets(threadCount: Int, standKind: BraidStandKind) -> [BraidPreset] {
        availablePresets(threadCount: threadCount).filter { $0.supports(standKind: standKind) }
    }

    static func preset(for id: BraidPresetID) -> BraidPreset? {
        presets.first { $0.id == id }
    }
}
