import SwiftUI

/// **The stand over the whole screen, to braid beside** (Task 108): the hand to be worked
/// now, large enough to read from where the hands are, and moved on without aiming —
/// a tap anywhere is the next hand, and one down the left side the last.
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
                buttons(in: layout, backHintWidth: Self.backHintWidth(in: geometry))
                    .padding(.horizontal, Self.padding)
            }
        }
        // It has the focus for the keys, and room was made under it for a keyboard.
        .ignoresSafeArea(.keyboard)
        .background(Color(uiColor: .systemBackground))
        .persistentSystemOverlays(.hidden)
        .focusable()
        .focusEffectDisabled()
        .focused($takesKeys)
        .onKeyPress(keys: [.rightArrow, .space, .leftArrow], phases: .down) { press in
            press.key == .leftArrow ? session.back() : session.forward()
            return .handled
        }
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
            let position = session.playback.position(at: context.date).shown(reduceMotion: reduceMotion)
            let moment = session.stage.moment(
                atStep: position.hand, time: position.time, reduceMotion: reduceMotion
            )
            let stations = moment.stations
            let stand = BraidStandDrawing(
                frame: BraidStepFrame.at(
                    moment.time, of: stations, carried: stations.carried,
                    reduceMotion: reduceMotion, timing: moment.timing, goingBack: position.isGoingBack
                ),
                stage: session.stage, colours: session.colours, threads: moment.threads, seenFromAfar: true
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
                        words
                    }
                } else {
                    VStack(spacing: BraidingLayout.spacing) {
                        stand
                        words
                    }
                    .padding(.top, BraidingLayout.barHeight)
                    .padding(.bottom, BraidingLayout.hintHeight)
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .onChange(of: session.playback.hasSlid(at: context.date)) { _, hasSlid in
                if hasSlid { session.settle() }
            }
        }
    }

    // MARK: What it is moved on by

    /// **The whole screen, its edges too**, under the two buttons. VoiceOver finds one
    /// thing here, which reads the hand: activating it is a tap, and one hand on and one
    /// back are its actions.
    private var tapArea: some View {
        GeometryReader { geometry in
            Color.clear
                .contentShape(.rect)
                .onTapGesture { location in
                    session.tap(.init(x: location.x, width: geometry.size.width))
                }
        }
        .ignoresSafeArea()
        .accessibilityElement()
        .accessibilityLabel(BraidStepsStrings.standAccessibilityLabel)
        .accessibilityValue(spoken)
        .accessibilityHint(tapHint)
        .accessibilityAddTraits(.isButton)
        .accessibilityAction { session.tap(.forward) }
        .accessibilityAction(named: BraidStepsStrings.stepForward) { session.forward() }
        .accessibilityAction(named: BraidStepsStrings.stepBack) { session.back() }
        .accessibilityIdentifier(BraidingAccessibilityIdentifiers.stand)
    }

    /// The room for 「1手戻る」 in the side that goes back: a word of it outside would go
    /// forward. **Nothing else shows the side** (the author, 追補1), so it has to be right.
    private static func backHintWidth(in geometry: GeometryProxy) -> CGFloat {
        let insets = geometry.safeAreaInsets
        let whole = geometry.size.width + insets.leading + insets.trailing
        return max(0, whole * BraidingPlayback.Side.backShare - insets.leading - padding)
    }

    /// The two buttons at the top, out of the way of a tap, and what a tap does at the foot.
    private func buttons(in layout: BraidingLayout, backHintWidth: CGFloat) -> some View {
        VStack(spacing: 0) {
            HStack {
                if layout.isWide {
                    Color.clear.frame(width: layout.standSide, height: 1).allowsHitTesting(false)
                }
                paceMenu
                Spacer(minLength: BraidingLayout.spacing)
                Button(BraidingStrings.close, action: close)
                    .accessibilityIdentifier(BraidingAccessibilityIdentifiers.close)
            }
            .buttonStyle(.bordered)
            .buttonBorderShape(.capsule)
            .controlSize(.large)
            .dynamicTypeSize(...DynamicTypeSize.accessibility1)
            // Off the very edge of a phone on its side, which has no safe area there.
            .padding(.top, layout.isWide ? 8 : 0)
            .frame(height: BraidingLayout.barHeight)
            Spacer(minLength: 0)
            HStack {
                HStack(spacing: 4) {
                    Image(systemName: "chevron.left")
                    Text(BraidingStrings.tapBack)
                }
                .lineLimit(1)
                .minimumScaleFactor(0.5)
                .frame(width: backHintWidth, alignment: .leading)
                Spacer(minLength: BraidingLayout.spacing)
                HStack(spacing: 4) {
                    Text(tapHint)
                    Image(systemName: tapSymbol)
                }
                .foregroundStyle(session.playback.isPaused ? AnyShapeStyle(.tint) : AnyShapeStyle(.secondary))
            }
            .font(.callout.weight(.semibold))
            .foregroundStyle(.secondary)
            .dynamicTypeSize(...DynamicTypeSize.accessibility1)
            .frame(height: BraidingLayout.hintHeight)
            .allowsHitTesting(false)
            .accessibilityHidden(true)
        }
    }

    private var paceMenu: some View {
        Menu {
            // First, because an iPhone on its side has no room for the whole menu, and what is last there
            // is only found by scrolling. It asks before it does anything.
            Button(BraidingStrings.startAgain, systemImage: "arrow.counterclockwise", role: .destructive) {
                session.pause()
                asksToStartAgain = true
            }
            .disabled(session.playback.step == 0)
            Divider()
            Picker(BraidingStrings.pace, selection: paceBinding) {
                ForEach(BraidingPace.all, id: \.self) { Text(BraidingStrings.paceChoice($0)).tag($0) }
            }
        } label: {
            Label(
                BraidingStrings.paceName(pace), systemImage: pace == .byTaps ? "hand.tap" : "timer"
            )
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

    private var tapSymbol: String {
        guard pace.seconds != nil else { return "chevron.right" }
        return session.playback.isPaused ? "play.fill" : "pause.fill"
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
            (begins ? "\(BraidingStrings.dan(session.dan(ofStep: step)))。" : "") + stations.sentence
        ).post()
    }
}

enum BraidingAccessibilityIdentifiers {
    static let begin = "braiding.begin"
    static let stand = "braiding.stand"
    static let pace = "braiding.pace"
    static let close = "braiding.close"
}
