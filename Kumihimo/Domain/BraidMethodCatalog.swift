import Foundation

/// The move tables this app ships, written as data.
///
/// **These are inputs to the derivation, not part of it.** Nothing in
/// `Domain/Braiding/` knows any of these names; adding a braid means adding an
/// entry here. The tables themselves are the ones checked against book A, book B
/// and book C — they are transcribed from `MaruGenjiSimulation` and
/// `HiraGenjiSimulation` move for move, with the thread numbers dropped because a
/// move names places and the state says which thread is at them.
enum BraidMethodCatalog {
    static let stand16 = BraidStands.round16
    static let stand12 = BraidStands.round12
    static let stand8 = BraidStands.round8
    static let stand4 = BraidStands.round4

    /// The stands this app ships.
    static let stands: [BraidStand] = [stand16, stand12, stand8, stand4]

    /// The stand a recipe is worked on.
    ///
    /// **Data, not a branch on the braid.** A table says how many places rest on
    /// the disk, and that is which stand it is; the screens ask this rather than
    /// naming a stand of their own. `nil` for a table no shipped stand fits.
    static func stand(for recipe: BraidRecipe) -> BraidStand? {
        stands.first {
            $0.positionCount == recipe.notation.standPositionByRestingNotch.count
        }
    }

    /// Book C's Fig.20 and Fig.32 number the same disk the same way: sixteen of its
    /// thirty-two notches hold a thread at rest. Read off Fig.20's starting diagram
    /// in Task 005H, and Fig.32 numbers identically.
    static let diskRestingNotches: [Int: Int] = [
        1: 15, 2: 16, 5: 1, 6: 2, 9: 3, 10: 4, 13: 5, 14: 6,
        17: 7, 18: 8, 21: 9, 22: 10, 25: 11, 26: 12, 29: 13, 30: 14,
    ]

    /// Eight threads on the same thirty-two notch disk rest four notches apart:
    /// position *p* at notch *4p - 3*, numbered from the mark the way `round8` is.
    ///
    /// **Not read off a printed figure.** Book C's figure for the eight-bobbin
    /// braids is not to hand, so this numbering is this repository's own, chosen so
    /// that a position's number and its notch run the same way round. Twelve and
    /// sixteen threads rest the same way, four notches a place, on a disk of
    /// their own (`BookDiskKongo.restingNotches(places:)`, Task 071).
    static let diskRestingNotchesForEight: [Int: Int] = [
        1: 1, 5: 2, 9: 3, 13: 4, 17: 5, 21: 6, 25: 7, 29: 8,
    ]

    /// Four threads on the same thirty-two notch disk rest eight notches apart:
    /// position *p* at notch *8p - 7* (Task 054).
    ///
    /// **Not read off a printed figure**, for the reason
    /// `diskRestingNotchesForEight` is not: book A is a book of the round stand
    /// (丸台) and draws no disk, and book C has no figure for this braid. So this
    /// numbering is this repository's own, chosen so that a position's number and
    /// its notch run the same way round.
    static let diskRestingNotchesForFour: [Int: Int] = [
        1: 1, 9: 2, 17: 3, 25: 4,
    ]

    /// `bookSteps` are the moves as a book's own disk prints them, one list a
    /// figure, for a braid whose step animation works that disk (Task 104).
    private static func disk(
        _ source: String,
        _ moves: [(Int, Int)],
        stepReading: BraidDiskNotation.StepReading = .oneThreadAnInstant,
        bookSteps: [[(Int, Int)]] = []
    ) -> BraidDiskNotation {
        BraidDiskNotation(
            source: source,
            notchCount: 32,
            standPositionByRestingNotch: diskRestingNotches,
            moves: moves.map(BraidMove.init(from:to:)),
            threadsPerStep: 2,
            stepReading: stepReading,
            bookSteps: bookSteps.map { BraidBookStep(moves: $0.map(BraidMove.init(from:to:))) }
        )
    }

    /// **A printed step is one instant here** (the author, 2026-09-11): the
    /// eight-bobbin braids have no book C figure, so nothing says which of a
    /// printed pair goes first, and splitting the pair would be a choice rather
    /// than a reading.
    private static func diskOfEight(_ source: String, _ moves: [(Int, Int)]) -> BraidDiskNotation {
        BraidDiskNotation(
            source: source,
            notchCount: 32,
            standPositionByRestingNotch: diskRestingNotchesForEight,
            moves: moves.map(BraidMove.init(from:to:)),
            threadsPerStep: 2,
            stepReading: .oneStepAnInstant
        )
    }

    /// Maru-genji as book C prints it: Fig.32, twenty-four numbered moves.
    static let maruGenjiDisk = disk("book C Fig.32", [
        (17, 4), (22, 3), (6, 19), (1, 20),
        (9, 28), (14, 27), (30, 11), (25, 12),
        (2, 1), (3, 2), (5, 6), (4, 5),
        (21, 22), (20, 21), (18, 17), (19, 18),
        (29, 30), (28, 29), (26, 25), (27, 26),
        (10, 9), (11, 10), (13, 14), (12, 13),
    ])

    /// Hira-genji as book C prints it: Fig.20.
    static let hiraGenjiDisk = disk("book C Fig.20", [
        (9, 28), (14, 27), (30, 11), (25, 12),
        (18, 4), (21, 3), (5, 18), (2, 21),
        (17, 5), (22, 2), (6, 17), (1, 22),
        (29, 30), (28, 29), (26, 25), (27, 26),
        (10, 9), (11, 10), (13, 14), (12, 13),
        (2, 1), (3, 2), (5, 6), (4, 5),
    ])

    /// **Yatsu-kongo S, transcribed from the disk book's p.37 (8S-スパイラル)**
    /// (Task 053; the author chose it over book A p.54's reading, 2026-09-22).
    ///
    /// The book prints one dan (段) — four figures of one move each — from slits
    /// 4・5, 12・13, 20・21, 28・29, and says the slit numbers then stand one notch
    /// further clockwise: 「スリット番号は【組みはじめ】から時計回りに一つずれます」
    /// — 4・5 is 5・6 in its figure of the finished dan, `driftPerDan: 1`. (Until
    /// Task 098 this quoted the page as 反時計回り, which is p.36's word for Z; the
    /// table was right. Task 082 found it.) **A dan moves four threads**, the anticlockwise one of each pair; the
    /// next dan moves the other four. So one cycle of this repository — every
    /// thread braided once — is two dan.
    ///
    /// **The book's drifting slit numbers are the disk's, not the braid's.** What
    /// the braid keeps is the order of the eight threads round it: a thread leaves
    /// its pair and joins the pair opposite, beside the one that stays, in the place
    /// that pair's other thread has just left. Read in that order on the stand's
    /// eight evenly spaced places, **every thread goes two places back each cycle**
    /// (`YatsuKongoTests`), and the threads that stay do not move. Task 035's "+4"
    /// for book C is the same braid counted with the pairs drifting.
    ///
    /// **Those eight places do not hold the braid the disk makes** (Task 082): on
    /// them a thread goes a quarter turn a cycle and passes one other, and on the
    /// disk it goes fourteen slits, 157.5°, and passes two. **What the app shows is
    /// the disk's**: the steps are drawn from the book's own moves (`bookSteps`) on
    /// its slits, and the solid is the shape solved from the disk (Task 097). The
    /// eight places are read by the working-out (`BraidRecipe.worked(on:)`) alone,
    /// and by no screen.
    ///
    /// **Not book A p.54's table**, which the app shipped until Task 053: that was
    /// read off book A's pictures and carried every thread three places. Book C
    /// Fig.129 and this book agree with each other and not with it
    /// (`YatsuKongoAgainstBookCTests`).
    static let yatsuKongoSDisk: BraidDiskNotation = {
        guard let disk = BookDiskKongo.cycle(
            source: "the disk book p.37 (8S-スパイラル), one printed dan and its drift",
            // The slits of the starting diagram in the order of the stand's
            // places 1-8, **a pair of the book to a pair of places, 1・2, 3・4,
            // 5・6, 7・8** (Task 055): 4・5 is places 1 and 2 (Task 066).
            placeOneOnward: yatsuKongoStartingSlits,
            printedDan: [(20, 6), (4, 22), (12, 30), (28, 14)],
            driftPerDan: 1
        ) else {
            preconditionFailure("the disk book's 8S table does not run as a cycle of the eight-place stand")
        }
        return disk
    }()

    /// **Yatsu-kongo Z, transcribed from the disk book's p.36 (8Z-スパイラル)**,
    /// not reflected from S (Task 053). The same starting slits; one dan moves the
    /// clockwise thread of each pair, and the slits then stand one notch further
    /// anticlockwise (「反時計回りに一つずれます」, `driftPerDan: -1`). **That Z is S's mirror is now a check** (`YatsuKongoTests`),
    /// where until Task 053 it was how Z was made — there is a figure for each.
    static let yatsuKongoZDisk: BraidDiskNotation = {
        guard let disk = BookDiskKongo.cycle(
            source: "the disk book p.36 (8Z-スパイラル), one printed dan and its drift",
            placeOneOnward: yatsuKongoStartingSlits,
            printedDan: [(5, 19), (21, 3), (29, 11), (13, 27)],
            driftPerDan: -1
        ) else {
            preconditionFailure("the disk book's 8Z table does not run as a cycle of the eight-place stand")
        }
        return disk
    }()

    /// The disk book's starting slits for 8S and 8Z (p.36・37) in the order of
    /// the stand's places 1–8, a pair of the book to a pair of places. **Two
    /// neighbouring slits to a pair, the pairs a quarter turn apart** — the step
    /// animation draws the stand this way (Task 066).
    ///
    /// **Places 1・2 are slits 4・5, the pair at the top of the book's figure**,
    /// and the places run clockwise from there, north, east, south, west: the
    /// book's figure and the app's stand lie one on the other without turning
    /// (the author, 2026-09-26, Task 066). Until then places 1・2 were slits
    /// 12・13, a quarter turn round; the braid is the same, turned.
    static let yatsuKongoStartingSlits = BookDiskKongo.pairsAtPlaces([4, 5, 12, 13, 20, 21, 28, 29])

    /// Book A p.54's picture read into the disk notation — **the table the app
    /// shipped until Task 053**, kept so the difference stays visible
    /// (`YatsuKongoAgainstBookCTests`). Four printed steps of two threads each,
    /// every thread ending three places anticlockwise, the landing places settled
    /// by the author's ruling of 2026-09-10 (a carried thread comes in on the
    /// outside of the group it joins; the cycle ends with tidying moves).
    static let yatsuKongoBookAP54Disk = diskOfEight(
        "book A p54, its picture set down in this repository's disk notation",
        [
            (29, 18), (13, 2),          // 8 -> 5, 4 -> 1
            (5, 26), (21, 10),          // 2 -> 7, 6 -> 3
            (1, 20), (17, 4),           // 1 -> 6, 5 -> 2
            (25, 12), (9, 28),          // 7 -> 4, 3 -> 8
            (18, 17), (2, 1), (26, 25), (10, 9),
            (20, 21), (4, 5), (12, 13), (28, 29),
        ]
    )

    /// Book A prints four steps and does not name them; these say which pair each
    /// one works. **The derivation never reads them.** Kept for book A p.54's
    /// table (`yatsuKongoBookAP54Disk`).
    static let yatsuKongoStepNames = [
        "uprightPairOuter", "flatPairOuter", "uprightPairInner", "flatPairInner",
    ]

    /// The disk book prints a dan as four numbered figures of one move each; a
    /// cycle is two dan. **The derivation never reads them.**
    static let yatsuKongoDiskStepNames = (1...2).flatMap { dan in
        (1...4).map { figure in "dan\(dan)Figure\(figure)" }
    }

    static let yatsuKongoS8: BraidMethod = {
        guard let method = yatsuKongoSDisk.method(
            id: "yatsu-kongo-s-8", standID: stand8.id, stepNames: yatsuKongoDiskStepNames
        ) else {
            preconditionFailure("the yatsu-kongo S table does not run as a cycle of the eight-place stand")
        }
        return method
    }()

    static let yatsuKongoZ8: BraidMethod = {
        guard let method = yatsuKongoZDisk.method(
            id: "yatsu-kongo-z-8", standID: stand8.id, stepNames: yatsuKongoDiskStepNames
        ) else {
            preconditionFailure("the yatsu-kongo Z table does not run as a cycle of the eight-place stand")
        }
        return method
    }()

    /// Maru-genji on the sixteen-position round stand, generated from book C.
    ///
    /// Four steps and a closing. Every thread travels, so nothing runs along the
    /// braid and the cross-section stays the stand's own ring — a tube.
    ///
    /// **The step names are book A's**, which prints the same four steps as "take
    /// the outer threads of one face to the middle of the opposite one". They
    /// document the table; the derivation never reads them. Book A also names the
    /// two threads of a step in the other order from book C for some steps, which
    /// changes nothing: the two are never carried past each other
    /// (`BraidDerivation.passingsWithinOneInstant`).
    static let maruGenji16: BraidMethod = {
        guard let method = maruGenjiDisk.method(
            id: "maru-genji-16",
            standID: stand16.id,
            stepNames: ["southToNorth", "northToSouth", "eastToWest", "westToEast"]
        ) else {
            preconditionFailure("book C Fig.32 does not run as a cycle of the sixteen-place stand")
        }
        return method
    }()

    /// Hira-genji on the same stand, generated from book C.
    ///
    /// Six steps and a closing. The east and west threads are carried from one side
    /// of the braid to the other; the north and south threads stay where they are
    /// across the width and only turn over, which is what makes the braid flat.
    static let hiraGenji16: BraidMethod = {
        guard let method = hiraGenjiDisk.method(
            id: "hira-genji-16",
            standID: stand16.id,
            stepNames: [
                "eastOuterToWestCenter", "westOuterToEastCenter",
                "southInnerToNorthCenter", "northInnerToSouthCenter",
                "southOuterToNorthOuter", "northOuterToSouthOuter",
            ]
        ) else {
            preconditionFailure("book C Fig.20 does not run as a cycle of the sixteen-place stand")
        }
        return method
    }()

    /// The order the threads come in round the hira-genji braid.
    ///
    /// **Read off book A p96, not derived.** The braid there is worked with the
    /// north and south groups in four colours and the east and west groups all in
    /// one, and the finished braid photographed at the head of the page reads,
    /// across its width: salmon, mauve, mauve, vermilion, black, salmon — six
    /// bands of one thread. That fixes the order, and in particular puts board
    /// position 1 outboard of position 2, the other way round from the stand's own
    /// ring.
    ///
    /// **Only the order is declared.** Where the braid turns back on itself, which
    /// slots are its edges, which face is which and how wide the faces are all come
    /// out of `BraidFold`, from this order and the courses.
    ///
    /// The first slot names the front, which is the one naming choice: it says the
    /// north side of the stand is the front of the braid.
    static let hiraGenji16CrossSection = BraidCrossSection(
        order: [14, 16, 15, 2, 1, 3, 4, 5, 6, 8, 7, 10, 9, 11, 12, 13],
        source: .reference("book A p96")
    )

    /// The order the threads come in round the maru-genji braid.
    ///
    /// **The stand's own rim order, used as the working answer.** Every thread
    /// travels, so no thread pairs the slots through a thickness and there is no
    /// fold to find; a tube is what the derivation returns and the ring is all
    /// there is to say.
    ///
    /// It is not settled. Task 004's transcribed sixty-four-cell table agrees with
    /// this cell for cell, but puts the eight columns round the braid in an order
    /// no unrolling of a tube can produce — its four face blocks run one way round
    /// and the two columns inside each block run the other. The three colourings
    /// Task 004 checked against real braids are all unchanged by the difference,
    /// so the photographs never tested it. See `docs/architecture.md`.
    static let maruGenji16CrossSection = BraidCrossSection(
        order: stand16.positionIDs,
        source: .standRim,
        unsettled: "the order of the columns round the braid disagrees with Task 004's "
            + "transcribed table; awaiting the author's colouring experiment"
    )

    // MARK: - Recipes

    /// The measured values for hira-genji. **All four sources are references.**
    ///
    /// The pitch is kept here as the measurement it is; what the stacking model
    /// works out for itself (0.375) is a `.derived` value on `BraidStacking` and
    /// the two are held side by side rather than one replacing the other.
    static let hiraGenji16Shape = BraidShapeValues(
        widthOverThickness: .observed(
            3.3359, from: "a perimeter of sixteen threads and a thickness of two"
        ),
        pitchPerBraidWidth: .observed(0.3665, from: "book A p96 / book B p23"),
        // **In diameters.** That generator's own working says the flat braid's
        // half-thickness is one thread's diameter -- sixteen threads round the
        // section and two through it -- so its 0.45 of a half-thickness is 0.45 d.
        crestHeight: .observed(
            0.45, basis: .threadDiameters,
            from: "book A p96, the silhouette with the physics (a fraction of "
                + "the half-thickness, which is one thread's diameter)"
        )
    )

    /// The measured values for maru-genji.
    ///
    /// **The crest height and the pattern's aspect ratio are held only as a
    /// product** — Task 005J could separate neither from the photographs — so each
    /// carries that on its face rather than in a comment.
    static let maruGenji16Shape = BraidShapeValues(
        // **Not carried into the construction.** Task 005J's 0.12 is a
        // fraction of the tube's nominal radius, not of a thread's diameter, so
        // it cannot be compared with a crest measured in diameters. The round
        // braid keeps the derived d/2, and that is unverified against a
        // photograph. The surface drawing no longer uses it: since Task 052 it
        // drew a crest chosen by eye, until Task 098.
        crestHeight: .observed(
            0.12, basis: .fractionOf("the tube's nominal radius"),
            from: "Task 005J, as a fraction of the nominal radius",
            unsettled: "not in thread diameters, so it is not carried into the "
                + "construction; and only the product with the pattern's aspect "
                + "ratio 0.65 is held by the photographs"
        ),
        chevronsPerBraidWidth: .observed(
            2.0, spread: 1.8...2.15, from: "photographs, Task 005I"
        )
    )

    /// A colouring written the way the books write one: by the stand's four
    /// groups, each listed outermost first, which is how the sources list them.
    /// Positions the source leaves out come out in the catalogue's default.
    static func colouring(
        on stand: BraidStand, _ byGroup: [String: [String]]
    ) -> [ThreadAssignment] {
        var colours = [Int: String]()
        for group in stand.groups {
            guard let names = byGroup[group.name] else { continue }
            for (position, name) in zip(group.positions, names) { colours[position] = name }
        }
        return stand.positionIDs.map { position in
            ThreadAssignment(
                position: position,
                colorID: colours[position].map(ThreadColorID.init(rawValue:))
                    ?? ThreadColorCatalog.defaultColor.id
            )
        }
    }

    /// Book A p94's own colouring for maru-genji, whose finished braid is
    /// photographed at the head of the same page.
    ///
    /// **The colours are the photograph's, each set on its nearest of the 30**
    /// (Task 065, CIEDE2000, measured as in Task 063 by
    /// `Scripts/task063/measure_colourings.py`, chosen by
    /// `Scripts/task065/choose_colourings.py`): the salmon (0.93, 0.68, 0.53) is
    /// 504 ピーチ (ΔE 6.4), the navy (0.28, 0.24, 0.32) 526 チャコール (7.7, 510
    /// ぶどう 8.2 next), and the vermilion (0.94, 0.46, 0.33) 506 オレンジ (11.0).
    /// **The rose (0.92, 0.69, 0.66) is nearest 504 too** (9.7), which the salmon
    /// is nearer, and next 529 (16.6), which the cream was nearer, so it is 505
    /// ローズ (16.9) — kept apart from the salmon as the book keeps them.
    ///
    /// **The cream (0.90, 0.85, 0.80) is not its nearest**, 529 ベージュ (6.6),
    /// but 501 オフホワイト (8.1): to bring it as far from the salmon as the
    /// photograph has it (the author, 2026-09-26). 529 is 8.0 from 504 and the
    /// two are hard to tell apart on the card; 501 is 18.2, the photograph's
    /// cream and salmon 16.9. 529 left free does not move the rose there, which
    /// would put it 8.0 from the salmon in turn.
    static let maruGenji16Colouring = colouring(on: stand16, [
        "north": ["amerry-f-505", "amerry-f-504", "amerry-f-504", "amerry-f-505"],
        "east": Array(repeating: "amerry-f-526", count: 4),
        "south": ["amerry-f-501", "amerry-f-506", "amerry-f-506", "amerry-f-501"],
        "west": Array(repeating: "amerry-f-526", count: 4),
    ])

    /// Book A p96's starting diagram for hira-genji, photographed at the head of
    /// the same page.
    ///
    /// **The colours are the photograph's, each set on its nearest of the 30**
    /// (Task 065): the salmon of the two sides (0.97, 0.74, 0.62) is 504 ピーチ
    /// (ΔE 3.7), the vermilion (0.94, 0.47, 0.35) 506 オレンジ (11.5), and the
    /// black (0.18, 0.12, 0.12) 519 焦げ茶 (12.2 — 524 黒 is 12.3, a tie in all
    /// but name). **The greyish mauve of the middle stripe (0.80, 0.64, 0.57) is
    /// nearest 504 too** (9.1), which the salmon is nearer, so it is 521 グレージュ
    /// (12.3).
    static let hiraGenji16Colouring = colouring(on: stand16, [
        "north": ["amerry-f-521", "amerry-f-521", "amerry-f-519", "amerry-f-506"],
        "east": Array(repeating: "amerry-f-504", count: 4),
        "south": ["amerry-f-521", "amerry-f-521", "amerry-f-519", "amerry-f-506"],
        "west": Array(repeating: "amerry-f-504", count: 4),
    ])

    // MARK: - The textbook's round stand (Task 067)

    /// **The textbook's round stand for the sixteen-thread braids** (p.94–97,
    /// 道具 丸台): four faces of four, numbered as the book numbers them — 1面 at
    /// the top, 2面 on the left, 3面 at the bottom, 4面 on the right —, the
    /// braider sitting at 3面. Each face's places are the stand's four there,
    /// clockwise, the colourings' groups north, west, south and east.
    ///
    /// A face's ends as the braider sees them: 1面's 左 is its first going
    /// clockwise, 3面's 右; 4面's 奥 (towards 1面), 2面's 手前.
    static let textbookRoundStandFaces: [BraidStandHands.Face] = [
        BraidStandHands.Face(number: 1, turn: 0, places: [15, 16, 1, 2], clockwiseFirst: .left),
        BraidStandHands.Face(number: 4, turn: 0.25, places: [3, 4, 5, 6], clockwiseFirst: .far),
        BraidStandHands.Face(number: 3, turn: 0.5, places: [7, 8, 9, 10], clockwiseFirst: .right),
        BraidStandHands.Face(number: 2, turn: 0.75, places: [11, 12, 13, 14], clockwiseFirst: .near),
    ]

    /// **十六丸源氏組 as the textbook works it on the round stand** (p.94–95,
    /// the author, 2026-09-27: 「2/2/2/2/2/2/2/2 ではない。4/4/4/4 が基本」). Each
    /// hand takes two threads at once, one in each hand, from the ends of a face
    /// and lays them in the middle of the face opposite, the left hand's on the
    /// left, the far one far: 「丸源氏手取り」. Four hands a dan; 「糸の色は4段
    /// ごとに戻ります」.
    ///
    /// **One dan leaves every thread where book C's table (Fig.32) leaves it
    /// after one cycle**, place for place (`BraidBookWorkingTests`). The 3D
    /// derivation keeps book C's table; this is only how the step animation
    /// shows it.
    static let maruGenji16StandHands = BraidStandHands(
        faces: textbookRoundStandFaces,
        hands: [
            // 1: 3面の左端の糸を左手で、右端の糸を右手で取り、1面の中央へ。
            .init([.init(hand: .left, face: 3, end: .left, fromTheEnd: 0, toFace: 1, spot: .centre(.left)),
                   .init(hand: .right, face: 3, end: .right, fromTheEnd: 0, toFace: 1, spot: .centre(.right))]),
            // 2: 1面の左端の糸を左手で、右端の糸を右手で取り、3面の中央へ。
            .init([.init(hand: .left, face: 1, end: .left, fromTheEnd: 0, toFace: 3, spot: .centre(.left)),
                   .init(hand: .right, face: 1, end: .right, fromTheEnd: 0, toFace: 3, spot: .centre(.right))]),
            // 3: 4面の奥の糸を右手で、手前の糸を左手で取り、2面の中央へ。
            .init([.init(hand: .right, face: 4, end: .far, fromTheEnd: 0, toFace: 2, spot: .centre(.far)),
                   .init(hand: .left, face: 4, end: .near, fromTheEnd: 0, toFace: 2, spot: .centre(.near))]),
            // 4: 2面の奥の糸を右手で、手前の糸を左手で取り、4面の中央へ。
            .init([.init(hand: .right, face: 2, end: .far, fromTheEnd: 0, toFace: 4, spot: .centre(.far)),
                   .init(hand: .left, face: 2, end: .near, fromTheEnd: 0, toFace: 4, spot: .centre(.near))]),
        ]
    )

    /// **十六平源氏組 as the textbook works it on the round stand** (p.96–97):
    /// the same stand and the same 丸源氏手取り across, then 「平源氏手取り」 up
    /// and down, six hands a dan. The book's seventh figure only sets every
    /// thread back in its place at the start, which the drawing does once the
    /// dan is done (Task 068).
    /// **One dan leaves every thread where book C's table (Fig.20) leaves it
    /// after one cycle** (`BraidBookWorkingTests`).
    static let hiraGenji16StandHands = BraidStandHands(
        faces: textbookRoundStandFaces,
        hands: [
            // 1: 4面の奥の糸を右手で、手前の糸を左手で取り、2面の中央へ。
            .init([.init(hand: .right, face: 4, end: .far, fromTheEnd: 0, toFace: 2, spot: .centre(.far)),
                   .init(hand: .left, face: 4, end: .near, fromTheEnd: 0, toFace: 2, spot: .centre(.near))]),
            // 2: 2面の奥の糸を右手で、手前の糸を左手で取り、4面の中央へ。
            .init([.init(hand: .right, face: 2, end: .far, fromTheEnd: 0, toFace: 4, spot: .centre(.far)),
                   .init(hand: .left, face: 2, end: .near, fromTheEnd: 0, toFace: 4, spot: .centre(.near))]),
            // 3: 3面の左から2番目の糸を左手で、右から2番目の糸を右手で取り、1面の中央へ。
            .init([.init(hand: .left, face: 3, end: .left, fromTheEnd: 1, toFace: 1, spot: .centre(.left)),
                   .init(hand: .right, face: 3, end: .right, fromTheEnd: 1, toFace: 1, spot: .centre(.right))]),
            // 4: 1面の左から2番目の糸を左手で、右から2番目の糸を右手で取り、3面の中央へ。
            .init([.init(hand: .left, face: 1, end: .left, fromTheEnd: 1, toFace: 3, spot: .centre(.left)),
                   .init(hand: .right, face: 1, end: .right, fromTheEnd: 1, toFace: 3, spot: .centre(.right))]),
            // 5: 3面の左端の糸を左手で取り1面の左端の糸の右側へ、右端の糸を右手で取り1面の右端の糸の左側へ。
            .init([.init(hand: .left, face: 3, end: .left, fromTheEnd: 0, toFace: 1, spot: .insideEnd(.left)),
                   .init(hand: .right, face: 3, end: .right, fromTheEnd: 0, toFace: 1, spot: .insideEnd(.right))]),
            // 6: 1面の左端の糸を左手で取り3面の左端へ、右端の糸を右手で取り3面の右端へ。
            .init([.init(hand: .left, face: 1, end: .left, fromTheEnd: 0, toFace: 3, spot: .end(.left)),
                   .init(hand: .right, face: 1, end: .right, fromTheEnd: 0, toFace: 3, spot: .end(.right))]),
        ]
    )

    static let maruGenji16Recipe = BraidRecipe(
        id: "maru-genji-16",
        name: String(localized: "braid.maru-genji-16.fullName"),
        // The textbook's 十六丸源氏組, whose hands the step animation works; book
        // C's table leaves the same places (`aDanOnTheRoundStandIsACycleOfBookC`).
        source: BraidSource(book: .textbook, pages: 94...95),
        notation: maruGenjiDisk,
        colouring: maruGenji16Colouring,
        shape: maruGenji16Shape,
        // **The same order the stand's rim gives** -- a tube declares nothing about
        // its order, and this does not either. What it carries is the note: the
        // transcribed table's columns run in an order no unrolling of a tube can
        // produce, and that is unsettled. Declared here so the note reaches the
        // figure and can be shown where the figure is read.
        orderRoundTheBraid: maruGenji16CrossSection,
        standHands: maruGenji16StandHands
    )

    static let hiraGenji16Recipe = BraidRecipe(
        id: "hira-genji-16",
        name: String(localized: "braid.hira-genji-16.fullName"),
        // The textbook's 十六平源氏組, as for 丸源氏.
        source: BraidSource(book: .textbook, pages: 96...97),
        notation: hiraGenjiDisk,
        colouring: hiraGenji16Colouring,
        shape: hiraGenji16Shape,
        orderRoundTheBraid: hiraGenji16CrossSection,
        standHands: hiraGenji16StandHands
    )

    /// The order the threads come in round a yatsu-kongo braid.
    ///
    /// **The stand's own rim order** — every thread travels, nothing pairs the
    /// slots through a thickness, and a tube is what the derivation returns. It is
    /// declared here only to carry the note.
    ///
    /// **What the note says since Task 053**: the tables come from a disk book
    /// that is not the source of record (book C). It prints one move a figure, so
    /// the order of the moves is its own; book C Fig.129 agrees with it for Z
    /// (`YatsuKongoAgainstBookCTests`), and nothing drawn depends on the order
    /// inside a dan.
    static let yatsuKongo8CrossSection = BraidCrossSection(
        order: stand8.positionIDs,
        source: .standRim,
        unsettled: "the tables are the disk book's p.36-37, photographed by the author; "
            + "that book is not the source of record, which is book C. Book C "
            + "Fig.129 prints the same Z. Book A p.54's picture, read before, carries "
            + "three places a cycle where both books carry two"
    )

    /// Book A p.54's own colouring for yatsu-kongo S: **the upright pair in
    /// yellow and the flat pair in orange.**
    ///
    /// **The colours are the threads photographed on p.8** (braids a and S),
    /// each set on its nearest of the 30 (Task 065): the pale yellow of 105
    /// (0.95, 0.90, 0.75) is 530 薄黄緑 (ΔE 6.7, 501 オフホワイト 7.7 next) and the
    /// orange of 108 (0.90, 0.64, 0.49) 504 ピーチ (8.5).
    ///
    /// Read off the page's "糸の配色と配置" enlarged (the author, 2026-09-10):
    /// thread 105 yellow stands in the north and south groups, thread 108 orange
    /// in the east and west. Two colours, four threads each. **Laid pair by pair
    /// on the disk book's slits 12・13 and 28・29 yellow, 4・5 and 20・21 orange**
    /// since Task 055, where the disk book's pairs stand (`BookDiskKongo
    /// .pairsAtPlaces`). Since Task 066 those slits are places 3・4 and 7・8, and
    /// 1・2 and 5・6: **the colours stay on their slits** when the places were
    /// numbered afresh.
    ///
    /// The reference simulator's checkerboard and diagonal, which stood here while
    /// the page was unread, are **kept in the tests** — they are what holds the
    /// move table up, and a colouring is a question about where the recipe comes
    /// from, not about whether the table is right.
    static let yatsuKongoS8Colouring = byPlace(stand8, [
        "amerry-f-504", "amerry-f-504", "amerry-f-530", "amerry-f-530",
        "amerry-f-504", "amerry-f-504", "amerry-f-530", "amerry-f-530",
    ])

    /// Book A p.55's colouring **a** for yatsu-kongo Z, which is printed the same
    /// way round as p.54's: yellow upright, orange flat.
    ///
    /// **The two braids being coloured alike is the point** (the author,
    /// 2026-09-10). Given the same threads in the same places, the only thing left
    /// between S and Z is which way the spiral leans, and that is what putting the
    /// two side by side is for.
    ///
    /// Page 55 prints five, a to e; a is the one taken. The others are b — white
    /// north, orange south, yellow east and west — c in 114 and 112, d in green,
    /// white and rose, and e mixing four.
    static let yatsuKongoZ8Colouring = yatsuKongoS8Colouring

    /// Yatsu-kongo S and Z.
    ///
    /// **The measured values are empty, and that is what has been measured:
    /// nothing.** The solid is the solved shape (Task 098) and asks for none.
    /// Nothing here is set by eye and called measured.
    static let yatsuKongoS8Recipe = BraidRecipe(
        id: "yatsu-kongo-s-8",
        name: String(localized: "braid.yatsu-kongo-s-8.fullName"),
        source: BraidSource(book: .textbook, page: 37),
        notation: yatsuKongoSDisk,
        colouring: yatsuKongoS8Colouring,
        shape: BraidShapeValues(),
        orderRoundTheBraid: yatsuKongo8CrossSection,
        startingSlits: BraidStartingSlits(
            notchCount: BookDiskKongo.notchCount, placeOneOnward: yatsuKongoStartingSlits
        ),
        // p.37–38 「これで［8S-スパイラル］の1段終了」: four hands (Task 068).
        handsADan: 4
    )

    static let yatsuKongoZ8Recipe = BraidRecipe(
        id: "yatsu-kongo-z-8",
        name: String(localized: "braid.yatsu-kongo-z-8.fullName"),
        source: BraidSource(book: .textbook, page: 36),
        notation: yatsuKongoZDisk,
        colouring: yatsuKongoZ8Colouring,
        shape: BraidShapeValues(),
        orderRoundTheBraid: yatsuKongo8CrossSection,
        startingSlits: BraidStartingSlits(
            notchCount: BookDiskKongo.notchCount, placeOneOnward: yatsuKongoStartingSlits
        ),
        // p.36, the same: four hands (Task 068).
        handsADan: 4
    )

    // MARK: - Yatsu-kongo gaeshi (Task 053, Task 113)

    /// **八つ金剛返し組 (8S&Z-スパイラル), from the textbook's p.38**: six dan of S, a
    /// hand-over, six dan of Z and a hand-over back — 「[8S-スパイラル]を6段組み、次に
    /// [8Z-スパイラル]を6段組んで1工程となります」 (p.39). After the hand-over back
    /// every thread is on the slit it began at (p.39: 1工程終了 = 組みはじめ).
    ///
    /// **Its dan are p.37's and p.36's**, the disk turned (S three notches on, Z
    /// two). The two hand-overs are printed as they are: [4] 「隣り合う糸の右側を
    /// 動かします」 8→6, 16→14, 24→22, 32→30, and [8] 「左側を動かします」 32→2,
    /// 8→10, 16→18, 24→26. **Each lifts the four threads the dan before it has
    /// just laid.**
    ///
    /// **A hand-over is part of the dan before it, not a dan of its own** (the
    /// author, 2026-09-22): its four threads are laid four places on in that dan
    /// instead of two, and the braid keeps its lattice (`BookDiskKongo.rounds`).
    /// The shape solved from the silks was set up by the same reading
    /// (`Scripts/task112`).
    ///
    /// **Six tables worked in turn**: three cycles of S, the last with [4] in its
    /// second dan, and three of Z, the last with [8].
    static let yatsuKongoGaeshiRounds: [BraidDiskNotation] = {
        let s = [(17, 3), (1, 19), (25, 11), (9, 27)]          // p.38 [1], [2]
        let z = [(7, 21), (23, 5), (31, 13), (15, 29)]         // p.38 [5], [6]
        let over = [(8, 6), (16, 14), (24, 22), (32, 30)]      // p.38 [4]
        let back = [(32, 2), (8, 10), (16, 18), (24, 26)]      // p.38 [8]
        func sDan(_ times: Int) -> [(Int, Int)] { BookDiskKongo.dan(s, driftPerDan: 1, times: times) }
        func zDan(_ times: Int) -> [(Int, Int)] { BookDiskKongo.dan(z, driftPerDan: -1, times: times) }
        guard let rounds = BookDiskKongo.rounds(
            source: "the textbook p.38 (八つ金剛返し組)",
            placeOneOnward: yatsuKongoGaeshiStartingSlits,
            rounds: [
                [sDan(0), sDan(1)], [sDan(2), sDan(3)], [sDan(4), sDan(5), over],
                [zDan(0), zDan(1)], [zDan(2), zDan(3)], [zDan(4), zDan(5), back],
            ],
            // The book's own words, short: [8S-スパイラル] and [8Z-スパイラル]
            // worked, and [4]・[8] 「隣り合う糸の…側を動かします」 (Task 062).
            // 「Sの組み」「Zの組み」「持ち替え」.
            names: Array(repeating: String(localized: "steps.table.s"), count: 3)
                + Array(repeating: String(localized: "steps.table.z"), count: 3),
            handOverName: String(localized: "steps.handOver")
        ) else {
            preconditionFailure("the textbook's 返し組 does not run on the eight-place stand")
        }
        return rounds
    }()

    /// p.38's starting slits, places 1 to 8: 1・2, 9・10, 17・18, 25・26. **The places
    /// are the solved section's thread numbers** (`Scripts/task112/export/`,
    /// `numbering`), and the ones the braid had until Task 098, so a project saved
    /// with it then has its colours where they were.
    static let yatsuKongoGaeshiStartingSlits = BookDiskKongo.pairsAtPlaces([1, 2, 9, 10, 17, 18, 25, 26])

    /// **The mustard and the pink of the textbook's p.38** (Task 113 追補1, the
    /// author's): 503 マスタード and 505 ローズ, on the slits the starting figure has
    /// them on. The mustard is the photograph's thread (0.90, 0.76, 0.47; ΔE 10.2 by
    /// CIEDE2000, `Scripts/task113/choose_colouring.py`); **the figure prints it
    /// orange** (0.92, 0.68, 0.47, nearest 504 ピーチ), which is taken for the print
    /// bringing it near, not another thread. The figure's pink (0.93, 0.67, 0.72) is
    /// 505 too (15.9). Until Task 098 this was 501 and 504 (Task 065).
    static let yatsuKongoGaeshi8Colouring = byPlace(stand8, [
        "amerry-f-503", "amerry-f-503",  // 1・2
        "amerry-f-505", "amerry-f-505",  // 9・10
        "amerry-f-503", "amerry-f-503",  // 17・18
        "amerry-f-505", "amerry-f-505",  // 25・26
    ])

    static let yatsuKongoGaeshi8Recipe = BraidRecipe(
        id: "yatsu-kongo-gaeshi-8",
        name: String(localized: "braid.yatsu-kongo-gaeshi-8.fullName"),
        // The steps on p.38; the rule of six dan each way and the finished round
        // on p.39 (Task 070 追補1).
        source: BraidSource(book: .textbook, pages: 38...39),
        rounds: yatsuKongoGaeshiRounds,
        colouring: yatsuKongoGaeshi8Colouring,
        shape: BraidShapeValues(),
        orderRoundTheBraid: yatsuKongo8CrossSection,
        // Drawn the way the figure is, slits 4 and 5 either side of the top: 1・2 is
        // left of it, where 八つ金剛 S and Z have their first pair at the top.
        startingSlits: BraidStartingSlits(
            notchCount: BookDiskKongo.notchCount, placeOneOnward: yatsuKongoGaeshiStartingSlits, slitAtTheTop: 4.5
        ),
        // Each dan of S and of Z four hands, and the four hand-overs together (Task 068).
        handsADan: 4
    )

    /// A colouring written place by place, 1 to 8.
    private static func byPlace(_ stand: BraidStand, _ names: [String]) -> [ThreadAssignment] {
        zip(stand.positionIDs.sorted(), names).map {
            ThreadAssignment(position: $0.0, colorID: ThreadColorID(rawValue: $0.1))
        }
    }

    // MARK: - Maru-yotsu (Task 054)

    /// **Maru-yotsu (丸四つ組), book A p.56, set down in the disk notation.**
    ///
    /// The book prints two steps and 「1〜2をくり返す」: in 1 the right hand takes
    /// the upper thread and the left hand the lower, and the two go to each
    /// other's places, one passing left of the middle and one right; in 2 the
    /// right hand takes the left thread and the left hand the right, and the
    /// flat pair is swapped the same way. So one cycle swaps the upright pair
    /// (north and south) and then the flat pair (west and east).
    ///
    /// **Written the way the book A tables always wrote a landing and its tidy**:
    /// each thread is carried to the notch just short of the other's resting notch,
    /// and after the step both are tidied one notch on into place. The carries
    /// are fifteen notches and the tidies one, so `isRepositioning` tells them
    /// apart by distance as it does for every other table. Worked through, the
    /// threads are carried 1, 3, 2, 4, end at 1→3, 3→1, 2→4, 4→2, and the closing
    /// is empty (`MaruYotsuTests`).
    ///
    /// **A printed step is one instant** (`diskOfEight`'s reading): the book
    /// prints the right hand and the left for each step and does not say which
    /// goes first, and book C has no figure of this braid.
    ///
    /// **Step 1 goes clockwise, as the textbook's p.52 works it** (「この時計回り
    /// の移動は同時に行います」, Task 068 追補1): the upper thread down the right
    /// and the lower up the left. Book A p.56 as read until then took them the
    /// other way round. **Which way round reaches nothing drawn**: the
    /// derivation reads only where each thread goes, and the method, the mesh
    /// and the card are the same either way (`MaruYotsuTests`). Step 2 goes
    /// anticlockwise in both books.
    static let maruYotsuDisk: BraidDiskNotation = {
        let moves = [
            (1, 16), (17, 32), (16, 17), (32, 1),    // printed step 1: the upright pair, clockwise
            (9, 26), (25, 10), (26, 25), (10, 9),    // printed step 2: the flat pair, anticlockwise
        ].map(BraidMove.init(from:to:))
        return BraidDiskNotation(
            source: "book A p.56, its two printed steps set down in this repository's disk notation, "
                + "step 1 turned the textbook p.52's way",
            notchCount: 32,
            standPositionByRestingNotch: diskRestingNotchesForFour,
            moves: moves,
            threadsPerStep: 2,
            stepReading: .oneStepAnInstant
        )
    }()

    /// Book A prints two steps and does not name them; these say which pair each
    /// one swaps. **The derivation never reads them.**
    static let maruYotsuStepNames = ["uprightPair", "flatPair"]

    static let maruYotsu4: BraidMethod = {
        guard let method = maruYotsuDisk.method(
            id: "maru-yotsu-4", standID: stand4.id, stepNames: maruYotsuStepNames
        ) else {
            preconditionFailure("book A p.56's table does not run as a cycle of the four-place stand")
        }
        return method
    }()

    /// **Book A p.56's colouring b, upright 163 and flat 148**: the page prints
    /// 163 pale and 148 a greyish lilac, and p.10's photograph b is white and
    /// mauve.
    ///
    /// **The colours are that photograph's, each set on its nearest of the 30**
    /// (Task 065; until Task 063 `white` and `purple`, a reading of the names):
    /// 163 (0.94, 0.95, 0.96) is 501 オフホワイト (ΔE 9.1) and 148 (0.62, 0.55,
    /// 0.60) 523 グレー (13.7, 521 グレージュ 13.9 next).
    ///
    /// **b because it can be judged**: p.10's photograph b is the one whose two
    /// pairs part most plainly. The page prints three: a (147 upright, 169 flat,
    /// both pale — white and pink in the photograph), b, and c (124 alone, one
    /// colour, which shows no pattern to judge).
    static let maruYotsu4Colouring = colouring(on: stand4, [
        "north": ["amerry-f-501"],  // 163
        "east": ["amerry-f-523"],   // 148
        "south": ["amerry-f-501"],  // 163
        "west": ["amerry-f-523"],   // 148
    ])

    /// **The measured values are empty: nothing has been measured for the
    /// recipe**, and the solid, the solved shape, asks for none (Task 098).
    static let maruYotsu4Recipe = BraidRecipe(
        id: "maru-yotsu-4",
        name: String(localized: "braid.maru-yotsu-4.fullName"),
        // The textbook's hands (Task 068); the table, read off the recipe book's
        // p.56, leaves the same order (`aPassLeavesTheOrderTheTablesDo`).
        source: BraidSource(book: .textbook, page: 52),
        notation: maruYotsuDisk,
        colouring: maruYotsu4Colouring,
        shape: BraidShapeValues(),
        standHands: maruYotsu4StandHands
    )

    /// **丸四つ組 as the textbook works it on the round stand** (p.52, Task
    /// 068): one thread in the middle of each face, the faces numbered as for
    /// 丸源氏 — 1面 at the top (place 1), 2面 on the left (place 4), 3面 at the
    /// bottom (place 3), 4面 on the right (place 2). 1 (縦方向): 1面's thread to
    /// 3面 with the right hand and 3面's to 1面 with the left, 「この時計回りの
    /// 移動は同時に行います」. 2 (横方向): 2面's to 4面 with the right hand and
    /// 4面's to 2面 with the left, 「この反時計回りの移動は同時に行います」. Two
    /// hands a dan; 「糸の色は組みはじめと同じ」.
    ///
    /// **The table turns the same ways** (`maruYotsuDisk`, since Task 068
    /// 追補1), and the two agree on where every thread ends.
    static let maruYotsu4StandHands = BraidStandHands(
        faces: [
            BraidStandHands.Face(number: 1, turn: 0, places: [1], clockwiseFirst: .left),
            BraidStandHands.Face(number: 4, turn: 0.25, places: [2], clockwiseFirst: .far),
            BraidStandHands.Face(number: 3, turn: 0.5, places: [3], clockwiseFirst: .right),
            BraidStandHands.Face(number: 2, turn: 0.75, places: [4], clockwiseFirst: .near),
        ],
        hands: [
            // 1: 1面の糸を右手で3面へ、3面の糸を左手で1面へ。時計回りに同時に。
            .init([.init(hand: .right, face: 1, end: nil, toFace: 3, spot: .face),
                   .init(hand: .left, face: 3, end: nil, toFace: 1, spot: .face)], way: .clockwise),
            // 2: 2面の糸を右手で4面へ、4面の糸を左手で2面へ。反時計回りに同時に。
            .init([.init(hand: .right, face: 2, end: nil, toFace: 4, spot: .face),
                   .init(hand: .left, face: 4, end: nil, toFace: 2, spot: .face)], way: .anticlockwise),
        ]
    )

    // MARK: - Kaku-yatsu (Task 102)

    /// **角八つ組, the textbook's p.58–59, set down in the disk notation**: four
    /// hands a dan, two threads each.
    ///
    /// The book works it on the round stand, four faces of two, and the faces'
    /// threads are this stand's places taken clockwise from 1面's left: 1面
    /// 1・2, 4面 3・4, 3面 5・6, 2面 7・8 — **the numbers the solved section's
    /// threads have** (`Scripts/task101/export/kaku-yatsu-8.json`, `numbering`),
    /// so one dan here leaves every thread where the next section has it
    /// (`KakuYatsuTests`).
    ///
    /// **Written as `maruYotsuDisk` is**: a carry lands on the notch just short
    /// of the place it takes, on the side it comes from — which is the side of
    /// the thread still there that the book lays it on (hand 1 to 4面's 奥, notch
    /// 8, before the thread at 9 has gone) — and after the dan every thread is
    /// tidied one notch on. Hands 1 and 2 go clockwise and 3 and 4
    /// anticlockwise, the book's arrows. **A hand is one instant**: the book
    /// draws its two threads in one figure and says 左手 and 右手, not which
    /// goes first.
    ///
    /// The recipe book's p.49 prints the same four in another order of places;
    /// Task 101 worked both and they are one braid.
    static let kakuYatsuDisk = diskOfEight("the textbook p.58-59, its four figures set down in this "
        + "repository's disk notation", [
        (5, 8), (21, 24),      // 1: 1面の右 → 4面の奥、3面の左 → 2面の手前
        (25, 4), (9, 20),      // 2: 2面の中央 → 1面の右、4面の中央 → 3面の左
        (1, 30), (17, 14),     // 3: 1面の左 → 2面の奥、3面の右 → 4面の手前
        (29, 18), (13, 2),     // 4: 2面の中央 → 3面の右、4面の中央 → 1面の左
        (8, 9), (24, 25), (4, 5), (20, 21),
        (30, 29), (14, 13), (18, 17), (2, 1),
    ])

    /// **The hands as the textbook's figures draw them** (p.58–59), for the step
    /// animation: 1 and 3 round the rim, to the outer end of the next face; 2
    /// and 4 over the mirror, the middle thread of a face of three to the place
    /// 1 and 3 left. 「1段目終了」 after four; 「糸の色は4段ごとに戻ります」.
    ///
    /// **The start has 1面's right thread under its left and 3面's left under
    /// its right** (「1面は右側の糸が下に、3面は左側の糸が下になるように交差して
    /// 配置します」), which is how every dan leaves them: hand 4's two are laid
    /// over hand 2's. The stand draws each thread to the middle and not which
    /// of two lies over the other there, for this braid as for the others.
    static let kakuYatsu8StandHands = BraidStandHands(
        faces: [
            BraidStandHands.Face(number: 1, turn: 0, places: [1, 2], clockwiseFirst: .left),
            BraidStandHands.Face(number: 4, turn: 0.25, places: [3, 4], clockwiseFirst: .far),
            BraidStandHands.Face(number: 3, turn: 0.5, places: [5, 6], clockwiseFirst: .right),
            BraidStandHands.Face(number: 2, turn: 0.75, places: [7, 8], clockwiseFirst: .near),
        ],
        hands: [
            // 1: 1面の右側の糸を右手で取り4面の奥へ、3面の左側の糸を左手で取り2面の手前に。
            .init([.init(hand: .right, face: 1, end: .right, toFace: 4, spot: .end(.far)),
                   .init(hand: .left, face: 3, end: .left, toFace: 2, spot: .end(.near))], way: .clockwise),
            // 2: 2面の中央の糸を左手で取り1面の右側へ、4面の中央の糸を右手で取り3面の左側に。
            .init([.init(hand: .left, middleOf: 2, toFace: 1, spot: .end(.right)),
                   .init(hand: .right, middleOf: 4, toFace: 3, spot: .end(.left))]),
            // 3: 1面の左側の糸を左手で取り2面の奥へ、3面の右側の糸を右手で取り4面の手前に。
            .init([.init(hand: .left, face: 1, end: .left, toFace: 2, spot: .end(.far)),
                   .init(hand: .right, face: 3, end: .right, toFace: 4, spot: .end(.near))], way: .anticlockwise),
            // 4: 2面の中央の糸を左手で取り3面の右側へ、4面の中央の糸を右手で取り1面の左側に。
            .init([.init(hand: .left, middleOf: 2, toFace: 3, spot: .end(.right)),
                   .init(hand: .right, middleOf: 4, toFace: 1, spot: .end(.left))]),
        ]
    )

    /// **The colours of the textbook's starting figure** (p.58 「組みはじめ」),
    /// not of the photograph above it, whose four and four stand the other way
    /// round (Task 101).
    ///
    /// Each is its nearest of the 30 by CIEDE2000, measured on the figure's
    /// bobbins (`Scripts/task102/choose_colouring.py`): the vermilion (0.95,
    /// 0.39, 0.29) 505 ローズ (ΔE 12.5, 506 オレンジ 13.8 next), the blue (0.01,
    /// 0.58, 0.68) 528 ターコイズ (9.8), the green (0.71, 0.74, 0.39) 516 黄緑
    /// (12.1) and the yellow (0.93, 0.75, 0.51) 529 ベージュ (9.1).
    static let kakuYatsu8Colouring = byPlace(stand8, [
        "amerry-f-505", "amerry-f-528",  // 1面 左・右
        "amerry-f-516", "amerry-f-505",  // 4面 奥・手前
        "amerry-f-505", "amerry-f-529",  // 3面 右・左
        "amerry-f-529", "amerry-f-505",  // 2面 手前・奥
    ])

    /// **The measured values are empty**, as 丸四つ組's are: the solid is the
    /// solved shape and asks for none. The order round the braid is the stand's
    /// own — a tube with corners is a tube.
    static let kakuYatsu8Recipe = BraidRecipe(
        id: "kaku-yatsu-8",
        name: String(localized: "braid.kaku-yatsu-8.fullName"),
        source: BraidSource(book: .textbook, pages: 58...59),
        notation: kakuYatsuDisk,
        colouring: kakuYatsu8Colouring,
        shape: BraidShapeValues(),
        standHands: kakuYatsu8StandHands
    )

    // MARK: - Kusari-tsunagi and yatsu-tsukushi (Task 133)

    /// **鎖つなぎ組, the textbook's p.54–55, set down in the disk notation**: four hands a dan,
    /// each two threads over against each other changing places at once — 縦 clockwise, 横
    /// anticlockwise, 左斜め clockwise, 右斜め anticlockwise. It is 丸四つ組 worked upright and flat
    /// and then on the slant (「縦横方向と斜め方向でそれぞれ1回」), and is written as `maruYotsuDisk`
    /// is: a carry lands on the notch just short of the place it takes, on the side it comes
    /// from. The recipe book's p.46 prints the same four.
    ///
    /// **The places are the solved section's thread numbers** (`Scripts/task133/export/`,
    /// `numbering`), clockwise from the middle of 1面: 1 1面, 2 the border of 4面 and 1面, 3 4面, 4
    /// that of 3面 and 4面, 5 3面, 6 that of 2面 and 3面, 7 2面, 8 that of 1面 and 2面.
    static let kusariTsunagiDisk = diskOfEight("the textbook p.54-55, its four figures set down in this "
        + "repository's disk notation", [
        (1, 16), (17, 32),     // 1: 縦, 1面 ↔ 3面, clockwise
        (25, 10), (9, 26),     // 2: 横, 2面 ↔ 4面, anticlockwise
        (29, 12), (13, 28),    // 3: 左斜め, 1・2面の境 ↔ 3・4面の境, clockwise
        (21, 6), (5, 22),      // 4: 右斜め, 2・3面の境 ↔ 4・1面の境, anticlockwise
        (16, 17), (32, 1), (10, 9), (26, 25), (12, 13), (28, 29), (6, 5), (22, 21),
    ])

    /// **八つ土筆組's first two hands** (the textbook's p.56, 【1】 and 【2】): 縦 and 横 alone, the four
    /// threads on the borders left where they are.
    static let yatsuTsukushiFirstDisk = diskOfEight("the textbook p.56, its figures 1 and 2 set down in this "
        + "repository's disk notation", [
        (1, 16), (17, 32),     // 1: 縦, clockwise
        (25, 10), (9, 26),     // 2: 横, anticlockwise
        (16, 17), (32, 1), (10, 9), (26, 25),
    ])

    /// The stand both are worked on: a thread in the middle of each face and one on each border
    /// between two (「1〜4面の各中央、1〜4面の各境界上に、それぞれの糸を配置します」), evenly round.
    private static let facesAndBorders = [
        BraidStandHands.Face(number: 1, turn: 0, places: [1], clockwiseFirst: .left),
        BraidStandHands.Face(borderOf: 4, and: 1, turn: 0.125, place: 2),
        BraidStandHands.Face(number: 4, turn: 0.25, places: [3], clockwiseFirst: .far),
        BraidStandHands.Face(borderOf: 3, and: 4, turn: 0.375, place: 4),
        BraidStandHands.Face(number: 3, turn: 0.5, places: [5], clockwiseFirst: .right),
        BraidStandHands.Face(borderOf: 2, and: 3, turn: 0.625, place: 6),
        BraidStandHands.Face(number: 2, turn: 0.75, places: [7], clockwiseFirst: .near),
        BraidStandHands.Face(borderOf: 1, and: 2, turn: 0.875, place: 8),
    ]

    /// Two threads over against each other changed at once: the right hand's, said first, and
    /// the left hand's.
    private static func change(
        _ right: BraidStandHands.Name, _ left: BraidStandHands.Name, _ way: BraidStepWay
    ) -> BraidStandHands.StandHand {
        .init([.init(hand: .right, face: right, end: nil, toFace: left, spot: .face),
               .init(hand: .left, face: left, end: nil, toFace: right, spot: .face)], way: way)
    }

    // 縦: 1面の糸を右手で3面へ、3面の糸を左手で1面へ。この時計回りの移動は同時に。
    private static let upright = change(1, 3, .clockwise)
    // 横: 2面の糸を右手で4面へ、4面の糸を左手で2面へ。この反時計回りの移動は同時に。
    private static let flat = change(2, 4, .anticlockwise)
    // 左斜め: 1・2面の境界上の糸を右手で、3・4面の境界上の糸を左手で取り、入れ替える。時計回りに同時に。
    private static let leftSlant = change(.border(1, 2), .border(3, 4), .clockwise)
    // 右斜め: 2・3面の境界上の糸を右手で、4・1面の境界上の糸を左手で取り、入れ替える。反時計回りに同時に。
    private static let rightSlant = change(.border(2, 3), .border(4, 1), .anticlockwise)

    /// The textbook's p.54–55, 【1】〜【4】; 「糸の色は【組みはじめ】と同じ」 after the four.
    static let kusariTsunagi8StandHands = BraidStandHands(
        faces: facesAndBorders, hands: [upright, flat, leftSlant, rightSlant]
    )

    /// The textbook's p.56–57, 【1】〜【6】: 縦横 twice and the slants once.
    static let yatsuTsukushi8StandHands = BraidStandHands(
        faces: facesAndBorders, hands: [upright, flat, upright, flat, leftSlant, rightSlant]
    )

    /// **The colours of the textbook's starting figures** (p.54 and p.56, printed in the same
    /// two), measured on their bobbins and set on the nearest of the 30 by CIEDE2000
    /// (`Scripts/task133/choose_colouring.py`): the pink (0.88, 0.22, 0.52) 505 ローズ (ΔE 14.6),
    /// the teal (0.02, 0.63, 0.72) 528 ターコイズ (8.7). One pair is pink, 縦 in 鎖つなぎ組 and
    /// 右斜め in 八つ土筆組.
    private static func onePairPink(_ pink: Set<Int>) -> [ThreadAssignment] {
        byPlace(stand8, (1...8).map { pink.contains($0) ? "amerry-f-505" : "amerry-f-528" })
    }

    static let kusariTsunagi8Colouring = onePairPink([1, 5])
    static let yatsuTsukushi8Colouring = onePairPink([2, 6])

    /// **The measured values are empty**, as 角八つ組's are: the solid is the solved shape
    /// (`Scripts/task133/export/`). Its section is one dan, after which each pair has changed
    /// places; every thread is home after two.
    static let kusariTsunagi8Recipe = BraidRecipe(
        id: "kusari-tsunagi-8",
        name: String(localized: "braid.kusari-tsunagi-8.fullName"),
        source: BraidSource(book: .textbook, pages: 54...55),
        notation: kusariTsunagiDisk,
        colouring: kusariTsunagi8Colouring,
        shape: BraidShapeValues(),
        standHands: kusariTsunagi8StandHands
    )

    /// **Two tables in turn**: a table carries each thread once, and here the threads of 縦 and 横
    /// go twice a dan — 【1】 and 【2】, then 【3】〜【6】, which are 鎖つなぎ組's four. A dan leaves the
    /// upright and flat threads where they began and changes the slanting pairs.
    static let yatsuTsukushi8Recipe = BraidRecipe(
        id: "yatsu-tsukushi-8",
        name: String(localized: "braid.yatsu-tsukushi-8.fullName"),
        source: BraidSource(book: .textbook, pages: 56...57),
        rounds: [yatsuTsukushiFirstDisk, kusariTsunagiDisk],
        colouring: yatsuTsukushi8Colouring,
        shape: BraidShapeValues(),
        standHands: yatsuTsukushi8StandHands
    )

    // MARK: - Edo-yatsu (Task 009, Task 057, Task 123)

    /// **江戸八つ組, the textbook's p.64–65**: on the disk, one move a figure,
    /// ten figures, from 八つ金剛's starting slits 4・5, 12・13, 20・21, 28・29.
    ///
    /// | figure | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
    /// | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
    /// | slit | 4→11 | 28→4 | 20→28 | 12→20 | 11→12 | 5→30 | 13→5 | 21→13 | 29→21 | 30→29 |
    ///
    /// and 「1段目終了。スリット番号は【組みはじめ】と同じです」: **the slits do
    /// not drift**, and one dan braids every thread once. 【1】〜【4】 lift the
    /// anticlockwise thread of each pair and 【6】〜【9】 the clockwise one;
    /// **【5】 lifts the thread 【1】 laid, and 【10】 the one 【6】 laid**, each into
    /// the slit the figure before has just emptied (Task 057). Places 1, 3, 5, 7
    /// go two places on a dan and 2, 4, 6, 8 two back: two spirals turning
    /// opposite ways, home after four dan (`EdoYatsuTests`).
    ///
    /// **The step animation counts ten hands a dan, a figure a hand** (Task 123):
    /// 【5】 and 【10】 go over no thread, which would make them the hands before
    /// them settling (Task 068, eight hands a dan until Task 098), but the book
    /// draws and numbers each as a figure of its own.
    ///
    /// **The places are the solved section's thread numbers**
    /// (`Scripts/task123/export/`, `numbering`), and the ones the braid had until
    /// Task 098, so a project saved with it then has its colours where they were.
    static let edoYatsuDisk: BraidDiskNotation = {
        guard let disk = BookDiskKongo.rounds(
            source: "the textbook p.64-65 (江戸八つ組), its ten printed moves",
            placeOneOnward: edoYatsuStartingSlits,
            rounds: [[
                [(4, 11), (28, 4), (20, 28), (12, 20), (11, 12)],   // 【1】〜【5】: clockwise
                [(5, 30), (13, 5), (21, 13), (29, 21), (30, 29)],   // 【6】〜【10】: anticlockwise
            ]],
            everyNumberAHand: true
        )?.first else {
            preconditionFailure("the textbook's 江戸八つ組 does not run as a cycle of the eight-place stand")
        }
        return disk
    }()

    /// p.64's starting slits, places 1 to 8: 4・5, 12・13, 20・21, 28・29 — 八つ金剛's
    /// own, 4・5 the pair at the top of the figure.
    static let edoYatsuStartingSlits = BookDiskKongo.pairsAtPlaces([4, 5, 12, 13, 20, 21, 28, 29])

    /// **The colours of the textbook's starting figure** (p.64 「組みはじめ」): 4・20
    /// magenta, 5・21 生成り, 12・28 cyan, 13・29 yellow-green, each set on the 30
    /// (`Scripts/task123/choose_colouring.py`, CIEDE2000). The magenta (0.89, 0.31,
    /// 0.54) is 505 ローズ (ΔE 12.0), the cyan (0.06, 0.62, 0.73) 528 ターコイズ
    /// (9.8) and the yellow-green (0.74, 0.76, 0.48) 530 薄黄緑 (10.3, 517 薄緑 11.5
    /// next). **The 生成り is 501 オフホワイト**, where the figure prints a grey line
    /// (0.69, 0.70, 0.65, nearest 522 ライトグレー 4.6): a white thread drawn on white
    /// paper, and the photograph's thread is a cream (0.95, 0.92, 0.90, nearest 501).
    /// Until Task 098 this was 505, 501, 528 and 517 (Task 065).
    ///
    /// **The photograph above the figure is braided in other places**: 5・21 cyan,
    /// 12・28 yellow-green, 13・29 cream (Task 123), so its rows of stitches pair the
    /// colours otherwise.
    static let edoYatsu8Colouring = byPlace(stand8, [
        "amerry-f-505", "amerry-f-501",  // 4・5
        "amerry-f-528", "amerry-f-530",  // 12・13
        "amerry-f-505", "amerry-f-501",  // 20・21
        "amerry-f-528", "amerry-f-530",  // 28・29
    ])

    /// **The measured values are empty**, as 角八つ組's are: the solid is the
    /// solved shape (`Scripts/task123/export/`). The order round the braid is the
    /// stand's own.
    static let edoYatsu8Recipe = BraidRecipe(
        id: "edo-yatsu-8",
        name: String(localized: "braid.edo-yatsu-8.fullName"),
        source: BraidSource(book: .textbook, pages: 64...65),
        notation: edoYatsuDisk,
        colouring: edoYatsu8Colouring,
        shape: BraidShapeValues(),
        startingSlits: BraidStartingSlits(
            notchCount: BookDiskKongo.notchCount, placeOneOnward: edoYatsuStartingSlits
        ),
        // p.64 「1段目終了」 after ten figures.
        handsADan: 10
    )

    // MARK: - Yatsuse (Task 124)

    /// **八つ瀬組, the textbook's p.66–67**: on the disk, ten figures, from 江戸八つ組's
    /// starting slits, and the same slits hold the threads again after them (「1段目
    /// 終了」).
    ///
    /// | figure | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
    /// | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
    /// | slit | 12→11, 28→27 | 4→12 | 20→28 | 11→20 | 27→4 | 13→14, 29→30 | 5→29 | 21→13 | 14→5 | 30→21 |
    ///
    /// **A dan takes every thread where 江戸八つ組's does; what differs is what it goes
    /// over**: two threads, one of each way round (the book's 「二目飛び」), where
    /// 江戸八つ組's goes over one. That is the whole difference between the flat braid
    /// and the round one (`YatsuseTests`). 【1】 and 【6】 slide two threads a slit
    /// aside, so that the hands after them pass over both threads of a pair.
    ///
    /// **Every figure is a hand** (Task 123's `isAHand`), 【1】 and 【6】 of two threads
    /// at once: they go over none, but the book numbers and draws them.
    ///
    /// **The table is the book's own moves**, on the stand's notches: a slit beside a
    /// resting one is the notch beside its place's. `BookDiskKongo.rounds` is not used:
    /// it writes a carry as far as just short of the place it takes, which for a thread
    /// laid past both of a pair's is no longer the book's.
    static let yatsuseDisk: BraidDiskNotation = {
        let figures: [[(Int, Int)]] = [
            [(12, 11), (28, 27)], [(4, 12)], [(20, 28)], [(11, 20)], [(27, 4)],     // 【1】〜【5】: clockwise
            [(13, 14), (29, 30)], [(5, 29)], [(21, 13)], [(14, 5)], [(30, 21)],     // 【6】〜【10】: anticlockwise
        ]
        // The book's slit -> the stand's notch.
        let notches = [4: 1, 5: 5, 11: 8, 12: 9, 13: 13, 14: 14, 20: 17, 21: 21, 27: 24, 28: 25, 29: 29, 30: 30]
        let moves = figures.joined().compactMap { move in
            notches[move.0].flatMap { from in notches[move.1].map { BraidMove(from: from, to: $0) } }
        }
        return BraidDiskNotation(
            source: "the textbook p.66-67 (八つ瀬組), its ten printed figures",
            notchCount: BookDiskKongo.standNotchCount(places: 8),
            standPositionByRestingNotch: diskRestingNotchesForEight,
            moves: moves,
            threadsPerStep: 1,
            bookSteps: figures.map { figure in
                BraidBookStep(moves: figure.map { BraidMove(from: $0.0, to: $0.1) }, isAHand: true)
            }
        )
    }()

    /// p.66's starting slits, places 1 to 8: 江戸八つ組's and 八つ金剛's.
    static let yatsuseStartingSlits = edoYatsuStartingSlits

    /// **The colours of the textbook's starting figure** (p.66 「組みはじめ」): the four of
    /// 江戸八つ組's p.64 on the same slits, measured again and the same on the 30
    /// (`Scripts/task124/choose_colouring.py`): 4・20 magenta (0.89, 0.32, 0.56), 505
    /// ローズ (ΔE 12.1); 12・28 cyan (0.08, 0.64, 0.73), 528 ターコイズ (8.7); 13・29
    /// yellow-green (0.74, 0.77, 0.47), 530 薄黄緑 (10.4). **The 生成り of 5・21 is 501
    /// オフホワイト**, as 江戸八つ組's, where the figure prints a grey line (nearest 522
    /// ライトグレー, 4.2).
    ///
    /// **The photograph above the figure is braided in these places** (Task 124), as
    /// 江戸八つ組's is not.
    static let yatsuse8Colouring = byPlace(stand8, [
        "amerry-f-505", "amerry-f-501",  // 4・5
        "amerry-f-528", "amerry-f-530",  // 12・13
        "amerry-f-505", "amerry-f-501",  // 20・21
        "amerry-f-528", "amerry-f-530",  // 28・29
    ])

    /// **The measured values are empty**, as 江戸八つ組's are: the solid is the solved
    /// shape (`Scripts/task124/export/`), whose thread numbers are these places.
    static let yatsuse8Recipe = BraidRecipe(
        id: "yatsuse-8",
        name: String(localized: "braid.yatsuse-8.fullName"),
        source: BraidSource(book: .textbook, pages: 66...67),
        notation: yatsuseDisk,
        colouring: yatsuse8Colouring,
        shape: BraidShapeValues(),
        startingSlits: BraidStartingSlits(
            notchCount: BookDiskKongo.notchCount, placeOneOnward: yatsuseStartingSlits
        ),
        // p.67 「1段目終了」 after ten figures.
        handsADan: 10
    )

    // MARK: - Kara-yatsu (Task 125)

    /// **唐八つ組, the textbook's p.60–61**: on the disk, seven figures, from 江戸八つ組's
    /// starting slits, which hold the threads again after them.
    ///
    /// | figure | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
    /// | --- | --- | --- | --- | --- | --- | --- | --- |
    /// | slit | 4→14 | 5→27 | 20→30 | 21→11 | 12→20, 29→21 | 13→5, 28→4 | 11→12, 14→13, 30→29, 27→28 |
    ///
    /// The north pair and then the south pair cross and lie down outside the east and the
    /// west ones (【1】〜【4】), whose threads take the places they left (【5】, 【6】): the
    /// round stand's four hands (the recipe book's p.50), a thread at a time.
    ///
    /// **【3】 before 【4】 matters**, though the book allows either (p.61): the second of a
    /// crossing goes over the first. The other way about every thread still goes to the
    /// same place, but the south pair crosses the other way, and the cord is another one
    /// (`docs/tasks/125-kara-yatsu-from-silks.md`).
    ///
    /// **Every figure is a hand** (Task 123's `isAHand`), 【7】 of four threads slid a slit
    /// back to the starting slits: the book numbers and draws it.
    static let karaYatsuDisk: BraidDiskNotation = {
        let figures: [[(Int, Int)]] = [
            [(4, 14)], [(5, 27)], [(20, 30)], [(21, 11)],
            [(12, 20), (29, 21)], [(13, 5), (28, 4)], [(11, 12), (14, 13), (30, 29), (27, 28)],
        ]
        // The book's slit -> the stand's notch.
        let notches = [4: 1, 5: 5, 11: 8, 12: 9, 13: 13, 14: 14, 20: 17, 21: 21, 27: 24, 28: 25, 29: 29, 30: 30]
        let moves = figures.joined().compactMap { move in
            notches[move.0].flatMap { from in notches[move.1].map { BraidMove(from: from, to: $0) } }
        }
        return BraidDiskNotation(
            source: "the textbook p.60-61 (唐八つ組), its seven printed figures",
            notchCount: BookDiskKongo.standNotchCount(places: 8),
            standPositionByRestingNotch: diskRestingNotchesForEight,
            moves: moves,
            threadsPerStep: 1,
            bookSteps: figures.map { figure in
                BraidBookStep(moves: figure.map { BraidMove(from: $0.0, to: $0.1) }, isAHand: true)
            }
        )
    }()

    /// p.60's starting slits, places 1 to 8: 江戸八つ組's and 八つ瀬組's.
    static let karaYatsuStartingSlits = edoYatsuStartingSlits

    /// **The colours of the textbook's starting figure** (p.60 「組みはじめ」), measured
    /// (`Scripts/task125/choose_colouring.py`): the north and the south pairs salmon
    /// (0.97, 0.71, 0.64), 504 ピーチ (ΔE 8.1), the east and the west ones violet (0.59,
    /// 0.44, 0.66), 511 紫 (13.0). The photograph above the figure is braided in these
    /// places: each 「く」 has one colour, and the two take turns a dan.
    static let karaYatsu8Colouring = byPlace(stand8, [
        "amerry-f-504", "amerry-f-504",  // 4・5
        "amerry-f-511", "amerry-f-511",  // 12・13
        "amerry-f-504", "amerry-f-504",  // 20・21
        "amerry-f-511", "amerry-f-511",  // 28・29
    ])

    /// **The measured values are empty**, as 江戸八つ組's are: the solid is the solved
    /// shape (`Scripts/task125/export/`), whose thread numbers are these places.
    static let karaYatsu8Recipe = BraidRecipe(
        id: "kara-yatsu-8",
        name: String(localized: "braid.kara-yatsu-8.fullName"),
        source: BraidSource(book: .textbook, pages: 60...61),
        notation: karaYatsuDisk,
        colouring: karaYatsu8Colouring,
        shape: BraidShapeValues(),
        startingSlits: BraidStartingSlits(
            notchCount: BookDiskKongo.notchCount, placeOneOnward: karaYatsuStartingSlits
        ),
        // p.61 「1段目終了」 after seven figures.
        handsADan: 7
    )

    // MARK: - Kawari-kara-yatsu (Task 134)

    /// **変わり唐八つ組, the textbook's p.62–63**: 唐八つ組's seven figures from the same
    /// starting slits, **with its fifth and sixth the other way about**.
    ///
    /// | figure | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
    /// | --- | --- | --- | --- | --- | --- | --- | --- |
    /// | slit | 4→14 | 5→27 | 20→30 | 21→11 | 13→5, 28→4 | 12→20, 29→21 | 11→12, 14→13, 30→29, 27→28 |
    ///
    /// Every thread goes where 唐八つ組's does, and the same way round. What differs is which
    /// of two neighbours passes over the other, 3 or 4 of the east pair and 7 or 8 of the
    /// west one: here 4 and 7, whose turn is first, pass over the two still in their slits.
    /// **It is another cord** (`Scripts/task134/wound.py`), and its two faces are not alike
    /// (`docs/tasks/134-kawari-kara-yatsu-from-silks.md`).
    ///
    /// **【3】 before 【4】 matters**, though the book allows either (p.63), as in 唐八つ組.
    static let kawariKaraYatsuDisk: BraidDiskNotation = {
        let figures: [[(Int, Int)]] = [
            [(4, 14)], [(5, 27)], [(20, 30)], [(21, 11)],
            [(13, 5), (28, 4)], [(12, 20), (29, 21)], [(11, 12), (14, 13), (30, 29), (27, 28)],
        ]
        // The book's slit -> the stand's notch.
        let notches = [4: 1, 5: 5, 11: 8, 12: 9, 13: 13, 14: 14, 20: 17, 21: 21, 27: 24, 28: 25, 29: 29, 30: 30]
        let moves = figures.joined().compactMap { move in
            notches[move.0].flatMap { from in notches[move.1].map { BraidMove(from: from, to: $0) } }
        }
        return BraidDiskNotation(
            source: "the textbook p.62-63 (変わり唐八つ組), its seven printed figures",
            notchCount: BookDiskKongo.standNotchCount(places: 8),
            standPositionByRestingNotch: diskRestingNotchesForEight,
            moves: moves,
            threadsPerStep: 1,
            bookSteps: figures.map { figure in
                BraidBookStep(moves: figure.map { BraidMove(from: $0.0, to: $0.1) }, isAHand: true)
            }
        )
    }()

    /// **The colours of the textbook's starting figure** (p.62 「組みはじめ」), measured
    /// (`Scripts/task134/choose_colouring.py`): 唐八つ組's own two in the same places, the
    /// north and the south pairs salmon (0.96, 0.69, 0.62), 504 ピーチ (ΔE 8.0), the east and
    /// the west ones violet (0.58, 0.44, 0.66), 511 紫 (13.0). The photograph above the figure
    /// is braided so.
    static let kawariKaraYatsu8Colouring = karaYatsu8Colouring

    /// **The measured values are empty**, as 唐八つ組's are: the solid is the solved shape
    /// (`Scripts/task134/export/`), whose thread numbers are these places.
    static let kawariKaraYatsu8Recipe = BraidRecipe(
        id: "kawari-kara-yatsu-8",
        name: String(localized: "braid.kawari-kara-yatsu-8.fullName"),
        source: BraidSource(book: .textbook, pages: 62...63),
        notation: kawariKaraYatsuDisk,
        colouring: kawariKaraYatsu8Colouring,
        shape: BraidShapeValues(),
        startingSlits: BraidStartingSlits(
            notchCount: BookDiskKongo.notchCount, placeOneOnward: karaYatsuStartingSlits
        ),
        // p.63 「1段目終了」 after seven figures.
        handsADan: 7
    )

    // MARK: - Edo-genji (Task 126)

    /// Twelve of book C's sixteen resting notches (`diskRestingNotches`): its north and its
    /// south pairs' outer notches are left empty. Place 1 is 1面's left thread, and the
    /// places run clockwise: 1・2 on 1面, 3–6 on 4面, 7・8 on 3面, 9–12 on 2面.
    static let edoGenjiRestingNotches: [Int: Int] = [
        2: 1, 5: 2, 9: 3, 10: 4, 13: 5, 14: 6, 18: 7, 21: 8, 25: 9, 26: 10, 29: 11, 30: 12,
    ]

    /// **江戸源氏組, the textbook's p.74–75, set down in book C's disk notation**: four hands
    /// a dan, two threads each.
    ///
    /// The book works it on the round stand. **Every hand is one of 十六平源氏組's**, so the
    /// moves are Fig.20's own (`hiraGenjiDisk`): 1 and 2 are the carries of its inner
    /// threads of 3面 and 1面, 3 and 4 those of 4面's and 2面's outer ones, and the tidies are
    /// the same. What 江戸源氏組 has not is the outer threads of 1面 and 3面.
    ///
    /// **A hand is one instant**, as 角八つ組's: the book draws its two threads in one
    /// figure and does not say which goes first. They pass on either side of the middle.
    ///
    /// The recipe book's p.59 prints the same four; its fifth figure only sets the threads
    /// back in their places.
    static let edoGenjiDisk = BraidDiskNotation(
        source: "the textbook p.74-75, its four figures set down in book C's disk notation",
        notchCount: 32,
        standPositionByRestingNotch: edoGenjiRestingNotches,
        moves: [
            (21, 3), (18, 4),      // 1: 3面の左・右 → 1面の中央
            (2, 21), (5, 18),      // 2: 1面の左・右 → 3面の左・右
            (9, 28), (14, 27),     // 3: 4面の奥・手前 → 2面の中央
            (30, 11), (25, 12),    // 4: 2面の奥・手前 → 4面の中央
            (3, 2), (4, 5),
            (29, 30), (28, 29), (26, 25), (27, 26),
            (10, 9), (11, 10), (13, 14), (12, 13),
        ].map(BraidMove.init(from:to:)),
        threadsPerStep: 2,
        stepReading: .oneStepAnInstant
    )

    /// **The hands as the textbook's figures draw them** (p.74–75), for the step animation:
    /// 丸源氏組's 「丸源氏手取り」 throughout, on faces of two and of four. 「1段目終了」
    /// after four; 「3本取りの糸束の色は2段ごとに戻ります」.
    ///
    /// **The faces are the braid's own** (組みはじめ): two threads on 1面 and on 3面, the
    /// thick ones, and four on 4面 and on 2面. **The stand draws a thick thread as it does a
    /// thin one**, as 十六平源氏組's two sizes are.
    static let edoGenji12StandHands = BraidStandHands(
        faces: [
            BraidStandHands.Face(number: 1, turn: 0, places: [1, 2], clockwiseFirst: .left),
            BraidStandHands.Face(number: 4, turn: 0.25, places: [3, 4, 5, 6], clockwiseFirst: .far),
            BraidStandHands.Face(number: 3, turn: 0.5, places: [7, 8], clockwiseFirst: .right),
            BraidStandHands.Face(number: 2, turn: 0.75, places: [9, 10, 11, 12], clockwiseFirst: .near),
        ],
        hands: [
            // 1: 3面の左側の糸を左手で、右側の糸を右手で取り、1面の中央へ。
            .init([.init(hand: .left, face: 3, end: .left, toFace: 1, spot: .centre(.left)),
                   .init(hand: .right, face: 3, end: .right, toFace: 1, spot: .centre(.right))]),
            // 2: 1面の左端の糸を左手で取り3面の左側へ、右端の糸を右手で取り3面の右側に。
            .init([.init(hand: .left, face: 1, end: .left, toFace: 3, spot: .end(.left)),
                   .init(hand: .right, face: 1, end: .right, toFace: 3, spot: .end(.right))]),
            // 3: 4面の奥の糸を右手で、手前の糸を左手で取り、2面の中央へ。
            .init([.init(hand: .right, face: 4, end: .far, toFace: 2, spot: .centre(.far)),
                   .init(hand: .left, face: 4, end: .near, toFace: 2, spot: .centre(.near))]),
            // 4: 2面の奥の糸を右手で、手前の糸を左手で取り、4面の中央へ。
            .init([.init(hand: .right, face: 2, end: .far, toFace: 4, spot: .centre(.far)),
                   .init(hand: .left, face: 2, end: .near, toFace: 4, spot: .centre(.near))]),
        ]
    )

    /// **The colours of the textbook's starting figure** (p.74 「組みはじめ」), measured on its
    /// bobbins (`Scripts/task126/choose_colouring.py`), each its nearest of the 30: 1面's yellow
    /// (0.93, 0.73, 0.32) is 503 マスタード (ΔE 6.2), 3面's violet (0.45, 0.28, 0.56) 511 紫
    /// (4.9), and the teal of 4面 and 2面 (0.02, 0.59, 0.68) 528 ターコイズ (9.6). The
    /// photograph above the figure is braided in these places: the 「ハート」 down the middle
    /// are yellow and violet by turns, the two edges teal.
    static let edoGenji12Colouring = byPlace(stand12, [
        "amerry-f-503", "amerry-f-503",                                    // 1面 左・右
        "amerry-f-528", "amerry-f-528", "amerry-f-528", "amerry-f-528",    // 4面 奥から手前
        "amerry-f-511", "amerry-f-511",                                    // 3面 右・左
        "amerry-f-528", "amerry-f-528", "amerry-f-528", "amerry-f-528",    // 2面 手前から奥
    ])

    /// **The measured values are empty**, as 角八つ組's are: the solid is the solved shape
    /// (`Scripts/task126/export/`), whose thread numbers are these places.
    static let edoGenji12Recipe = BraidRecipe(
        id: "edo-genji-12",
        name: String(localized: "braid.edo-genji-12.fullName"),
        source: BraidSource(book: .textbook, pages: 74...75),
        notation: edoGenjiDisk,
        colouring: edoGenji12Colouring,
        shape: BraidShapeValues(),
        standHands: edoGenji12StandHands
    )

    // MARK: - Juni-hirakara (Task 127)

    /// Twelve of book C's sixteen resting notches: its east and its west groups' outer ones
    /// are left empty, where 江戸源氏組's stand leaves its north's and its south's. Place 1 is
    /// 1面's left thread, and the places run clockwise: 1–4 on 1面, 5・6 on 4面, 7–10 on 3面,
    /// 11・12 on 2面.
    static let juniHirakaraRestingNotches: [Int: Int] = [
        1: 1, 2: 2, 5: 3, 6: 4, 10: 5, 13: 6, 17: 7, 18: 8, 21: 9, 22: 10, 26: 11, 29: 12,
    ]

    /// **十二平唐組, the textbook's p.72–73, set down in book C's disk notation**: four hands a
    /// dan, two threads each.
    ///
    /// **The two threads of 【1】 cross, and those of 【2】**, and which goes over the other
    /// makes the braid: the other way about it is this one's mirror
    /// (`docs/tasks/127-juni-hirakara-from-silks.md`). The text does not say; the figures draw
    /// the lower thread's arrow broken where they meet. It is set down first here, so a hand is
    /// two instants (`.oneThreadAnInstant`). The threads of 【3】 and 【4】 never meet, and either
    /// first is the same braid.
    static let juniHirakaraDisk = BraidDiskNotation(
        source: "the textbook p.72-73, its four figures set down in book C's disk notation",
        notchCount: 32,
        standPositionByRestingNotch: juniHirakaraRestingNotches,
        moves: [
            (2, 14), (5, 25),      // 1: 1面の左から2番目 → 4面の手前、その上を、右から2番目 → 2面の手前
            (18, 30), (21, 9),     // 2: 3面の右から2番目 → 2面の奥、その上を、左から2番目 → 4面の奥
            (26, 32), (13, 7),     // 3: 2面の手前から2番目 → 1面の左端、4面の手前から2番目 → 1面の右端
            (29, 23), (10, 16),    // 4: 2面の中央 → 3面の左端、4面の中央 → 3面の右端
            (1, 2), (32, 1), (6, 5), (7, 6),
            (9, 10), (14, 13),
            (17, 18), (16, 17), (22, 21), (23, 22),
            (25, 26), (30, 29),
        ].map(BraidMove.init(from:to:)),
        threadsPerStep: 2
    )

    /// **The hands as the textbook's figures draw them** (p.72–73), for the step animation:
    /// its 「平唐手取り」, the hands crossed to take the threads (【1】, 【2】). 「1段目終了」 after
    /// four; 「糸の色は3段ごとに戻ります」.
    ///
    /// **The thread that goes under is carried first**, and the other over it
    /// (`StandHand.crosses`), as 唐八つ組's crossings are shown.
    static let juniHirakara12StandHands = BraidStandHands(
        faces: [
            BraidStandHands.Face(number: 1, turn: 0, places: [1, 2, 3, 4], clockwiseFirst: .left),
            BraidStandHands.Face(number: 4, turn: 0.25, places: [5, 6], clockwiseFirst: .far),
            BraidStandHands.Face(number: 3, turn: 0.5, places: [7, 8, 9, 10], clockwiseFirst: .right),
            BraidStandHands.Face(number: 2, turn: 0.75, places: [11, 12], clockwiseFirst: .near),
        ],
        hands: [
            // 1: 1面の左から2番目の糸を右手で4面の手前へ、右から2番目の糸を左手で2面の手前へ。
            .init([.init(hand: .right, face: 1, end: .left, fromTheEnd: 1, toFace: 4, spot: .end(.near)),
                   .init(hand: .left, face: 1, end: .right, fromTheEnd: 1, toFace: 2, spot: .end(.near))], crosses: true),
            // 2: 3面の右から2番目の糸を左手で2面の奥へ、左から2番目の糸を右手で4面の奥へ。
            .init([.init(hand: .left, face: 3, end: .right, fromTheEnd: 1, toFace: 2, spot: .end(.far)),
                   .init(hand: .right, face: 3, end: .left, fromTheEnd: 1, toFace: 4, spot: .end(.far))], crosses: true),
            // 3: 2面の手前から2番目の糸を左手で1面の左端へ、4面の手前から2番目の糸を右手で1面の右端へ。
            .init([.init(hand: .left, face: 2, end: .near, fromTheEnd: 1, toFace: 1, spot: .end(.left)),
                   .init(hand: .right, face: 4, end: .near, fromTheEnd: 1, toFace: 1, spot: .end(.right))]),
            // 4: 2面の中央の糸を左手で3面の左端へ、4面の中央の糸を右手で3面の右端へ。
            .init([.init(hand: .left, middleOf: 2, toFace: 3, spot: .end(.left)),
                   .init(hand: .right, middleOf: 4, toFace: 3, spot: .end(.right))]),
        ]
    )

    /// **The colours of the textbook's starting figure** (p.72 「組みはじめ」), measured on its
    /// bobbins (`Scripts/task127/choose_colouring.py`), each its nearest of the 30: the yellow
    /// (0.93, 0.74, 0.39) of 1面, 2面 and 4面 is 503 マスタード (ΔE 8.0), the teal of 3面's two
    /// ends (0.01, 0.59, 0.70) 528 ターコイズ (10.4), and the violet between them (0.45, 0.28,
    /// 0.57) 511 紫 (4.9): 江戸源氏組's three. The photograph above the figure is braided in
    /// these places: on one side teal and violet stand between the yellow, and the other is
    /// yellow, its two edges showing the teal and the violet.
    static let juniHirakara12Colouring = byPlace(stand12, [
        "amerry-f-503", "amerry-f-503", "amerry-f-503", "amerry-f-503",    // 1面 左から右
        "amerry-f-503", "amerry-f-503",                                    // 4面 奥・手前
        "amerry-f-528", "amerry-f-511", "amerry-f-511", "amerry-f-528",    // 3面 右から左
        "amerry-f-503", "amerry-f-503",                                    // 2面 手前・奥
    ])

    /// **The measured values are empty**, as 江戸源氏組's are: the solid is the solved shape
    /// (`Scripts/task127/export/`), whose thread numbers are these places.
    static let juniHirakara12Recipe = BraidRecipe(
        id: "juni-hirakara-12",
        name: String(localized: "braid.juni-hirakara-12.fullName"),
        source: BraidSource(book: .textbook, pages: 72...73),
        notation: juniHirakaraDisk,
        colouring: juniHirakara12Colouring,
        shape: BraidShapeValues(),
        standHands: juniHirakara12StandHands
    )

    // MARK: - Ayasugi (Task 128)

    /// Six notches at 1面 and six at 3面, none at the sides: the threads stand in threes, with
    /// two notches open between the threes for the two hands that lay a thread there. Place 1
    /// is 1面's left thread, and the places run clockwise: 1–6 on 1面, 7–12 on 3面.
    static let ayasugiRestingNotches: [Int: Int] = [
        32: 1, 1: 2, 2: 3, 5: 4, 6: 5, 7: 6, 16: 7, 17: 8, 18: 9, 21: 10, 22: 11, 23: 12,
    ]

    /// **綾杉組, the textbook's p.76–77, set down in book C's disk notation**: six hands a dan,
    /// two threads each, 【3】 and 【5】 as 【1】, 【4】 and 【6】 as 【2】. After each hand its six
    /// threads are moved on a notch, into the places the figures draw them in.
    ///
    /// **A hand is one instant**: the book moves its two threads together
    /// (「この時計回りの移動は同時に行います」).
    ///
    /// **The way round is not told here.** The book takes 【1】's threads clockwise, 215° each —
    /// the long way, over the seven threads on it — and a move of this notation is read the short
    /// way. A method is where each thread goes and nothing of the way (`BraidMethod`); the way is
    /// the stand hands' (`ayasugi12StandHands`) and the solved section's
    /// (`docs/tasks/128-ayasugi-from-silks.md`).
    static let ayasugiDisk: BraidDiskNotation = {
        let clockwise = [
            (32, 19), (16, 3),                                     // 1: 1面の左端 → 3面の中央、3面の右端 → 1面の中央
            (1, 32), (2, 1), (3, 2), (17, 16), (18, 17), (19, 18),
        ]
        let anticlockwise = [
            (7, 20), (23, 4),                                      // 2: 1面の右端 → 3面の中央、3面の左端 → 1面の中央
            (6, 7), (5, 6), (4, 5), (22, 23), (21, 22), (20, 21),
        ]
        return BraidDiskNotation(
            source: "the textbook p.76-77, its six figures set down in book C's disk notation",
            notchCount: 32,
            standPositionByRestingNotch: ayasugiRestingNotches,
            moves: (0..<3).flatMap { _ in clockwise + anticlockwise }.map(BraidMove.init(from:to:)),
            threadsPerStep: 2,
            stepReading: .oneStepAnInstant
        )
    }()

    /// **The hands as the textbook's figures draw them** (p.76–77), for the step animation: the
    /// left end of 1面 and the right end of 3面 clockwise to the middles of the faces opposite,
    /// then the right end and the left end anticlockwise, three times over. 「1段目終了」 after
    /// six.
    ///
    /// **No thread stands on 2面 or 4面**, and the middles of 1面 and 3面 are kept open
    /// (「中央スペース」, about 4 cm). The book draws them open again at every figure: after a
    /// hand it lifts the six threads of the group, and lets them go together.
    static let ayasugi12StandHands: BraidStandHands = {
        // 1・3・5: 1面の左端の糸を右手で3面の中央へ、3面の右端の糸を左手で1面の中央へ。時計回り。
        let clockwise = BraidStandHands.StandHand([
            .init(hand: .right, face: 1, end: .left, toFace: 3, spot: .centre(.right)),
            .init(hand: .left, face: 3, end: .right, toFace: 1, spot: .centre(.left)),
        ], way: .clockwise)
        // 2・4・6: 1面の右端の糸を左手で3面の中央へ、3面の左端の糸を右手で1面の中央へ。反時計回り。
        let anticlockwise = BraidStandHands.StandHand([
            .init(hand: .left, face: 1, end: .right, toFace: 3, spot: .centre(.left)),
            .init(hand: .right, face: 3, end: .left, toFace: 1, spot: .centre(.right)),
        ], way: .anticlockwise)
        return BraidStandHands(
            faces: [
                BraidStandHands.Face(number: 1, turn: 0, places: Array(1...6), clockwiseFirst: .left, openInTheMiddle: 1),
                BraidStandHands.Face(number: 4, turn: 0.25, places: [], clockwiseFirst: .far),
                BraidStandHands.Face(number: 3, turn: 0.5, places: Array(7...12), clockwiseFirst: .right, openInTheMiddle: 1),
                BraidStandHands.Face(number: 2, turn: 0.75, places: [], clockwiseFirst: .near),
            ],
            hands: (0..<3).flatMap { _ in [clockwise, anticlockwise] }
        )
    }()

    /// **The colours of the textbook's starting figure** (p.76 「組みはじめ」), measured on its
    /// bobbins (`Scripts/task128/choose_colouring.py`), each its nearest of the 30: the black
    /// (0.38, 0.39, 0.38) of the group that goes clockwise — 1面's left three and 3面's right
    /// three — is 526 チャコール (ΔE 12.6), and the pink (0.92, 0.62, 0.67) of the other 505
    /// ローズ (12.6). The photograph above the figure is braided so: a pink line down the middle
    /// between two black edges.
    static let ayasugi12Colouring = byPlace(stand12, [
        "amerry-f-526", "amerry-f-526", "amerry-f-526", "amerry-f-505", "amerry-f-505", "amerry-f-505",    // 1面 左から右
        "amerry-f-526", "amerry-f-526", "amerry-f-526", "amerry-f-505", "amerry-f-505", "amerry-f-505",    // 3面 右から左
    ])

    /// **The measured values are empty**, as 十二平唐組's are: the solid is the solved shape
    /// (`Scripts/task128/export/`), whose thread numbers are these places. **Its section is two
    /// hands, a third of a dan** (Task 128): 【1】 and 【2】 leave the stand as they found it, but
    /// for which thread is where.
    static let ayasugi12Recipe = BraidRecipe(
        id: "ayasugi-12",
        name: String(localized: "braid.ayasugi-12.fullName"),
        source: BraidSource(book: .textbook, pages: 76...77),
        notation: ayasugiDisk,
        colouring: ayasugi12Colouring,
        shape: BraidShapeValues(),
        standHands: ayasugi12StandHands
    )

    // MARK: - Juni-kongo (Task 071, Task 130)

    /// **十二金剛組 S, the textbook's p.41**: 八つ金剛組's braid with twelve threads, six spirals
    /// where it has four. Three hands a dan, two threads each, 「17の糸を3に、1の糸を19に」;
    /// 「1段目終了」 leaves every slit one on, clockwise, and two dan braid every thread once.
    ///
    /// Transcribed in Task 071, taken out with the braids not yet solved (Task 098) and back
    /// with its shape (Task 130). **The identifier and the places are the ones it had**, so a
    /// project saved before Task 098 opens with this braid chosen and its colours where they were.
    static let juniKongoSDisk = kongoDisk(
        "the textbook p.41 (12S-スパイラル), one printed dan and its drift",
        startingSlits: juniKongoStartingSlits,
        printedDan: [(17, 3), (1, 19), (12, 30), (28, 14), (22, 8), (6, 24)],
        driftPerDan: 1
    )

    /// **十二金剛組 Z, the textbook's p.40, from its own figures** and not reflected from S. It
    /// starts in the same slits; that every slit of it is p.41's n at 3 − n is a check
    /// (`JuniKongoTests`). A dan leaves every slit one back.
    static let juniKongoZDisk = kongoDisk(
        "the textbook p.40 (12Z-スパイラル), one printed dan and its drift",
        startingSlits: juniKongoStartingSlits,
        printedDan: [(2, 16), (18, 32), (7, 21), (23, 5), (29, 11), (13, 27)],
        driftPerDan: -1
    )

    /// p.40–41's starting slits, places 1 to 12. **The six pairs are not evenly apart** — 5, 6, 5,
    /// 5, 6 and 5 slits from one to the next, for thirty-two do not go into six — and the stand is
    /// drawn as the book's figure is, slits 4 and 5 either side of the top.
    static let juniKongoStartingSlits = BraidStartingSlits(
        notchCount: BookDiskKongo.notchCount,
        placeOneOnward: BookDiskKongo.pairsAtPlaces([1, 2, 6, 7, 12, 13, 17, 18, 22, 23, 28, 29]),
        slitAtTheTop: 4.5
    )

    /// One of 十二金剛組's and 十六金剛組's four, from its page's printed dan and drift.
    private static func kongoDisk(
        _ source: String, startingSlits: BraidStartingSlits, printedDan: [(Int, Int)], driftPerDan: Int
    ) -> BraidDiskNotation {
        guard let disk = BookDiskKongo.cycle(
            source: source, placeOneOnward: startingSlits.placeOneOnward, printedDan: printedDan,
            driftPerDan: driftPerDan, movesAPrintedStep: 2
        ) else {
            preconditionFailure("\(source) does not run as a cycle of its stand")
        }
        return disk
    }

    /// **The colours of the textbook's starting figures** (p.41 and p.40), a pair and the pair
    /// opposite one colour, the same in the same slits on both pages, each its nearest of the 30
    /// by CIEDE2000 (`Scripts/task130/choose_colouring.py`): the vermilion of 1・2 and 17・18
    /// (0.96, 0.53, 0.41) 506 オレンジ (ΔE 13.0), the salmon of 6・7 and 22・23 (0.97, 0.71, 0.64)
    /// 504 ピーチ (8.0) and the greyish mauve of 12・13 and 28・29 (0.80, 0.73, 0.70) 522
    /// ライトグレー (8.5). No two came to one colour.
    static let juniKongo12Colouring = byPlace(stand12, [
        "amerry-f-506", "amerry-f-506",  // 1・2
        "amerry-f-504", "amerry-f-504",  // 6・7
        "amerry-f-522", "amerry-f-522",  // 12・13
        "amerry-f-506", "amerry-f-506",  // 17・18
        "amerry-f-504", "amerry-f-504",  // 22・23
        "amerry-f-522", "amerry-f-522",  // 28・29
    ])

    /// **The measured values are empty**, as 八つ金剛組's are: the solid is the solved shape
    /// (`Scripts/task130/export/`), whose thread numbers are these places. Its section is one dan.
    static let juniKongoS12Recipe = BraidRecipe(
        id: "juni-kongo-s-12",
        name: String(localized: "braid.juni-kongo-s-12.fullName"),
        source: BraidSource(book: .textbook, page: 41),
        notation: juniKongoSDisk,
        colouring: juniKongo12Colouring,
        shape: BraidShapeValues(),
        startingSlits: juniKongoStartingSlits,
        // p.41 「1段目終了」 after three numbers.
        handsADan: 3
    )

    static let juniKongoZ12Recipe = BraidRecipe(
        id: "juni-kongo-z-12",
        name: String(localized: "braid.juni-kongo-z-12.fullName"),
        source: BraidSource(book: .textbook, page: 40),
        notation: juniKongoZDisk,
        colouring: juniKongo12Colouring,
        shape: BraidShapeValues(),
        startingSlits: juniKongoStartingSlits,
        handsADan: 3
    )

    // MARK: - Juni-kongo gaeshi (Task 140)

    /// **十二金剛返し組 (12S&Z-スパイラル), from the textbook's p.42–43**: 十二金剛組's dan, six of S, a
    /// hand-over, six of Z and a hand-over back, as 八つ金剛返し組 and 十六金剛返し組 are of theirs. After
    /// the hand-over back every thread is on the slit it began at.
    ///
    /// **Z begins with the pair the book's [6] has** (7→21 and 23→5), and not with the one p.40 does,
    /// whose dan is this one in another order: which pair is braided first after a hand-over is part of
    /// what the turn looks like.
    ///
    /// **[5] and [10] lift six threads in one figure**; each is a hand here, as in the other two. All
    /// four runs are in the slits the book prints: the pairs stand there when each begins. (The six
    /// pairs are not evenly apart on the disk, so a figure is right only where the book has them.)
    static let juniKongoGaeshiRounds: [BraidDiskNotation] = {
        let s = [(17, 3), (1, 19), (12, 30), (28, 14), (6, 24), (22, 8)]                 // p.42 [1]–[3]
        let z = [(7, 21), (23, 5), (12, 26), (28, 10), (18, 32), (2, 16)]                // p.42 [6]–[8]
        let over = [(8, 6), (13, 11), (19, 17), (24, 22), (29, 27), (3, 1)]              // p.42 [5]
        let back = [(32, 2), (5, 7), (11, 13), (16, 18), (21, 23), (27, 29)]             // p.43 [10]
        func sDan(_ times: Int) -> [(Int, Int)] { BookDiskKongo.dan(s, driftPerDan: 1, times: times) }
        func zDan(_ times: Int) -> [(Int, Int)] { BookDiskKongo.dan(z, driftPerDan: -1, times: times) }
        guard let rounds = BookDiskKongo.rounds(
            source: "the textbook p.42–43 (十二金剛返し組)",
            placeOneOnward: juniKongoStartingSlits.placeOneOnward,
            rounds: [
                [sDan(0), sDan(1)], [sDan(2), sDan(3)], [sDan(4), sDan(5), over],
                [zDan(0), zDan(1)], [zDan(2), zDan(3)], [zDan(4), zDan(5), back],
            ],
            names: Array(repeating: String(localized: "steps.table.s"), count: 3)
                + Array(repeating: String(localized: "steps.table.z"), count: 3),
            handOverName: String(localized: "steps.handOver"),
            movesAPrintedStep: 2
        ) else {
            preconditionFailure("the textbook's 十二金剛返し組 does not run on the twelve-place stand")
        }
        return rounds
    }()

    /// The solid is the solved shape (`Scripts/task140/export/`), whose section is the whole round:
    /// twelve dan and the two hand-overs. It begins in 十二金剛組's slits (p.42), so its places are theirs;
    /// and **its starting figure has 十二金剛組's colours in the same slits**
    /// (`Scripts/task140/choose_colouring.py`), so its colouring is theirs too.
    static let juniKongoGaeshi12Recipe = BraidRecipe(
        id: "juni-kongo-gaeshi-12",
        name: String(localized: "braid.juni-kongo-gaeshi-12.fullName"),
        source: BraidSource(book: .textbook, pages: 42...43),
        rounds: juniKongoGaeshiRounds,
        colouring: juniKongo12Colouring,
        shape: BraidShapeValues(),
        startingSlits: juniKongoStartingSlits,
        handsADan: 3
    )

    // MARK: - Juroku-kongo (Task 071, Task 129)

    /// **十六金剛組 S, the textbook's p.45**: 八つ金剛組's braid with sixteen threads, eight spirals
    /// where it has four. Four hands a dan, two threads each, 「17の糸を3に、1の糸を19に」;
    /// 「1段目終了」 leaves every slit one on, clockwise, and two dan braid every thread once.
    ///
    /// Transcribed in Task 071, taken out with the braids not yet solved (Task 098) and back
    /// with its shape (Task 129). **The identifier and the places are the ones it had**, so a
    /// project saved before Task 098 opens with this braid chosen and its colours where they were.
    static let jurokuKongoSDisk = kongoDisk(
        "the textbook p.45 (16S-スパイラル), one printed dan and its drift",
        startingSlits: jurokuKongoStartingSlits,
        printedDan: [(17, 3), (1, 19), (13, 31), (29, 15), (9, 27), (25, 11), (5, 23), (21, 7)],
        driftPerDan: 1
    )

    /// **十六金剛組 Z, the textbook's p.44, from its own figures** and not reflected from S. It
    /// starts in the same slits; that every slit of it is p.45's n at 3 − n is a check
    /// (`JurokuKongoTests`). A dan leaves every slit one back.
    static let jurokuKongoZDisk = kongoDisk(
        "the textbook p.44 (16Z-スパイラル), one printed dan and its drift",
        startingSlits: jurokuKongoStartingSlits,
        printedDan: [(2, 16), (18, 32), (6, 20), (22, 4), (10, 24), (26, 8), (14, 28), (30, 12)],
        driftPerDan: -1
    )

    /// p.44–45's starting slits, places 1 to 16: 1・2, 5・6, 9・10, … 29・30, evenly apart. Drawn
    /// the way the figure is, slits 4 and 5 either side of the top, so 1・2 are up and to the left.
    static let jurokuKongoStartingSlits = BraidStartingSlits(
        notchCount: BookDiskKongo.notchCount,
        placeOneOnward: BookDiskKongo.pairsAtPlaces([1, 2, 5, 6, 9, 10, 13, 14, 17, 18, 21, 22, 25, 26, 29, 30]),
        slitAtTheTop: 4.5
    )

    /// **The colours of the textbook's starting figures** (p.45 and p.44), a pair and the pair
    /// opposite one colour, the same in the same slits on both pages, each set on its nearest of
    /// the 30 by CIEDE2000 (`Scripts/task129/choose_colouring.py`): the grey of 1・2 and 17・18
    /// (0.74, 0.75, 0.69) 522 ライトグレー (ΔE 3.9), the greyish mauve of 5・6 and 21・22 (0.79, 0.71,
    /// 0.69) 504 ピーチ (9.9), the pink of 9・10 and 25・26 (0.94, 0.69, 0.72) 505 ローズ (16.5)
    /// and the blue of 13・14 and 29・30 (0.40, 0.77, 0.92) 512 水色 (7.4). **Two were parted**: the
    /// mauve is as near the grey's 522 (8.8), and the pink the mauve's 504 (16.3).
    static let jurokuKongo16Colouring = byPlace(stand16, [
        "amerry-f-522", "amerry-f-522",  // 1・2
        "amerry-f-504", "amerry-f-504",  // 5・6
        "amerry-f-505", "amerry-f-505",  // 9・10
        "amerry-f-512", "amerry-f-512",  // 13・14
        "amerry-f-522", "amerry-f-522",  // 17・18
        "amerry-f-504", "amerry-f-504",  // 21・22
        "amerry-f-505", "amerry-f-505",  // 25・26
        "amerry-f-512", "amerry-f-512",  // 29・30
    ])

    /// **The measured values are empty**, as 八つ金剛組's are: the solid is the solved shape
    /// (`Scripts/task129/export/`), whose thread numbers are these places. Its section is one dan.
    static let jurokuKongoS16Recipe = BraidRecipe(
        id: "juroku-kongo-s-16",
        name: String(localized: "braid.juroku-kongo-s-16.fullName"),
        source: BraidSource(book: .textbook, page: 45),
        notation: jurokuKongoSDisk,
        colouring: jurokuKongo16Colouring,
        shape: BraidShapeValues(),
        startingSlits: jurokuKongoStartingSlits,
        // p.45 「1段目終了」 after four numbers.
        handsADan: 4
    )

    static let jurokuKongoZ16Recipe = BraidRecipe(
        id: "juroku-kongo-z-16",
        name: String(localized: "braid.juroku-kongo-z-16.fullName"),
        source: BraidSource(book: .textbook, page: 44),
        notation: jurokuKongoZDisk,
        colouring: jurokuKongo16Colouring,
        shape: BraidShapeValues(),
        startingSlits: jurokuKongoStartingSlits,
        handsADan: 4
    )

    // MARK: - Juroku-kongo gaeshi (Task 137)

    /// **十六金剛返し組 (16S&Z-スパイラル), from the textbook's p.46–47**: 十六金剛組's dan, six of S, a
    /// hand-over, six of Z and a hand-over back, as 八つ金剛返し組 is of 八つ金剛組's. After the
    /// hand-over back every thread is on the slit it began at.
    ///
    /// **Z begins with the pair S would have taken next** ([7] 7→21 and 23→5, beside the pair [4]
    /// laid last, anticlockwise). The recipe book's p.64 begins it with the pair on the other side,
    /// and that is another braid, by the one stitch in the middle of the turn
    /// (`docs/tasks/137-jyuroku-kongo-gaeshi.md`).
    ///
    /// **[6] and [12] lift eight threads in one figure**; each is a hand here, as in 八つ金剛返し組.
    /// All four runs are in the slits the book prints: the pairs stand there when each begins.
    static let jurokuKongoGaeshiRounds: [BraidDiskNotation] = {
        let s = [(17, 3), (1, 19), (13, 31), (29, 15), (9, 27), (25, 11), (5, 23), (21, 7)]          // p.46 [1]–[4]
        let z = [(7, 21), (23, 5), (11, 25), (27, 9), (15, 29), (31, 13), (19, 1), (3, 17)]          // p.47 [7]–[10]
        let over = [(8, 6), (12, 10), (16, 14), (20, 18), (24, 22), (28, 26), (32, 30), (4, 2)]      // p.46 [6]
        let back = [(32, 2), (4, 6), (8, 10), (12, 14), (16, 18), (20, 22), (24, 26), (28, 30)]      // p.47 [12]
        func sDan(_ times: Int) -> [(Int, Int)] { BookDiskKongo.dan(s, driftPerDan: 1, times: times) }
        func zDan(_ times: Int) -> [(Int, Int)] { BookDiskKongo.dan(z, driftPerDan: -1, times: times) }
        guard let rounds = BookDiskKongo.rounds(
            source: "the textbook p.46–47 (十六金剛返し組)",
            placeOneOnward: jurokuKongoStartingSlits.placeOneOnward,
            rounds: [
                [sDan(0), sDan(1)], [sDan(2), sDan(3)], [sDan(4), sDan(5), over],
                [zDan(0), zDan(1)], [zDan(2), zDan(3)], [zDan(4), zDan(5), back],
            ],
            names: Array(repeating: String(localized: "steps.table.s"), count: 3)
                + Array(repeating: String(localized: "steps.table.z"), count: 3),
            handOverName: String(localized: "steps.handOver"),
            movesAPrintedStep: 2
        ) else {
            preconditionFailure("the textbook's 十六金剛返し組 does not run on the sixteen-place stand")
        }
        return rounds
    }()

    /// **The colours of the recipe book's p.64**, 「糸の配色と配置」, so that the braid can be looked at
    /// beside its photograph (p.20): a pair and the pair opposite one colour, clockwise from 1・2, each
    /// set on its nearest of the 30 by CIEDE2000 (`Scripts/task137/choose_colouring.py`): the pink of
    /// 1・2 (0.97, 0.78, 0.80) 504 ピーチ (ΔE 13.9), the yellow-green of 5・6 (0.80, 0.88, 0.63) 530
    /// 薄黄緑 (5.4), the light blue of 9・10 (0.62, 0.85, 0.96) 512 水色 (3.1) and the yellow of 13・14
    /// (0.99, 0.83, 0.46) 503 マスタード (10.6). **The yellow's nearest is 502 レモン (10.1)**, which is
    /// hard to tell from the 530 beside it (9.8 apart, where 503 is 22.5).
    static let jurokuKongoGaeshi16Colouring = byPlace(stand16, [
        "amerry-f-504", "amerry-f-504",  // 1・2
        "amerry-f-530", "amerry-f-530",  // 5・6
        "amerry-f-512", "amerry-f-512",  // 9・10
        "amerry-f-503", "amerry-f-503",  // 13・14
        "amerry-f-504", "amerry-f-504",  // 17・18
        "amerry-f-530", "amerry-f-530",  // 21・22
        "amerry-f-512", "amerry-f-512",  // 25・26
        "amerry-f-503", "amerry-f-503",  // 29・30
    ])

    /// The solid is the solved shape (`Scripts/task137/export/`), whose section is the whole round:
    /// twelve dan and the two hand-overs. It begins in 十六金剛組's slits (p.46), so its places are theirs.
    static let jurokuKongoGaeshi16Recipe = BraidRecipe(
        id: "juroku-kongo-gaeshi-16",
        name: String(localized: "braid.juroku-kongo-gaeshi-16.fullName"),
        source: BraidSource(book: .textbook, pages: 46...47),
        rounds: jurokuKongoGaeshiRounds,
        colouring: jurokuKongoGaeshi16Colouring,
        shape: BraidShapeValues(),
        startingSlits: jurokuKongoStartingSlits,
        handsADan: 4
    )

    // MARK: - Juroku-kongo-nejiri (Task 104)

    /// **十六金剛ねじり組 Z, the textbook's p.88, set down on the stand's disk**:
    /// four hands a dan, two threads each, and one dan here leaves every thread
    /// where the next solved section has it (`JurokuKongoNejiriTests`).
    ///
    /// **The name is the recipe book's** (p.65; the author, 2026-12-16). The
    /// textbook prints the same braid as 「Z-凹凸ねじり16本組」; Task 103 worked
    /// the recipe book's four hands on the round stand and these four on the disk
    /// and they are one braid. The textbook's name for it is not shown.
    ///
    /// The book's slits are the book steps, as printed, and the step animation
    /// works those. **The places are the solved section's thread numbers**
    /// (`Scripts/task110/export/`, `numbering`): slit 8 is place 1 and they run
    /// clockwise, a pair of the book to a pair of places
    /// (`jurokuKongoNejiriStartingSlits`).
    ///
    /// **Written as the 源氏 tables are**: a thread is carried to the notch just
    /// short of the place it takes, before the thread still there — the side the
    /// book lays it on (17→31, beside 32) — and after the dan every thread is
    /// tidied one notch on. The book's figure draws both
    /// threads of a hand at once and does not say which goes first, so a hand is
    /// one instant.
    static let jurokuKongoNejiriZDisk = disk(
        "the textbook p.88, its four figures set down on this repository's disk",
        [
            (30, 12), (14, 28),    // 1 左斜め: 1→15、17→31
            (10, 16), (18, 8),     // 2 手前の右斜め: 12→20、22→10
            (6, 20), (22, 4),      // 3 中央の右斜め: 9→23、25→7
            (2, 24), (26, 32),     // 4 奥の右斜め: 6→26、28→4
            (29, 30), (13, 14), (9, 10), (17, 18), (5, 6), (21, 22), (1, 2), (25, 26),
            (12, 13), (28, 29), (16, 17), (8, 9), (20, 21), (4, 5), (24, 25), (32, 1),
        ],
        stepReading: .oneStepAnInstant,
        bookSteps: [
            [(1, 15), (17, 31)], [(12, 20), (22, 10)], [(9, 23), (25, 7)], [(6, 26), (28, 4)],
        ]
    )

    /// **十六金剛ねじり組 S, the textbook's p.89, from its own figures** and not
    /// reflected from Z. It starts in the same slits; that every slit of it is
    /// p.88's n at 33 − n is a check (`JurokuKongoNejiriTests`). A carried thread
    /// is laid on the other side of the one still there, so it lands a notch
    /// past the place and is tidied one notch back.
    static let jurokuKongoNejiriSDisk = disk(
        "the textbook p.89, its four figures set down on this repository's disk",
        [
            (13, 31), (29, 15),    // 1 左斜め: 16→2、32→18
            (17, 11), (9, 19),     // 2 手前の右斜め: 21→13、11→23
            (21, 7), (5, 23),      // 3 中央の右斜め: 24→10、8→26
            (25, 3), (1, 27),      // 4 奥の右斜め: 27→7、5→29
            (30, 29), (14, 13), (10, 9), (18, 17), (6, 5), (22, 21), (2, 1), (26, 25),
            (31, 30), (15, 14), (11, 10), (19, 18), (7, 6), (23, 22), (3, 2), (27, 26),
        ],
        stepReading: .oneStepAnInstant,
        bookSteps: [
            [(16, 2), (32, 18)], [(21, 13), (11, 23)], [(24, 10), (8, 26)], [(27, 7), (5, 29)],
        ]
    )

    /// p.88–89's starting slits, places 1 to 16: 8・9, 11・12, 16・17, 21・22,
    /// 24・25, 27・28, 32・1, 5・6. **Not evenly apart**, unlike 八つ金剛's: the
    /// four threads at 32・1 and 16・17 stand four slits from their neighbours and
    /// the rest in threes. Drawn the way the figure is, slits 4 and 5 either side
    /// of the top.
    static let jurokuKongoNejiriStartingSlits = BraidStartingSlits(
        notchCount: 32,
        placeOneOnward: [8, 9, 11, 12, 16, 17, 21, 22, 24, 25, 27, 28, 32, 1, 5, 6],
        slitAtTheTop: 4.5
    )

    /// **The colours of the textbook's starting figures** (p.88 for Z, p.89 for
    /// S), which are the same in the same slits, each set on its nearest of the
    /// 30 by CIEDE2000 (`Scripts/task104/choose_colouring.py`). The disk figure has
    /// no bobbins, so its printed threads are what was measured: the pink of 32・1
    /// and 16・17 (p.88 0.88, 0.32, 0.55; p.89 0.90, 0.28, 0.52) 505 ローズ (ΔE
    /// 12.1, 12.1), the greenish grey of 8・9 and 24・25 (0.72, 0.72, 0.67; 0.75,
    /// 0.76, 0.71) 522 ライトグレー (3.5, 4.5) and the purplish grey of the other
    /// eight (0.52, 0.47, 0.54; 0.52, 0.47, 0.53) 523 グレー (13.7, 13.5).
    ///
    /// **The photographs above the figures are darker**: navy where the figure
    /// prints the purplish grey, and white where it prints the greenish.
    static let jurokuKongoNejiri16Colouring = byPlace(stand16, [
        "amerry-f-522", "amerry-f-522",  // 8・9
        "amerry-f-523", "amerry-f-523",  // 11・12
        "amerry-f-505", "amerry-f-505",  // 16・17
        "amerry-f-523", "amerry-f-523",  // 21・22
        "amerry-f-522", "amerry-f-522",  // 24・25
        "amerry-f-523", "amerry-f-523",  // 27・28
        "amerry-f-505", "amerry-f-505",  // 32・1
        "amerry-f-523", "amerry-f-523",  // 5・6
    ])

    /// **The measured values are empty**, as 角八つ組's are. The order round the
    /// braid is the stand's own: no thread runs along it.
    static let jurokuKongoNejiriZ16Recipe = BraidRecipe(
        id: "jyuroku-kongo-nejiri-16",
        name: String(localized: "braid.jyuroku-kongo-nejiri-16.fullName"),
        source: BraidSource(book: .textbook, page: 88),
        notation: jurokuKongoNejiriZDisk,
        colouring: jurokuKongoNejiri16Colouring,
        shape: BraidShapeValues(),
        startingSlits: jurokuKongoNejiriStartingSlits,
        // p.88 「1段目終了」 after four figures.
        handsADan: 4
    )

    static let jurokuKongoNejiriS16Recipe = BraidRecipe(
        id: "jyuroku-kongo-nejiri-s-16",
        name: String(localized: "braid.jyuroku-kongo-nejiri-s-16.fullName"),
        source: BraidSource(book: .textbook, page: 89),
        notation: jurokuKongoNejiriSDisk,
        colouring: jurokuKongoNejiri16Colouring,
        shape: BraidShapeValues(),
        startingSlits: jurokuKongoNejiriStartingSlits,
        handsADan: 4
    )

    // MARK: - Naiki (Task 131)

    /// **内記組, the recipe book's p.68–69**: eight figures, two threads each, over against each
    /// other. 【1】〜【4】 take every pair's anticlockwise thread clockwise over its partner to the
    /// next pair, 【5】〜【8】 the others back the other way, and 「1〜8をくり返す」. It is 江戸八つ組's
    /// braid with sixteen threads.
    ///
    /// | figure | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
    /// | --- | --- | --- | --- | --- | --- | --- | --- | --- |
    /// | from the places | 1, 9 | 3, 11 | 5, 13 | 15, 7 | 2, 10 | 16, 8 | 14, 6 | 4, 12 |
    ///
    /// **The book is of the round stand and prints no slits**: its eight pairs are set down here on
    /// the disk's 32, a pair on n and n + 1 four slits on from the last, a thread laid beside a
    /// pair on the slit next to it. After each hand the pair it was lifted from closes up, as every
    /// figure of the book begins with its pairs even; the slits hold the threads again after 【8】.
    /// The textbook works the same braid on the disk in eighteen figures of one thread (p.102–103;
    /// `docs/sources.md`).
    ///
    /// **The places are the solved section's thread numbers** (`Scripts/task131/export/`).
    static let naikiDisk: BraidDiskNotation = {
        guard let disk = BookDiskKongo.rounds(
            source: "the recipe book p.68-69 (内記組), its eight figures set down on a disk",
            placeOneOnward: naikiStartingSlits.placeOneOnward,
            rounds: [[
                [
                    (1, 4), (17, 20),                         // 【1】
                    (5, 8), (21, 24), (4, 5), (20, 21),       // 【2】, and 【1】's two close up
                    (9, 12), (25, 28), (8, 9), (24, 25),      // 【3】
                    (29, 1), (13, 17), (28, 29), (12, 13),    // 【4】
                ],
                [
                    (2, 31), (18, 15),                        // 【5】
                    (30, 27), (14, 11), (31, 30), (15, 14),   // 【6】
                    (26, 23), (10, 7), (27, 26), (11, 10),    // 【7】
                    (6, 2), (22, 18), (7, 6), (23, 22),       // 【8】
                ],
            ]],
            movesAPrintedStep: 2
        )?.first else {
            preconditionFailure("the recipe book's 内記組 does not run as a cycle of the sixteen-place stand")
        }
        return disk
    }()

    /// The eight pairs of p.68's 「組み始めの糸」, places 1 to 16, 1・2 the pair at the top.
    static let naikiStartingSlits = BraidStartingSlits(
        notchCount: BookDiskKongo.notchCount,
        placeOneOnward: BookDiskKongo.pairsAtPlaces([1, 2, 5, 6, 9, 10, 13, 14, 17, 18, 21, 22, 25, 26, 29, 30])
    )

    /// **The colours of the recipe book's cord**, in the places its p.68 gives them
    /// (「糸の配色と配置」): red at 3・11, white at 7・15, navy at the rest. The figure prints the
    /// navy a bright blue, so they are measured on the photograph (p.22), each set on its nearest of
    /// the 30 by CIEDE2000 (`Scripts/task131/choose_colouring.py`): the navy (0.09, 0.15, 0.37) 514
    /// 紺 (ΔE 3.7), the red (0.71, 0.21, 0.28) 508 赤 (7.8), the white (0.90, 0.93, 0.95) 501
    /// オフホワイト (11.1).
    static let naiki16Colouring = byPlace(stand16, (1...16).map { place in
        switch place {
        case 3, 11: "amerry-f-508"
        case 7, 15: "amerry-f-501"
        default: "amerry-f-514"
        }
    })

    /// **The measured values are empty**, as 江戸八つ組's are: the solid is the solved shape, a tube
    /// pressed flat (`Scripts/task131/export/`). Its section is one dan.
    static let naiki16Recipe = BraidRecipe(
        id: "naiki-16",
        name: String(localized: "braid.naiki-16.fullName"),
        source: BraidSource(book: .recipeBook, pages: 68...69),
        notation: naikiDisk,
        colouring: naiki16Colouring,
        shape: BraidShapeValues(),
        startingSlits: naikiStartingSlits,
        // p.69 「1〜8をくり返す」.
        handsADan: 8
    )

    // MARK: - Marukara and hirakara (Tasks 135 and 136)

    /// The recipe book's fifth figure of both, 「組みやすい位置に置き直す」: every thread back to the
    /// four places of its face, in the order it stands there.
    private static let sixteenKaraSetBack = [
        (1, 2), (32, 1), (6, 5), (7, 6),
        (9, 10), (8, 9), (14, 13), (15, 14),
        (17, 18), (16, 17), (22, 21), (23, 22),
        (25, 26), (24, 25), (30, 29), (31, 30),
    ]

    /// **丸唐組, the recipe book's p.66, set down in book C's disk notation**: four hands a dan,
    /// two threads each, over against each other. 「時計回りと反時計回りに2本飛ばして組みます」: the
    /// second thread of every face goes clockwise over the two before it, 【1】 and 【2】, and the
    /// third back the other way, 【3】 and 【4】.
    ///
    /// **The two threads of a hand never meet**, so a hand is one instant. The braid is its own
    /// mirror: there is no S and Z of it (`docs/tasks/135-maru-hira-kara-from-silks.md`).
    static let marukaraDisk = disk("the recipe book p.66, its four figures set down in book C's disk notation", [
        (2, 8), (18, 24),      // 1: 1面の左から2番目 → 4面の奥、3面の右から2番目 → 2面の手前
        (10, 16), (26, 32),    // 2: 4面の5本の中央 → 3面の右端、2面の5本の中央 → 1面の左端
        (5, 31), (21, 15),     // 3: 1面の右から2番目 → 2面の奥、3面の左から2番目 → 4面の手前
        (13, 7), (29, 23),     // 4: 4面の5本の中央 → 1面の右端、2面の5本の中央 → 3面の左端
    ] + sixteenKaraSetBack, stepReading: .oneStepAnInstant)

    /// **The hands as the recipe book's figures draw them** (p.66), for the step animation: two
    /// threads at once round the rim, 時計回り in 【1】 and 【2】, 反時計回り in 【3】 and 【4】. Its
    /// faces have no numbers there; they are 十六丸源氏組's here. Threads are counted as they stand
    /// when the hand takes them, the one just laid with them.
    ///
    /// **The book marks both hands of 【3】 左**, and one hand is a misprint: every other figure
    /// has a thread in each hand. 3面's is taken for the right hand's, which is on its side.
    static let marukara16StandHands = BraidStandHands(
        faces: textbookRoundStandFaces,
        hands: [
            // 1: 1面の左から2番目の糸を右手で4面の奥へ、3面の右から2番目の糸を左手で2面の手前へ。
            .init([.init(hand: .right, face: 1, end: .left, fromTheEnd: 1, toFace: 4, spot: .end(.far)),
                   .init(hand: .left, face: 3, end: .right, fromTheEnd: 1, toFace: 2, spot: .end(.near))], way: .clockwise),
            // 2: 4面の5本の中央の糸を右手で3面の右端へ、2面の中央の糸を左手で1面の左端へ。
            .init([.init(hand: .right, middleOf: 4, toFace: 3, spot: .end(.right)),
                   .init(hand: .left, middleOf: 2, toFace: 1, spot: .end(.left))], way: .clockwise),
            // 3: 1面の右から2番目の糸を左手で2面の奥へ、3面の左から2番目の糸を右手で4面の手前へ。
            .init([.init(hand: .left, face: 1, end: .right, fromTheEnd: 1, toFace: 2, spot: .end(.far)),
                   .init(hand: .right, face: 3, end: .left, fromTheEnd: 1, toFace: 4, spot: .end(.near))], way: .anticlockwise),
            // 4: 4面の5本の中央の糸を右手で1面の右端へ、2面の中央の糸を左手で3面の左端へ。
            .init([.init(hand: .right, middleOf: 4, toFace: 1, spot: .end(.right)),
                   .init(hand: .left, middleOf: 2, toFace: 3, spot: .end(.left))], way: .anticlockwise),
        ]
    )

    /// **平唐組, the recipe book's p.67, set down in book C's disk notation**: 十二平唐組's four
    /// hands with sixteen threads, two more on 4面 and on 2面.
    ///
    /// **The two threads of 【1】 cross, and those of 【2】**, and which goes over the other makes
    /// the braid, as in 十二平唐組; this book says which: 「左手の糸が上になる」 in 【1】, 「右手の糸が
    /// 上になる」 in 【2】. The lower is set down first, each an instant of its own. **【3】 before
    /// 【4】 matters**: the other way about it is another braid (`Scripts/task135/wound.py`).
    ///
    /// The book's own photograph (p.21) shows the mirror of this, as if the other thread went over in
    /// both; its words and its figures agree with each other and are what is followed
    /// (`docs/sources.md`).
    static let hirakaraDisk = disk("the recipe book p.67, its four figures set down in book C's disk notation", [
        (2, 15), (5, 24),      // 1: 1面の左から2番目 → 4面の手前、その上を、右から2番目 → 2面の手前
        (18, 31), (21, 8),     // 2: 3面の右から2番目 → 2面の奥、その上を、左から2番目 → 4面の奥
        (26, 32), (13, 7),     // 3: 2面の手前から3番目 → 1面の左端、4面の手前から3番目 → 1面の右端
        (29, 23), (10, 16),    // 4: 2面の奥から3番目 → 3面の左端、4面の奥から3番目 → 3面の右端
    ] + sixteenKaraSetBack)

    /// **The hands as the recipe book's figures draw them** (p.67), for the step animation: the
    /// thread that goes under is carried first, as the book numbers them, and the other over it
    /// (`StandHand.crosses`), as 十二平唐組's.
    static let hirakara16StandHands = BraidStandHands(
        faces: textbookRoundStandFaces,
        hands: [
            // 1: 1面の左から2番目の糸を右手で4面の手前へ、右から2番目の糸を左手で2面の手前へ。
            .init([.init(hand: .right, face: 1, end: .left, fromTheEnd: 1, toFace: 4, spot: .end(.near)),
                   .init(hand: .left, face: 1, end: .right, fromTheEnd: 1, toFace: 2, spot: .end(.near))], crosses: true),
            // 2: 3面の右から2番目の糸を左手で2面の奥へ、左から2番目の糸を右手で4面の奥へ。
            .init([.init(hand: .left, face: 3, end: .right, fromTheEnd: 1, toFace: 2, spot: .end(.far)),
                   .init(hand: .right, face: 3, end: .left, fromTheEnd: 1, toFace: 4, spot: .end(.far))], crosses: true),
            // 3: 2面の手前から3番目の糸を左手で1面の左端へ、4面の手前から3番目の糸を右手で1面の右端へ。
            .init([.init(hand: .left, face: 2, end: .near, fromTheEnd: 2, toFace: 1, spot: .end(.left)),
                   .init(hand: .right, face: 4, end: .near, fromTheEnd: 2, toFace: 1, spot: .end(.right))]),
            // 4: 2面の5本の中央の糸を左手で3面の左端へ、4面の中央の糸を右手で3面の右端へ。
            .init([.init(hand: .left, middleOf: 2, toFace: 3, spot: .end(.left)),
                   .init(hand: .right, middleOf: 4, toFace: 3, spot: .end(.right))]),
        ]
    )

    private static let (karaYellow, karaBlue) = ("amerry-f-503", "amerry-f-512")

    /// **The recipe book's colouring b** (「糸の配色と配置」, p.67), its yellow 105 and its light blue
    /// 158, measured on its photograph of the cord (p.21) and each set on its nearest of the 30 by
    /// CIEDE2000 (`Scripts/task135/choose_colouring.py`), on the side of the cord the light falls on:
    /// the yellow (0.79, 0.70, 0.39) 503 マスタード (ΔE 9.6), the blue (0.46, 0.69, 0.76) 512 水色 (9.8).
    ///
    /// **The same two colours on 丸唐組** (p.66), to be held side by side: its own cord on that
    /// photograph reads (0.83, 0.72, 0.44) and (0.49, 0.71, 0.77), nearest the same two (ΔE 10.3, 8.5).
    ///
    /// The threads go round in two loops of eight, each of one colour: on each broad face the one
    /// down the middle and the other at the edges.
    static let hirakara16Colouring = byPlace(stand16, [
        karaYellow, karaYellow,                            // 1面 右の2本
        karaBlue, karaBlue, karaYellow, karaYellow,        // 4面 奥から手前
        karaBlue, karaBlue, karaBlue, karaBlue,            // 3面
        karaYellow, karaYellow, karaBlue, karaBlue,        // 2面 手前から奥
        karaYellow, karaYellow,                            // 1面 左の2本
    ])

    /// 丸唐組's colouring b (p.66): on every face yellow, two blue, yellow, and the cord's colour
    /// changes dan by dan.
    static let marukara16Colouring = byPlace(stand16, [
        karaBlue, karaYellow,                              // 1面 右の2本（左の2本は終わり）
        karaYellow, karaBlue, karaBlue, karaYellow,        // 4面 奥から手前
        karaYellow, karaBlue, karaBlue, karaYellow,        // 3面 右から左
        karaYellow, karaBlue, karaBlue, karaYellow,        // 2面 手前から奥
        karaYellow, karaBlue,                              // 1面 左の2本
    ])

    /// **The measured values are empty**, as 平唐組's are. The solid is the solved shape held round
    /// from all sides (`Scripts/task136/export/`), whose thread numbers are these places.
    static let marukara16Recipe = BraidRecipe(
        id: "marukara-16",
        name: String(localized: "braid.marukara-16.fullName"),
        source: BraidSource(book: .recipeBook, page: 66),
        notation: marukaraDisk,
        colouring: marukara16Colouring,
        shape: BraidShapeValues(),
        standHands: marukara16StandHands
    )

    /// **The measured values are empty**, as 十二平唐組's are: the solid is the solved shape
    /// (`Scripts/task135/export/`), whose thread numbers are these places.
    static let hirakara16Recipe = BraidRecipe(
        id: "hirakara-16",
        name: String(localized: "braid.hirakara-16.fullName"),
        source: BraidSource(book: .recipeBook, page: 67),
        notation: hirakaraDisk,
        colouring: hirakara16Colouring,
        shape: BraidShapeValues(),
        standHands: hirakara16StandHands
    )

    static let recipes: [BraidRecipe] = [
        maruGenji16Recipe, hiraGenji16Recipe, marukara16Recipe, hirakara16Recipe, yatsuKongoS8Recipe, yatsuKongoZ8Recipe,
        yatsuKongoGaeshi8Recipe, maruYotsu4Recipe, kakuYatsu8Recipe, edoYatsu8Recipe, yatsuse8Recipe,
        karaYatsu8Recipe, kawariKaraYatsu8Recipe, kusariTsunagi8Recipe, yatsuTsukushi8Recipe,
        edoGenji12Recipe, juniHirakara12Recipe, ayasugi12Recipe,
        juniKongoS12Recipe, juniKongoZ12Recipe, juniKongoGaeshi12Recipe,
        jurokuKongoS16Recipe, jurokuKongoZ16Recipe, jurokuKongoGaeshi16Recipe,
        jurokuKongoNejiriZ16Recipe, jurokuKongoNejiriS16Recipe, naiki16Recipe,
    ]

    /// The recipe a preset stands for.
    ///
    /// **A preset's own identifier is the recipe's**, which is how the screens and
    /// the drawing meet without either learning the other's list. `nil` for a
    /// preset with no recipe, which is a preset this app cannot yet braid.
    static func recipe(for presetID: BraidPresetID) -> BraidRecipe? {
        recipes.first { $0.id == presetID.rawValue }
    }
}

/// **The disk book's spiral tables, read into this repository's disk
/// notation** (Task 053). The disk book is the textbook (`docs/sources.md`).
///
/// **八つ金剛組 S and Z, 返し組 (back since Task 113), 十六金剛組 S and Z (Task 129) and
/// 十二金剛組 S and Z (Task 130) are what is read here now**, 江戸八つ組 its numbers one hand
/// each (Task 123), and 内記組, the recipe book's, set down on the same disk (Task 131).
///
/// The book prints one dan (段) and says the slit numbers then stand one notch
/// further round; its later dan are the printed one moved round by that drift.
/// This works the book's own disk notch by notch, dan by dan, until every
/// thread has been braided once — one cycle — and writes the same moves on the
/// stand's evenly spaced resting notches (`restingNotches(places:)`),
/// **keeping the order of the threads round the braid**, which is what the
/// braid is; the book's notch numbers drift and the braid does not turn with
/// them.
///
/// **The stand's disk has four notches a place** (Task 071): a thread rests at
/// notch 4p − 3 and lands a notch short of it. For eight threads that is the
/// book's own thirty-two, which is what the eight-thread tables were always
/// written on (`BraidMethodCatalog.diskRestingNotchesForEight`); twelve threads
/// cannot rest evenly on thirty-two notches (十二金剛組's pairs are 4, 5, 4, 4,
/// 5, 4 apart), so the stand's disk is not the book's.
///
/// **How a move is written**: from the thread's resting notch to the notch
/// just short of the resting notch of the place it takes in the new order,
/// **on the side it comes from**, and after the dan, one notch on into that
/// place — the way the book A table always wrote a landing and its tidy.
///
/// **The side is the way the thread went on the book's disk** (Task 061): the
/// sum of its moves there, each the short way. The step animation reads which
/// way a thread goes round from the short way of its move here, and a thread
/// carried half the stand — 返し組's hand-overs, four places — has no short way
/// by places; only its landing says. Until Task 061 every landing was written
/// on the anticlockwise side, which sent the S hand-overs clockwise, against the
/// book's p.38 [4]. **The places the moves go between are the same either way**,
/// so nothing worked out from the table changes.
///
/// `nil` — and so a failed table, not a guess — when the threads that stay put
/// in a dan would not keep their places in the new order, when a dan lands on a
/// taken notch, or when the cycle does not braid every thread exactly once.
enum BookDiskKongo {
    /// The book's disk: thirty-two slits.
    static let notchCount = 32

    /// The stand's disk for `places` threads: four notches a place.
    static func standNotchCount(places: Int) -> Int { 4 * places }

    /// The stand's resting notches for `places` threads: place *p* at notch
    /// *4p − 3*. For eight, `BraidMethodCatalog.diskRestingNotchesForEight`.
    static func restingNotches(places: Int) -> [Int: Int] {
        Dictionary(uniqueKeysWithValues: (1...max(places, 1)).map { (4 * $0 - 3, $0) })
    }

    /// **The book's pairs are the stand's pairs 1・2, 3・4, 5・6, 7・8** (Task
    /// 055). A pair of the disk — two threads in neighbouring slits, one of
    /// which a dan lifts — keeps its two threads together through the whole
    /// braid, and **a colour laid on a pair is what turns back as one line in
    /// 返し組** (the author, 2026-09-23: 「全ての色が折り返す」). The author
    /// colours by those pairs (1・2 blue, 3・4 red …), so they have to be the
    /// book's. Until Task 055 the book's pairs stood at 8・1, 2・3, 4・5, 6・7 —
    /// the stand's four groups — and a colour on 1・2 split two pairs, and came
    /// apart at the turn.
    ///
    /// Takes the slits pair by pair, the first pair's anticlockwise slit first,
    /// and returns them in the order of the stand's places.
    static func pairsAtPlaces(_ slits: [Int]) -> [Int] { slits }

    /// One cycle of a spiral: the printed dan, and as many more as it takes to
    /// braid every thread once, each moved round by the drift.
    ///
    /// `movesAPrintedStep` is how many moves the book prints under one number:
    /// 八つ金剛's one, 十二金剛組's and 十六金剛組's two (「2の糸を16に、18の糸を
    /// 32に」, Task 071).
    static func cycle(
        source: String,
        placeOneOnward: [Int],
        printedDan: [(Int, Int)],
        driftPerDan: Int,
        movesAPrintedStep: Int = 1
    ) -> BraidDiskNotation? {
        // Two dan braid every thread once: each moves one thread of every pair.
        let dans = (0..<2).map { dan(printedDan, driftPerDan: driftPerDan, times: $0) }
        return rounds(
            source: source, placeOneOnward: placeOneOnward, rounds: [dans],
            movesAPrintedStep: movesAPrintedStep
        )?.first
    }

    /// A printed dan moved round `times` dan's worth of drift.
    static func dan(_ printed: [(Int, Int)], driftPerDan: Int, times: Int) -> [(Int, Int)] {
        printed.map { (wrapped($0.0 + driftPerDan * times), wrapped($0.1 + driftPerDan * times)) }
    }

    /// **Several cycles of the stand from the book's steps worked in order**
    /// (Task 053): each round is the steps that make one cycle of the stand. The
    /// book's disk is worked through the whole list, notch by notch; each round
    /// comes out as a table of its own.
    ///
    /// **A step that lifts only threads the step before it has just laid lays
    /// them on further, as part of the same dan** — 返し組's hand-overs (p.38
    /// [4] and [8]). The braid's stitches do not change at the turn, only its
    /// pattern (the author, 2026-09-22: 「模様だけが変わるもの」); so such a step
    /// adds no layer, and its threads are carried once, from where they stood
    /// before the dan to where the hand-over leaves them. Any other thread
    /// braided twice in a round is refused.
    ///
    /// **Inside one step a thread may be lifted twice** (江戸八つ組, Task 057:
    /// the textbook's figure 5 carries on the thread figure 1 laid). The step is
    /// worked move by move on the disk, and the thread counts once, from where
    /// it stood before the step to where the step leaves it.
    ///
    /// **The book's own moves are written down too** (Task 066, Task 067), as
    /// `bookSteps`: the moves the book prints under each number, in its slit
    /// numbers, one step a number, a hand-over marked — for the step animation,
    /// which works them on the book's disk. `names` names the tables, one each,
    /// and `handOverName` the hand-overs, as the screens say them. The
    /// derivation reads none of them: the table's moves are the same with or
    /// without them.
    ///
    /// **A number of two moves is one instant** (Task 071): the textbook prints
    /// 十二金剛組's and 十六金剛組's two threads under one number and one figure,
    /// and which goes first is not a reading of it — the author's ruling for
    /// book A's pairs (2026-09-11, `BraidDiskNotation.StepReading
    /// .oneStepAnInstant`). A number of one move is one thread an instant, as
    /// before.
    ///
    /// **`everyNumberAHand`: the book counts each number a hand**, even one that
    /// goes over no thread (江戸八つ組, Task 123: p.64's 【5】 and 【10】 move a
    /// thread one slit on, and the dan is ten). Without it such a number is the
    /// hand before it settling (Task 068).
    static func rounds(
        source: String,
        placeOneOnward: [Int],
        rounds: [[[(Int, Int)]]],
        names: [String]? = nil,
        handOverName: String? = nil,
        movesAPrintedStep: Int = 1,
        everyNumberAHand: Bool = false
    ) -> [BraidDiskNotation]? {
        let places = placeOneOnward.count
        guard places >= 2, Set(placeOneOnward).count == places, movesAPrintedStep > 0 else { return nil }
        guard names.map({ $0.count == rounds.count }) ?? true else { return nil }
        let standNotches = standNotchCount(places: places)
        func resting(_ place: Int) -> Int { 4 * place - 3 }
        func onTheStand(_ notch: Int) -> Int { ((notch - 1) % standNotches + standNotches) % standNotches + 1 }

        // The book's disk: notch -> thread, the thread named by the stand place
        // it starts at.
        var onDisk = [Int: Int]()
        for (index, notch) in placeOneOnward.enumerated() { onDisk[notch] = index + 1 }
        var placeOf = [Int: Int]()                  // thread -> stand place now
        for thread in 1...places { placeOf[thread] = thread }

        var tables = [BraidDiskNotation]()
        for (roundIndex, steps) in rounds.enumerated() {
            let startPlace = placeOf
            var braided = [Int]()                   // in the order first braided
            var travelled = [Int: Int]()            // thread -> notches this round, + clockwise
            var lastStep = Set<Int>()
            var bookSteps = [BraidBookStep]()
            for step in steps {
                var movers = [Int]()
                var thisStep = [Int: Int]()         // thread -> notches in this step
                // The moves printed under the number being read.
                var printed = [BraidMove]()
                var printedHandsOver = false
                for (from, to) in step {
                    guard let thread = onDisk[from], onDisk[to] == nil else { return nil }
                    // A thread braided in the step before: the hand-over.
                    printed.append(BraidMove(from: from, to: to))
                    printedHandsOver = printedHandsOver || braided.contains(thread)
                    // A hand-over's threads are lifted one by one, however many the dan's numbers move.
                    if printedHandsOver || printed.count == movesAPrintedStep {
                        bookSteps.append(BraidBookStep(
                            moves: printed, isHandOver: printedHandsOver, isAHand: everyNumberAHand
                        ))
                        printed = []
                        printedHandsOver = false
                    }
                    onDisk[from] = nil
                    onDisk[to] = thread
                    movers.append(thread)
                    thisStep[thread, default: 0] += shortWay(from: from, to: to)
                }
                // A dan is whole numbers of the book.
                guard printed.isEmpty else { return nil }
                // A thread braided again this round must have been laid by the
                // step just before: the hand-over carrying on that dan.
                for thread in movers where braided.contains(thread) {
                    guard lastStep.contains(thread) else { return nil }
                }
                for (thread, notches) in thisStep { travelled[thread, default: 0] += notches }
                // The new order round the braid, clockwise from notch 1.
                let order = onDisk.keys.sorted().compactMap { onDisk[$0] }
                // The threads that stayed keep their places: that fixes where the
                // order starts. One offset has to fit all of them.
                let stayed = order.indices.filter { !movers.contains(order[$0]) }
                guard let first = stayed.first, let anchor = placeOf[order[first]] else { return nil }
                let offset = anchor - 1 - first
                var newPlace = [Int: Int]()
                for (index, thread) in order.enumerated() {
                    newPlace[thread] = ((index + offset) % places + places) % places + 1
                }
                guard stayed.allSatisfy({ newPlace[order[$0]] == placeOf[order[$0]] }) else { return nil }
                placeOf = newPlace
                for thread in movers where !braided.contains(thread) { braided.append(thread) }
                lastStep = Set(movers)
            }
            // Written on the stand: each thread braided this round goes, in the
            // order it was first braided, from where it stood to just short of
            // where the round leaves it, on the side it comes from; then each is
            // tidied on into its place.
            func landing(_ thread: Int, at place: Int) -> Int {
                onTheStand(resting(place) - ((travelled[thread] ?? 0) < 0 ? -1 : 1))
            }
            var moves = [BraidMove]()
            for thread in braided {
                guard let from = startPlace[thread], let to = placeOf[thread] else { return nil }
                moves.append(BraidMove(from: resting(from), to: landing(thread, at: to)))
            }
            for thread in braided {
                guard let to = placeOf[thread] else { return nil }
                moves.append(BraidMove(from: landing(thread, at: to), to: resting(to)))
            }
            tables.append(BraidDiskNotation(
                source: rounds.count == 1 ? source : "\(source), round \(roundIndex + 1)",
                notchCount: standNotches,
                standPositionByRestingNotch: restingNotches(places: places),
                moves: moves,
                threadsPerStep: movesAPrintedStep,
                stepReading: movesAPrintedStep == 1 ? .oneThreadAnInstant : .oneStepAnInstant,
                name: names?[roundIndex],
                handOverName: bookSteps.contains(where: \.isHandOver) ? handOverName : nil,
                bookSteps: bookSteps
            ))
        }
        return tables
    }

    private static func wrapped(_ notch: Int) -> Int {
        ((notch - 1) % notchCount + notchCount) % notchCount + 1
    }

    /// How far a move goes round the book's disk the short way, + clockwise.
    private static func shortWay(from: Int, to: Int) -> Int {
        let forward = ((to - from) % notchCount + notchCount) % notchCount
        return forward * 2 <= notchCount ? forward : forward - notchCount
    }
}
