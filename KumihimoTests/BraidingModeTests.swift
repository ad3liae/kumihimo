import Foundation
import SwiftData
import SwiftUI
import Testing
@testable import Kumihimo

/// Task 108: **braiding beside the stand** — where a tap goes, the dans counted, how far
/// it has come kept with the project, and the clock.
@MainActor
struct BraidingModeTests {
    private let container: ModelContainer
    private let start = Date(timeIntervalSince1970: 1_000)

    init() throws {
        container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
    }

    // MARK: Taps

    /// **A tap is the next step wherever it is, and never the last** (Task 115): no strip
    /// of the screen goes back any more — the left quarter did —; ‹ does. A tap has no
    /// place to it, so the left edge is the rest of the screen.
    @Test func aTapIsTheNextStepWhereverItIs() throws {
        var playback = BraidingPlayback(durations: [2, 2], step: 3)
        for expected in 4...6 {
            playback.tap(at: start)
            #expect(playback.step == expected)
        }
        let session = try session(of: .yatsuKongoS8, at: BraidingProgress(dans: 1, hands: 2))
        let step = session.playback.step
        session.tap()
        #expect(session.playback.step == step + 1)
        session.back()
        #expect(session.playback.step == step)
    }

    /// **One tap, one step**, a tap during a slide too; none before the first.
    @Test func everyTapIsOneStep() {
        var playback = BraidingPlayback(durations: [2, 2])
        playback.tap(at: start)
        #expect(playback.step == 1)
        #expect(playback.position(at: start + 0.5) == .init(hand: 0, time: 0.5))
        playback.tap(at: start + 0.5)
        #expect(playback.step == 2)
        #expect(playback.position(at: start + 1) == .init(hand: 1, time: 0.5))
        #expect(playback.position(at: start + 3) == .init(hand: 2, time: 0))
        for _ in 0..<3 { playback.back(at: start + 4) }
        #expect(playback.step == 0 && playback.position(at: start + 6) == .init(hand: 0, time: 0))
    }

    /// **A step taken back slides back over it** (追補1), and a tap on the way ends that and
    /// begins its own, so that taps never queue.
    @Test func aStepTakenBackSlidesBack() {
        let whole = 2 - BraidStepTiming.normal.rest
        var playback = BraidingPlayback(durations: [2, 2], step: 3)
        playback.back(at: start)
        #expect(playback.step == 2)
        #expect(playback.position(at: start + 0.5) == .init(hand: 2, time: whole - 0.5, isGoingBack: true))
        #expect(playback.position(at: start + 0.5).shown(reduceMotion: true) == .init(hand: 2, time: 0))
        playback.back(at: start + 0.5)
        #expect(playback.step == 1)
        #expect(playback.position(at: start + 0.5) == .init(hand: 1, time: whole, isGoingBack: true))
        playback.forward(at: start + 1)
        #expect(playback.step == 2 && playback.position(at: start + 1.5) == .init(hand: 1, time: 0.5))
        // Taken back while it slides on: from where it is.
        playback.back(at: start + 1.5)
        #expect(playback.step == 1)
        #expect(playback.position(at: start + 1.5) == .init(hand: 1, time: 0.5, isGoingBack: true))
        #expect(playback.hasSlid(at: start + 2) && playback.position(at: start + 2) == .init(hand: 1, time: 0))
    }

    // MARK: The clock

    /// **It steps once a hand's time, tapped still and on again**, and time away from it is
    /// one step and no more.
    @Test(arguments: BraidingPace.automatic)
    func theClockStepsAtThePaceChosen(pace: BraidingPace) throws {
        let seconds = try #require(pace.seconds)
        #expect((2...8).contains(seconds))
        var playback = BraidingPlayback(durations: [1.85])
        playback.open(at: pace)
        #expect(playback.isPaused && playback.due == nil)
        playback.tap(at: start)
        #expect(playback.step == 0 && playback.due == start + seconds)
        playback.stepIfDue(at: start + seconds - 0.1)
        #expect(playback.step == 0)
        playback.stepIfDue(at: start + seconds)
        #expect(playback.step == 1 && playback.due == start + 2 * seconds)
        playback.tap(at: start + seconds)
        #expect(playback.isPaused && playback.step == 1)
        playback.tap(at: start + seconds)
        playback.stepIfDue(at: start + 1_000)
        #expect(playback.step == 2 && playback.due == start + 1_000 + seconds)
    }

    // MARK: Dans

    /// **丸四つ組 has two hands a dan; 八つ金剛 four, and the setting back**, which is still
    /// of the dan. The dan goes up past its end, and down again going back.
    @Test(arguments: [(BraidPresetID.maruYotsu4, 2), (.yatsuKongoS8, 5)])
    func aDanIsCountedAtItsEnd(braid: BraidPresetID, steps: Int) throws {
        let session = try session(of: braid)
        for step in 1..<steps {
            session.forward()
            #expect(session.progress == BraidingProgress(dans: 0, hands: step))
        }
        session.forward()
        #expect(session.progress == BraidingProgress(dans: 1, hands: 0))
        #expect(session.dan(ofStep: session.playback.step) == 2)
        session.back()
        #expect(session.progress == BraidingProgress(dans: 0, hands: steps - 1))
        // Undoing the setting, the dan shown goes down once it is undone (追補1).
        let last = steps - 1, isSetting = session.stage.stations(ofStep: last).isSetting
        #expect(session.stepCounted(at: .init(hand: last, time: 0.5, isGoingBack: true)) == (isSetting ? steps : last))
        #expect(session.stepCounted(at: .init(hand: last, time: 0)) == last)
    }

    /// Every braid can be braided, and how far it has come says the step to go on from.
    @Test(arguments: BraidPresetCatalog.presets)
    func everyBraidGoesOnFromWhereItCameTo(preset: BraidPreset) throws {
        let first = try session(of: preset.id)
        for _ in 0..<40 {
            first.forward()
            let again = try session(of: preset.id, at: first.progress)
            #expect(again.playback.step == first.playback.step)
            #expect(again.dan(ofStep: again.playback.step) == first.progress.dans + 1)
        }
    }

    /// **返し組 is braided a hand a tap, every time, and counted as the book counts it**
    /// (Task 113 追補1): twelve dans a 工程, six of S and six of Z, and the hand-overs
    /// between them named and counted in none — 「持ち替え 1 / 4 手目」 with eight threads,
    /// 「1 / 8 手目」 with sixteen (Task 137) and 「1 / 6 手目」 with twelve, whose dan is of three
    /// hands and not four (Task 140). Closed anywhere, it opens there again.
    @Test(arguments: [(BraidPresetID.yatsuKongoGaeshi8, 4, 4), (.jurokuKongoGaeshi16, 4, 8), (.juniKongoGaeshi12, 3, 6)])
    func theTurningBraidIsBraidedAHandATapInTwelveDans(braid: BraidPresetID, handsADan: Int, handsOver: Int) throws {
        let session = try session(of: braid)
        let stage = session.stage
        #expect(stage.fastForwardSteps.isEmpty)
        #expect(stage.durations.allSatisfy { $0 == BraidStepTiming.normal.hand })
        let all = (0..<stage.stepCount).map { stage.stations(ofStep: $0) }
        #expect(all.filter { !$0.isSetting }.count == 12 * handsADan + 2 * handsOver)
        #expect(all.allSatisfy { $0.handsInDan == ($0.handOver == nil ? handsADan : handsOver) })
        #expect(all.filter { $0.handOver != nil && !$0.isSetting }.allSatisfy { $0.sentence.hasPrefix("持ち替え：") })
        var headings = [session.heading(ofStep: 0)]
        for _ in 0..<stage.stepCount {
            session.forward()
            let step = session.playback.step
            if headings.last != session.heading(ofStep: step) { headings.append(session.heading(ofStep: step)) }
            let again = try self.session(of: braid, at: session.progress)
            #expect(again.playback.step == step)
        }
        let dans = { (range: ClosedRange<Int>) in range.map { BraidingStrings.dan($0) } }
        #expect(headings == dans(1...6) + ["持ち替え"] + dans(7...12) + ["持ち替え", "13 段目"])
        #expect(session.progress == BraidingProgress(dans: 12, hands: 0))
        // Going back into a hand-over, it is named until its setting is undone.
        session.back()
        let last = session.playback.step
        #expect(session.heading(ofStep: session.stepCounted(at: .init(hand: last, time: 0.5, isGoingBack: true)))
                == "13 段目")
        #expect(session.heading(ofStep: last) == "持ち替え" && session.dan(ofStep: last) == 12)
    }

    /// **Every other braid is braided as it was** (Task 113 追補1): none has a dan worked
    /// again or a hand-over, so playing every time changes none of its steps.
    @Test(arguments: BraidPresetCatalog.presets.filter { ![.yatsuKongoGaeshi8, .jurokuKongoGaeshi16, .juniKongoGaeshi12].contains($0.id) })
    func everyOtherBraidIsBraidedAsItWas(preset: BraidPreset) throws {
        let recipe = try #require(BraidMethodCatalog.recipe(for: preset.id))
        let stand = try #require(BraidMethodCatalog.stand(for: recipe))
        let shown = try #require(BraidStepStage(recipe: recipe, stand: stand))
        let braided = try session(of: preset.id).stage
        #expect(braided.stepCount == shown.stepCount && braided.durations == shown.durations)
        for step in 0..<shown.stepCount {
            #expect(braided.stations(ofStep: step) == shown.stations(ofStep: step))
            #expect(braided.threads(atStep: step) == shown.threads(atStep: step))
            #expect(shown.stations(ofStep: step).handOver == nil)
        }
        #expect(shown.fastForwardSteps.isEmpty)
    }

    // MARK: The numbers

    /// **Opened again where it was left, the stand is drawn as it was, numbers and all,
    /// and every number is on its ball** (Task 115, the author: 「糸位置のラベルは初期配置に
    /// しないで」): 返し組 at 「持ち替え 4 / 4 手目」, three of its four pairs crossed, and
    /// 八つ金剛 S at its third hand, and 十六金剛返し組 and 十二金剛返し組 in a hand-over and in a dan (Task 137,
    /// Task 140). **On a disk a number goes with its ball**, and no number stands at a place left empty.
    @Test(arguments: [
        (BraidPresetID.yatsuKongoGaeshi8, 33), (.yatsuKongoS8, 2), (.jurokuKongoGaeshi16, 33), (.jurokuKongoGaeshi16, 7),
        (.juniKongoGaeshi12, 27), (.juniKongoGaeshi12, 6),
    ])
    func openedAgainTheNumbersAreOnTheBallsAsBefore(braid: BraidPresetID, steps: Int) throws {
        let braided = try session(of: braid)
        for _ in 0..<steps { braided.forward() }
        let opened = try session(of: braid, at: braided.progress)
        let later = Date.now.addingTimeInterval(60)
        func picture(_ session: BraidingSession) -> BraidStepStage.Picture {
            session.picture(at: session.position(at: later, reduceMotion: false), reduceMotion: false)
        }
        let shown = picture(braided)
        #expect(picture(opened) == shown)
        if [27, 33].contains(steps) {
            let stations = braided.stage.stations(ofStep: steps)
            #expect(braided.heading(ofStep: steps) == "持ち替え" && stations.hand == 3 && !stations.isSetting)
        }

        func turn(_ ball: BraidStepFrame.Ball) -> Double { BraidStepFrame.turn(of: ball.point) }
        func isAt(_ turn: Double, _ other: Double) -> Bool { abs(BraidBookWorking.between(turn, other)) < 1e-9 }
        // Some ball is off its place, where the places' numbers would not be on it.
        #expect(shown.frame.balls.contains { ball in
            !braided.stage.labels.contains { $0.text == "\(ball.thread)" && isAt($0.turn, turn(ball)) }
        })
        #expect(shown.labels.count == shown.frame.balls.count)
        for ball in shown.frame.balls {
            #expect(shown.labels.contains { $0.text == "\(ball.thread)" && isAt($0.turn, turn(ball)) && $0.opacity == 1 })
        }
    }

    /// **No number jumps** (Task 115): at the end of every step of a round the numbers are
    /// those the next step begins with — setting the threads back turns each number into
    /// the place its ball is set back at —, and a round stand's faces stay where they are.
    /// **江戸八つ組's dan, 八つ瀬組's, 唐八つ組's and 変わり唐八つ組's end with no setting**, every thread where the
    /// dan began, and their last hand turns the numbers instead (Task 123 追補1, Task 124,
    /// Task 125).
    @Test(arguments: BraidPresetCatalog.presets)
    func noNumberJumps(preset: BraidPreset) throws {
        let stage = try session(of: preset.id).stage
        func numbers(_ picture: BraidStepStage.Picture) -> [BraidStepStage.ShownLabel] {
            picture.labels.sorted { ($0.text, $0.turn) < ($1.text, $1.turn) }
        }
        for reduceMotion in [false, true] {
            for step in 0..<stage.stepCount {
                let end = numbers(stage.picture(atStep: step, time: stage.durations[step], reduceMotion: reduceMotion))
                let next = numbers(stage.picture(atStep: step + 1, time: 0, reduceMotion: reduceMotion))
                let said = "\(preset.id.rawValue) step \(step) \(reduceMotion)"
                #expect(end.map(\.text) == next.map(\.text), "\(said)")
                #expect(zip(end, next).allSatisfy {
                    abs(BraidBookWorking.between($0.turn, $1.turn)) < 1e-9 && $0.opacity == 1 && $1.opacity == 1
                }, "\(said)")
                if !stage.numbersGoRound { #expect(end.count == stage.labels.count) }
            }
        }
    }

    /// **Within a hand every number stays on its ball, but in a dan's last hand that
    /// leaves every thread where the dan began** (Task 123 追補1): there the tenth hand of
    /// 江戸八つ組 and of 八つ瀬組, the seventh of 唐八つ組 and of 変わり唐八つ組, and the eighth of 内記組 turn them, as their carries go,
    /// into the places the balls end at — the next dan's names —, as a setting does; its
    /// step and its words are as they were.
    /// **No other braid has a hand whose numbers turn**, so every other stand is drawn
    /// as before: in each hand, at every moment, each ball has its own number and no other.
    @Test(arguments: BraidPresetCatalog.presets)
    func numbersTurnWithinAHandOnlyWhereTheDanEndsInTheStartingForm(preset: BraidPreset) throws {
        let stage = try session(of: preset.id).stage
        guard stage.numbersGoRound else { return }
        let ends = try #require(stage.working.round.first).ends
        let endsInTheStartingForm = [BraidPresetID.edoYatsu8, .yatsuse8, .karaYatsu8, .kawariKaraYatsu8, .naiki16].contains(preset.id)
        func isOn(_ label: BraidStepStage.ShownLabel, _ ball: BraidStepFrame.Ball) -> Bool {
            abs(BraidBookWorking.between(label.turn, BraidStepFrame.turn(of: ball.point))) < 1e-9
        }
        func named(_ picture: BraidStepStage.Picture, _ name: (Int) -> Int?) -> Bool {
            picture.labels.count == picture.frame.balls.count && picture.frame.balls.allSatisfy { ball in
                picture.labels.contains { $0.text == name(ball.thread).map { "\($0)" } && isOn($0, ball) && $0.opacity == 1 }
            }
        }
        var turned = [Int]()
        for reduceMotion in [false, true] {
            for step in 0..<stage.stepCount {
                let duration = stage.durations[step]
                for share in stride(from: 0.0, through: 1.0, by: 0.05) {
                    let picture = stage.picture(atStep: step, time: duration * share, reduceMotion: reduceMotion)
                    guard !picture.moment.stations.isSetting else { continue }
                    let said = "\(preset.id.rawValue) step \(step) at \(share) \(reduceMotion)"
                    if named(picture, { $0 }) { continue }
                    turned.append(step)
                    #expect(endsInTheStartingForm && step == stage.stepCount - 1, "\(said)")
                    #expect(share > 0 && picture.moment.stations.endsInTheStartingForm, "\(said)")
                }
                if endsInTheStartingForm, step == stage.stepCount - 1 {
                    #expect(named(stage.picture(atStep: step, time: duration, reduceMotion: reduceMotion)) { ends[$0] })
                }
            }
        }
        #expect(turned.isEmpty != endsInTheStartingForm)
    }

    // MARK: Kept with the project

    @Test func howFarItHasComeIsKeptAndGoneOnFrom() throws {
        let store = try savedStore(of: .yatsuKongoS8)
        let id = try #require(store.currentProjectID)
        let saved = try #require(try service.load(id: id)?.updatedAt)
        store.requestBraiding()
        let braiding = try #require(store.braiding)
        for _ in 0..<7 { braiding.forward() }
        container.mainContext.rollback()

        let again = self.store(id)
        #expect(again.braidingProgress == BraidingProgress(dans: 1, hands: 2))
        #expect(!again.hasUnsavedChanges)
        #expect(try service.load(id: id)?.updatedAt == saved)
        again.requestBraiding()
        #expect(again.braiding?.playback.step == 7)
        again.braiding?.startAgain()
        #expect(self.store(id).braidingProgress == .none)
    }

    /// Other colours leave it; another braid begins again, and so does a copy.
    @Test func itStaysWithItsProjectAndItsBraid() throws {
        let store = try savedStore(of: .yatsuKongoS8)
        let id = try #require(store.currentProjectID)
        store.requestBraiding()
        store.braiding?.forward()
        let one = BraidingProgress(dans: 0, hands: 1)

        store.setColor(ThreadColorID(rawValue: "amerry-f-513"), at: 1)
        store.overwrite()
        #expect(store.braidingProgress == one)

        store.presentDuplicateSaveSheet()
        store.submitNameSheet()
        #expect(store.braidingProgress == .none)
        #expect(self.store(id).braidingProgress == one)

        let original = self.store(id)
        original.selectBraidPreset(.kakuYatsu8)
        original.overwrite()
        #expect(original.braidingProgress == .none)
    }

    /// **A project never saved is braided at once, its name not asked** (Task 116; until
    /// then it was saved first). How far it comes is not kept: closed and opened again it
    /// begins again, and saved afterwards it begins again too.
    @Test func aProjectNeverSavedIsBraidedAtOnceAndNotKept() throws {
        let store = store(startingWith: .maruYotsu4)
        store.requestBraiding()
        #expect(store.nameSheetPurpose == nil && !store.showsSaveBeforeBraiding)
        let braiding = try #require(store.braiding)
        #expect(braiding.playback.step == 0)
        for _ in 0..<3 { braiding.forward() }
        #expect(braiding.playback.step == 3)

        store.braiding = nil
        store.braidingHasGone()
        #expect(store.braidingProgress == .none && !store.showsKeepError)
        store.requestBraiding()
        #expect(store.braiding?.playback.step == 0)

        store.braiding = nil
        store.presentNewSaveSheet()
        store.proposedName = "丸四つ"
        store.submitNameSheet()
        let id = try #require(store.currentProjectID)
        #expect(store.braidingProgress == .none)
        #expect(try service.load(id: id)?.braidingProgress == BraidingProgress.none)
        store.requestBraiding()
        #expect(store.braiding?.playback.step == 0)
    }

    /// **A saved project changed since is saved first**, and only then braided: its dans
    /// are kept with what is braided. As it was before Task 116.
    @Test func aSavedProjectChangedSinceIsSavedBeforeItIsBraided() throws {
        let store = try savedStore(of: .maruYotsu4)
        store.setColor(ThreadColorID(rawValue: "amerry-f-513"), at: 1)
        store.requestBraiding()
        #expect(store.showsSaveBeforeBraiding && store.braiding == nil)
        store.overwriteAndBraid()
        #expect(!store.hasUnsavedChanges && store.braiding != nil)

        store.braiding = nil
        store.setColor(ThreadColorID(rawValue: "amerry-f-514"), at: 2)
        store.requestBraiding()
        store.saveAsAndBraid()
        #expect(store.nameSheetPurpose == .duplicate && store.braiding == nil)
        store.submitNameSheet()
        store.nameSheetHasGone()
        #expect(!store.hasUnsavedChanges && store.braiding != nil)
    }

    @Test func aProjectWithNoBraidIsNotBraided() {
        let store = store()
        store.requestBraiding()
        #expect(store.braiding == nil && store.nameSheetPurpose == nil)
    }

    // MARK: The words

    @Test func aSentenceIsBrokenWhereItIsSaid() {
        #expect(BraidingWords.lines(of: "場所5の糸を、左回りに場所2の隣へ")
                == ["場所5の糸を、", "左回りに場所2の隣へ"])
        #expect(BraidingWords.lines(of: "1面の糸を3面へ、3面の糸を1面へ（時計回り、同時に）")
                == ["1面の糸を3面へ、", "3面の糸を1面へ", "（時計回り、同時に）"])
        #expect(BraidingWords.lines(of: "位置をそろえる") == ["位置をそろえる"])
    }

    /// **No braid's words are cut or small** on an iPhone 16 or an iPad (A16), either way
    /// up, at the standard and the largest text size. The rooms are those measured on
    /// iOS 27.2 between the system's bars (Task 115): the bars took 106–135 points of
    /// height that the screen's own buttons had before.
    @Test(arguments: [
        CGSize(width: 369, height: 653), CGSize(width: 710, height: 237),
        CGSize(width: 796, height: 1_020), CGSize(width: 1_156, height: 660),
    ])
    func everyBraidsWordsFit(room: CGSize) throws {
        for (largeText, largest) in [(false, 54.0), (true, 95.0)] {
            let words = BraidingLayout(room: room, largeText: largeText).words
            for preset in BraidPresetCatalog.presets {
                let sentences = try session(of: preset.id).sentences
                let size = BraidingWords.size(of: sentences, in: words, largest: largest)
                #expect(size >= 22, "\(preset.id.rawValue) \(largeText) \(size)")
            }
        }
    }

    /// **「1つ」 stays on one line** (Task 125 追補1), in every hand that slides a thread, at
    /// the size the braid's words are given; the mark that keeps it there takes no width,
    /// no line is added past the room, and VoiceOver is not given it.
    @Test(arguments: [
        CGSize(width: 369, height: 653), CGSize(width: 710, height: 237),
        CGSize(width: 796, height: 1_020), CGSize(width: 1_156, height: 660),
    ])
    func aSlidesCountIsNotBrokenInTwo(room: CGSize) throws {
        let mark = BraidStepsStrings.wordJoiner
        for (largeText, largest) in [(false, 54.0), (true, 95.0)] {
            let words = BraidingLayout(room: room, largeText: largeText).words
            for braid in [BraidPresetID.edoYatsu8, .yatsuse8, .karaYatsu8, .kawariKaraYatsu8] {
                let sentences = try session(of: braid).sentences
                let font = UIFont.systemFont(
                    ofSize: BraidingWords.size(of: sentences, in: words, largest: largest), weight: .semibold
                )
                let slides = sentences.filter { $0.contains("つ寄せる") }
                #expect(slides.count == ([.karaYatsu8, .kawariKaraYatsu8].contains(braid) ? 1 : 2))
                for slide in slides {
                    let plain = slide.replacingOccurrences(of: mark, with: "")
                    #expect(slide.contains("1\(mark)つ寄せる") && plain.count == slide.count - 1)
                    #expect(BraidStepsStrings.accessibilityValue(count: nil, sentence: slide) == plain)
                    #expect(abs(width(of: slide, font) - width(of: plain, font)) < 0.01)
                    let rows = BraidingWords.lines(of: slide).flatMap { self.rows(of: $0, font, in: words.width) }
                    #expect(rows.filter { $0.contains("1\(mark)つ") }.count == 1, "\(braid.rawValue) \(rows)")
                    // The dan above them and the book below, as `size` reckons them.
                    let taken = CGFloat(rows.count + 1) * ceil(font.lineHeight) + 0.7 * font.pointSize
                        + ceil(UIFont.systemFont(ofSize: 12).lineHeight)
                    #expect(taken <= words.height, "\(braid.rawValue) \(rows)")
                }
            }
        }
    }

    private func width(of text: String, _ font: UIFont) -> CGFloat {
        (text as NSString).size(withAttributes: [.font: font]).width
    }

    /// A line as it is broken in a width.
    private func rows(of line: String, _ font: UIFont, in width: CGFloat) -> [String] {
        let text = NSAttributedString(string: line, attributes: [.font: font])
        let typesetter = CTTypesetterCreateWithAttributedString(text)
        var (rows, start) = ([String](), 0)
        while start < text.length {
            let length = CTTypesetterSuggestLineBreak(typesetter, start, Double(width))
            rows.append(text.attributedSubstring(from: NSRange(location: start, length: length)).string)
            start += length
        }
        return rows
    }

    // MARK: -

    private var service: ProjectEditorPersistenceService {
        ProjectEditorPersistenceService(context: container.mainContext)
    }

    private func store(
        _ id: UUID? = nil, startingWith braid: BraidPresetID? = nil
    ) -> ProjectEditorStore {
        ProjectEditorStore(persistence: service, projectID: id, startingWith: braid)
    }

    private func savedStore(of braid: BraidPresetID) throws -> ProjectEditorStore {
        let store = store(startingWith: braid)
        store.presentNewSaveSheet()
        store.proposedName = "組む作品"
        store.submitNameSheet()
        try #require(store.isExistingProject && !store.hasUnsavedChanges)
        return store
    }

    private func session(
        of braid: BraidPresetID, at progress: BraidingProgress = .none
    ) throws -> BraidingSession {
        let recipe = try #require(BraidMethodCatalog.recipe(for: braid))
        return try #require(BraidingSession(
            recipe: recipe, assignments: recipe.colouring, progress: progress, keep: { _ in }
        ))
    }
}
