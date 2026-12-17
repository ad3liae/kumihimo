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
    let displayName: String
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
    static let jurokuKongoNejiriZ16 = BraidPresetID(rawValue: "jyuroku-kongo-nejiri-16")
    static let jurokuKongoNejiriS16 = BraidPresetID(rawValue: "jyuroku-kongo-nejiri-s-16")
}

enum BraidPresetCatalog {
    /// **Where the steps are from, and what the solid is**: a shape worked out, not
    /// a photograph's (Task 098). What it does not say is how tight the braider
    /// pulls.
    ///
    /// `nameFrom` is the book and page a braid's name is from, when the textbook
    /// prints the braid under another (Task 104). `solved` is what was solved for,
    /// where the silks were not all pulled alike (Task 110).
    private static func notice(
        textbookPages pages: String, nameFrom name: (book: BraidBook, page: String)? = nil,
        solved shape: String = "絹糸の長さの和が最小になる形"
    ) -> String {
        "手順は『\(BraidBook.textbook.title)』\(pages)から。"
            + (name.map { "名前は『\($0.book.title)』\($0.page)から。" } ?? "")
            + "立体は、\(shape)を計算で解いたものです。締め具合は実物と違うことがあります。"
    }

    static let maruGenji = BraidPreset(
        id: .maruGenji16,
        displayName: "丸源氏",
        supportedThreadCounts: [16],
        crossSectionProfile: .round,
        verificationLevel: .physicalSamples,
        prototypeNotice: notice(textbookPages: "p.94–95")
    )

    static let hiraGenji = BraidPreset(
        id: .hiraGenji16,
        displayName: "平源氏",
        supportedThreadCounts: [16],
        crossSectionProfile: .flat(widthToThicknessRatio: 6),
        verificationLevel: .referenceSurface,
        prototypeNotice: notice(textbookPages: "p.96–97")
    )

    /// The eight-bobbin braids, S and Z.
    ///
    /// **The notice names the book by its title** (Task 070): the tables are the
    /// textbook's p.37 and p.36 (Task 053), and book C Fig.129 prints the same Z,
    /// which the notice does not say.
    static let yatsuKongoS = BraidPreset(
        id: .yatsuKongoS8,
        displayName: "八つ金剛S",
        supportedThreadCounts: [8],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(textbookPages: "p.37（8S-スパイラル）")
    )

    static let yatsuKongoZ = BraidPreset(
        id: .yatsuKongoZ8,
        displayName: "八つ金剛Z",
        supportedThreadCounts: [8],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(textbookPages: "p.36（8Z-スパイラル）")
    )

    /// 八つ金剛返し組 (Task 113): S and Z by turns, six dan each. Taken out with the
    /// braids not yet solved (Task 098) and back with its shape (Task 112).
    static let yatsuKongoGaeshi = BraidPreset(
        id: .yatsuKongoGaeshi8,
        displayName: "八つ金剛返し",
        supportedThreadCounts: [8],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(textbookPages: "p.38–39（8S&Z-スパイラル）")
    )

    /// 丸四つ組 (Task 054), the first braid of four threads. **Read off book A
    /// p.56's picture**, which prints each step's two threads, one to a hand,
    /// and not which goes first; book C has no figure of it. **The notice cites
    /// the textbook's p.52 alone** (Task 070), which moves the two 「同時に」.
    static let maruYotsu = BraidPreset(
        id: .maruYotsu4,
        displayName: "丸四つ",
        supportedThreadCounts: [4],
        crossSectionProfile: .round,
        verificationLevel: .movementRules,
        prototypeNotice: notice(textbookPages: "p.52 ")
    )

    /// 角八つ組 (Task 102), the first braid with corners. **`.movementRules`**,
    /// as for the other braids whose hands are the textbook's and whose solid
    /// has been held against the books' photographs only
    /// (`docs/tasks/101-kaku-yatsu-from-silks.md`), not against a braid in the
    /// hand.
    static let kakuYatsu = BraidPreset(
        id: .kakuYatsu8,
        displayName: "角八つ",
        supportedThreadCounts: [8],
        crossSectionProfile: .square,
        verificationLevel: .movementRules,
        prototypeNotice: notice(textbookPages: "p.58–59")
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
        displayName: "十六金剛ねじりZ",
        supportedThreadCounts: [16],
        crossSectionProfile: .flat(widthToThicknessRatio: 2.29),
        verificationLevel: .movementRules,
        prototypeNotice: notice(textbookPages: "p.88", nameFrom: (.recipeBook, "p.65"), solved: crossingThreadsPulledHalf)
    )

    static let jurokuKongoNejiriS = BraidPreset(
        id: .jurokuKongoNejiriS16,
        displayName: "十六金剛ねじりS",
        supportedThreadCounts: [16],
        crossSectionProfile: .flat(widthToThicknessRatio: 2.29),
        verificationLevel: .movementRules,
        prototypeNotice: notice(textbookPages: "p.89", nameFrom: (.recipeBook, "p.65"), solved: crossingThreadsPulledHalf)
    )

    private static let crossingThreadsPulledHalf = "横の糸を他の糸の半分の力で引いたときに、絹糸の長さが最も短くなる形"

    static let presets = [
        maruGenji, hiraGenji, yatsuKongoS, yatsuKongoZ, yatsuKongoGaeshi, maruYotsu, kakuYatsu,
        jurokuKongoNejiriZ, jurokuKongoNejiriS,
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
