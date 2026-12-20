import SwiftUI

/// **The stand over the whole screen, to braid beside** (Task 108): the hand to be worked
/// now, large enough to read from where the hands are, and moved on without aiming —
/// a tap anywhere is the next hand.
///
/// **Everything else is the system's own** (Task 115, the author: 「純正UI部品をできるだけ
/// 用いる」): × at the top left, 「最初から」 and the pace at the top right, and ‹ › at the
/// foot, one hand back and one on, together.
///
/// The steps, the drawing and the words are the detail's (`BraidStepStage`,
/// `BraidStandDrawing`, `BraidStepsStrings`). What is new here is the dan it has come to,
/// which the project keeps.
struct BraidingView: View {
    let session: BraidingSession
    let close: () -> Void

    /// The pace chosen last, for the next braid too.
    @AppStorage("braiding.pace") private var pace = BraidingPace.byTaps
    @State private var asksToStartAgain = false
    @FocusState private var takesKeys: Bool
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize
    @Environment(\.scenePhase) private var scenePhase

    /// The words' largest size at the standard text size.
    private static let largestWords: CGFloat = 54
    private static let padding: CGFloat = 12

    var body: some View {
        NavigationStack {
            GeometryReader { geometry in
                let layout = BraidingLayout(
                    room: CGSize(
                        width: max(0, geometry.size.width - 2 * Self.padding), height: geometry.size.height
                    ),
                    largeText: dynamicTypeSize.isAccessibilitySize
                )
                let wordSize = BraidingWords.size(
                    of: session.sentences, in: layout.words,
                    largest: UIFontMetrics(forTextStyle: .largeTitle).scaledValue(for: Self.largestWords)
                )
                ZStack {
                    shown(in: layout, wordSize: wordSize)
                        .padding(.horizontal, Self.padding)
                        .accessibilityHidden(true)
                    tapArea
                }
            }
            // It has the focus for the keys, and room was made under it for a keyboard.
            .ignoresSafeArea(.keyboard)
            .background(Color(uiColor: .systemBackground))
            .focusable()
            .focusEffectDisabled()
            .focused($takesKeys)
            .onKeyPress(keys: [.rightArrow, .space, .leftArrow], phases: .down) { press in
                press.key == .leftArrow ? session.back() : session.forward()
                return .handled
            }
            .toolbar { toolbar }
        }
        .persistentSystemOverlays(.hidden)
        .onAppear {
            session.open(at: pace)
            takesKeys = true
            UIApplication.shared.isIdleTimerDisabled = true
            AppOrientation.allowAnIPhoneOnItsSide(true)
        }
        .onDisappear {
            UIApplication.shared.isIdleTimerDisabled = false
            AppOrientation.allowAnIPhoneOnItsSide(false)
        }
        .onChange(of: scenePhase) { _, phase in
            if phase == .background { session.pause() }
        }
        .onChange(of: session.playback.step) { announce() }
        .task(id: session.playback.due) {
            guard let due = session.playback.due else { return }
            try? await Task.sleep(for: .seconds(max(0, due.timeIntervalSinceNow)))
            if !Task.isCancelled { session.stepIfDue() }
        }
        .alert(BraidingStrings.startAgainTitle, isPresented: $asksToStartAgain) {
            Button(BraidingStrings.cancel, role: .cancel) {}
            Button(BraidingStrings.startAgainConfirm, role: .destructive) { session.startAgain() }
        } message: {
            let stations = session.stage.stations(ofStep: session.playback.step)
            Text(BraidingStrings.startAgainMessage(
                dan: session.dan(ofStep: session.playback.step), hand: stations.hand + 1,
                handOver: stations.handOver
            ))
        }
    }

    // MARK: What is shown

    private func shown(in layout: BraidingLayout, wordSize: CGFloat) -> some View {
        TimelineView(.animation(minimumInterval: nil, paused: session.playback.slidingSince == nil)) { context in
            let position = session.position(at: context.date, reduceMotion: reduceMotion)
            let picture = session.picture(at: position, reduceMotion: reduceMotion)
            let stations = picture.moment.stations
            let stand = BraidStandDrawing(
                frame: picture.frame, stage: session.stage, colours: session.colours,
                threads: picture.moment.threads, labels: picture.labels, seenFromAfar: true
            )
            .frame(width: layout.standSide, height: layout.standSide)
            let countedStep = session.stepCounted(at: position)
            let counted = session.stage.stations(ofStep: countedStep)
            let words = BraidingWords(
                heading: session.heading(ofStep: countedStep),
                count: BraidStepsStrings.count(counted.hand + 1, of: counted.handsInDan),
                sentence: stations.sentence, source: session.source, size: wordSize
            )
            .frame(width: layout.words.width, height: layout.words.height)
            Group {
                if layout.isWide {
                    HStack(spacing: BraidingLayout.besideSpacing) {
                        stand
                        VStack(spacing: BraidingLayout.spacing) {
                            words
                            hint
                        }
                    }
                } else {
                    VStack(spacing: BraidingLayout.spacing) {
                        stand
                        words
                        hint
                    }
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .onChange(of: session.playback.hasSlid(at: context.date)) { _, hasSlid in
                if hasSlid { session.settle() }
            }
        }
    }

    /// **What a tap does, in a line at the foot** (Task 115): the screen is the button.
    private var hint: some View {
        Text(tapHint)
            .font(.footnote.weight(.semibold))
            .foregroundStyle(session.playback.isPaused ? AnyShapeStyle(.tint) : AnyShapeStyle(.secondary))
            .lineLimit(1)
            .minimumScaleFactor(0.5)
            .dynamicTypeSize(...DynamicTypeSize.accessibility1)
            .frame(height: BraidingLayout.hintHeight)
    }

    // MARK: What it is moved on by

    /// **The whole screen, its edges too**, under the bars. VoiceOver finds one thing
    /// here, which reads the hand: activating it is a tap, and one hand on and one back
    /// are its actions.
    private var tapArea: some View {
        Color.clear
            .contentShape(.rect)
            .onTapGesture { session.tap() }
            .ignoresSafeArea()
            .accessibilityElement()
            .accessibilityLabel(BraidStepsStrings.standAccessibilityLabel)
            .accessibilityValue(spoken)
            .accessibilityHint(tapHint)
            .accessibilityAddTraits(.isButton)
            .accessibilityAction { session.tap() }
            .accessibilityAction(named: BraidStepsStrings.stepForward) { session.forward() }
            .accessibilityAction(named: BraidStepsStrings.stepBack) { session.back() }
            .accessibilityIdentifier(BraidingAccessibilityIdentifiers.stand)
    }

    /// × at the top left; 「最初から」 and the pace at the top right, **together**: neither
    /// does anything at one touch — the one asks first and the other opens a list —, so
    /// one missed for the other costs nothing. ‹ › at the foot, together, one hand back
    /// and one on.
    @ToolbarContentBuilder
    private var toolbar: some ToolbarContent {
        ToolbarItem(placement: .cancellationAction) {
            SheetCloseButton(action: close)
                .accessibilityIdentifier(BraidingAccessibilityIdentifiers.close)
        }
        ToolbarItemGroup(placement: .topBarTrailing) {
            Button(BraidingStrings.startAgain, systemImage: "arrow.counterclockwise") {
                session.pause()
                asksToStartAgain = true
            }
            .labelStyle(.iconOnly)
            .disabled(session.playback.step == 0)
            .accessibilityIdentifier(BraidingAccessibilityIdentifiers.startAgain)
            paceMenu
        }
        ToolbarItemGroup(placement: .bottomBar) {
            Button(BraidStepsStrings.stepBack, systemImage: "chevron.backward") { session.back() }
                .labelStyle(.iconOnly)
                .disabled(session.playback.step == 0)
                .accessibilityIdentifier(BraidingAccessibilityIdentifiers.back)
            Button(BraidStepsStrings.stepForward, systemImage: "chevron.forward") { session.forward() }
                .labelStyle(.iconOnly)
                .accessibilityIdentifier(BraidingAccessibilityIdentifiers.forward)
        }
    }

    /// **The pace chosen, and only that, is its label** (the author: 「選択したラベルが
    /// 表示されないのは気持ち悪い」); a tick by it in the list.
    private var paceMenu: some View {
        Menu {
            Picker(BraidingStrings.pace, selection: paceBinding) {
                ForEach(BraidingPace.all, id: \.self) { Text(BraidingStrings.paceChoice($0)).tag($0) }
            }
        } label: {
            Text(BraidingStrings.paceName(pace))
        }
        .accessibilityLabel(BraidingStrings.pace)
        .accessibilityValue(BraidingStrings.paceName(pace))
        .accessibilityIdentifier(BraidingAccessibilityIdentifiers.pace)
    }

    private var paceBinding: Binding<BraidingPace> {
        Binding(get: { pace }, set: { chosen in
            pace = chosen
            session.choose(chosen)
        })
    }

    private var tapHint: String {
        guard pace.seconds != nil else { return BraidingStrings.tapForward }
        return session.playback.isPaused ? BraidingStrings.tapResume : BraidingStrings.tapPause
    }

    // MARK: What is said

    private var spoken: String {
        let stations = session.stage.stations(ofStep: session.playback.step)
        return BraidingStrings.accessibilityValue(
            dan: session.dan(ofStep: session.playback.step), handOver: stations.handOver,
            count: BraidStepsStrings.count(stations.hand + 1, of: stations.handsInDan),
            sentence: stations.sentence
        )
    }

    /// The hand to be worked now, the dan before it as one begins.
    private func announce() {
        guard UIAccessibility.isVoiceOverRunning else { return }
        let step = session.playback.step
        let stations = session.stage.stations(ofStep: step)
        // A hand-over's sentence says its name; it begins no dan.
        let begins = stations.hand == 0 && !stations.isSetting && stations.handOver == nil
        AccessibilityNotification.Announcement(
            BraidStepsStrings.accessibilityValue(
                count: begins ? BraidingStrings.dan(session.dan(ofStep: step)) : nil, sentence: stations.sentence
            )
        ).post()
    }
}

enum BraidingAccessibilityIdentifiers {
    static let begin = "braiding.begin"
    static let stand = "braiding.stand"
    static let pace = "braiding.pace"
    static let close = "braiding.close"
    static let startAgain = "braiding.start-again"
    static let back = "braiding.back"
    static let forward = "braiding.forward"
}
