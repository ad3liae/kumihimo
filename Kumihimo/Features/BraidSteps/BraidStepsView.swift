import SwiftUI

/// **A braid's working, hand by hand, on a round stand seen from above** (Task
/// 061): the stand's top, the hole in its middle, a bobbin for every thread in
/// the thread's colour and its thread running in to the middle. Each hand lights
/// the threads it carries, points where they go, and slides them there — round
/// the rim, or straight over the mirror where a round stand's book says so — and
/// then settles: the book's adjustments (Task 067). Once a dan is done, one more
/// step sets every thread back in the starting form, not counted as a hand
/// (Task 068). Beside it, or under it where there is no room,
/// the hand in words, how far through its dan it is and the book it comes
/// from (Task 070); under both, back a hand, play, on a hand.
///
/// **Place 1's island at the top**, the places running clockwise as the
/// colouring screen draws them, so the colours stand where the person put
/// them. The drawing reads the stage only (`BraidStepStage`), never the braid's
/// name.
struct BraidStepsView: View {
    /// Every thread at every moment of every hand, and the hand in words: the
    /// braid worked as its book works it (Task 067).
    private let stage: BraidStepStage?
    private let colours: [Int: ThreadColorID]
    /// The book and pages the steps come from, by the book's title (Task 070).
    private let source: BraidSource?
    /// The room offered: the width to keep inside, and the height to fill.
    private let room: CGSize
    /// The thread picked out, by the place it began at, and what picks one
    /// (Task 106).
    private let selected: Int?
    private let fadesOthers: Bool
    private let select: (Int?) -> Void

    @State private var playback: BraidStepPlayback
    @State private var wordsHeight: CGFloat = 0
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.dynamicTypeSize) private var dynamicTypeSize

    static let minimumStandHeight: CGFloat = 150
    /// The least width the words take beside the stand.
    private static let minimumColumnWidth: CGFloat = 140
    private static let spacing: CGFloat = 8

    init(
        recipe: BraidRecipe?, assignments: [ThreadAssignment], room: CGSize,
        selected: Int? = nil, fadesOthers: Bool = true, select: @escaping (Int?) -> Void = { _ in }
    ) {
        let colours = Dictionary(
            assignments.map { ($0.position, $0.colorID) }, uniquingKeysWith: { first, _ in first }
        )
        let stage = recipe.flatMap { recipe in
            BraidMethodCatalog.stand(for: recipe).flatMap { BraidStepStage(recipe: recipe, stand: $0) }
        }
        self.stage = stage
        self.colours = colours
        self.source = recipe?.source
        self.room = room
        self.selected = selected
        self.fadesOthers = fadesOthers
        self.select = select
        // The playback steps through the hands, the settings and the
        // fast-forwards, on and on: the stage plays its round again, the
        // threads going on.
        _playback = State(initialValue: BraidStepPlayback(
            durations: stage?.durations ?? [BraidStepTiming.normal.hand],
            passedGoingBack: stage?.fastForwardSteps ?? []
        ))
    }

    var body: some View {
        Group {
            if let stage {
                TimelineView(.animation(minimumInterval: nil, paused: !playback.isRunning)) { context in
                    let position = playback.position(at: context.date).shown(reduceMotion: reduceMotion)
                    let picture = stage.picture(
                        atStep: position.hand, time: position.time, reduceMotion: reduceMotion,
                        goingBack: position.isGoingBack
                    )
                    let moment = picture.moment
                    let stations = moment.stations
                    let sentence = stations.sentence
                    // No count while fast-forwarding: the hands go by too fast to read.
                    let count = stations.isFastForward
                        ? nil : BraidStepsStrings.count(stations.hand + 1, of: stations.handsInDan)
                    let frame = picture.frame
                    arranged(
                        stand: BraidStandDrawing(
                            frame: frame,
                            stage: stage,
                            colours: colours,
                            threads: moment.threads,
                            labels: picture.labels,
                            selected: selected,
                            fadesOthers: fadesOthers
                        )
                        .accessibilityElement()
                        .accessibilityLabel(BraidStepsStrings.standAccessibilityLabel)
                        .accessibilityValue(
                            BraidStepsStrings.accessibilityValue(count: count, sentence: sentence)
                        )
                        .overlay {
                            BraidStandBalls(
                                frame: frame, labels: stage.labels, numbersGoRound: stage.numbersGoRound,
                                threads: moment.threads,
                                colours: colours, selected: selected, select: select
                            )
                        },
                        words: words(sentence: sentence, count: count)
                    )
                    .onChange(of: position.hand) {
                        announce(sentence)
                    }
                    .onChange(of: playback.hasFinishedStepping(at: context.date)) { _, finished in
                        if finished { playback.settle(at: .now) }
                    }
                }
            } else {
                Text(BraidStepsStrings.nothingToShow)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity, minHeight: Self.minimumStandHeight)
            }
        }
    }

    /// **The stand with the words beside it, and the buttons under both, when
    /// that gives the stand more room** than putting everything under it — an
    /// iPhone held upright and anything wider, where the lower part is short and
    /// wide. Never at the accessibility text sizes, where the words need the
    /// width.
    private var sideBySide: Bool {
        guard !dynamicTypeSize.isAccessibilitySize else { return false }
        return besideSide >= min(room.width, room.height - Self.wordsAllowance)
    }

    /// The stand's side when the words stand beside it.
    private var besideSide: CGFloat {
        min(room.height - Self.controlsAllowance - Self.spacing,
            room.width - Self.minimumColumnWidth - 2 * Self.spacing)
    }

    /// Roughly what the words and buttons take under the stand: two lines, the
    /// count, the source, the buttons; and the buttons alone.
    private static let wordsAllowance: CGFloat = 140
    private static let controlsAllowance: CGFloat = 58

    /// **Everything kept inside `room.width`**: the words wrap in a column of
    /// fixed width, and the buttons share the full width, so a large text size
    /// makes the part taller, never wider.
    @ViewBuilder
    private func arranged(stand: some View, words: some View) -> some View {
        if sideBySide {
            let side = max(Self.minimumStandHeight, besideSide.rounded(.down))
            VStack(spacing: Self.spacing) {
                HStack(spacing: 2 * Self.spacing) {
                    stand.frame(width: side, height: side)
                    words.frame(width: max(0, room.width - side - 2 * Self.spacing))
                }
                controls
            }
            .frame(width: room.width)
        } else {
            VStack(spacing: Self.spacing) {
                stand.frame(
                    height: max(Self.minimumStandHeight, (room.height - wordsHeight - Self.spacing).rounded(.down))
                )
                VStack(spacing: Self.spacing) {
                    words
                    controls
                }
                .onGeometryChange(for: CGFloat.self) { $0.size.height } action: { wordsHeight = $0 }
            }
            .frame(width: room.width)
        }
    }

    /// The hand in words, over two lines' room so nothing jumps as the
    /// sentences change length, and the count. VoiceOver reads both off the
    /// stand instead. Under them, smaller, the book the steps come from, which
    /// VoiceOver reads here.
    private func words(sentence: String, count: String?) -> some View {
        VStack(spacing: 6) {
            VStack(spacing: 2) {
                ZStack {
                    Text(verbatim: "\n").hidden()
                    Text(sentence)
                }
                .font(.subheadline)
                .multilineTextAlignment(.center)
                .fixedSize(horizontal: false, vertical: true)
                .frame(maxWidth: .infinity)
                // Its room kept when there is none, so nothing jumps.
                Text(count ?? BraidStepsStrings.count(0, of: 0))
                    .font(.footnote.monospacedDigit())
                    .foregroundStyle(.secondary)
                    .opacity(count == nil ? 0 : 1)
            }
            .accessibilityHidden(true)
            if let source {
                // One line where it fits; beside the stand, broken between its
                // parts rather than inside the title.
                ViewThatFits(in: .horizontal) {
                    sourceLine(BraidStepsStrings.source(source), source)
                    sourceLine(BraidStepsStrings.sourceInLines(source), source)
                }
                .frame(maxWidth: .infinity)
            }
        }
    }

    private func sourceLine(_ text: String, _ source: BraidSource) -> some View {
        Text(text)
            .font(.caption2)
            .foregroundStyle(.secondary)
            .multilineTextAlignment(.center)
            .fixedSize(horizontal: false, vertical: true)
            .accessibilityLabel(BraidStepsStrings.sourceAccessibilityLabel(source))
    }

    private var controls: some View {
        HStack(spacing: Self.spacing) {
            control(BraidStepsStrings.stepBack, systemImage: "backward.frame.fill") {
                playback.stepBack(at: .now)
            }
            if playback.isPlaying {
                control(BraidStepsStrings.pause, systemImage: "pause.fill") {
                    playback.pause(at: .now)
                }
            } else {
                control(BraidStepsStrings.play, systemImage: "play.fill") {
                    playback.play(at: .now)
                }
            }
            control(BraidStepsStrings.stepForward, systemImage: "forward.frame.fill") {
                playback.stepForward(at: .now)
            }
        }
    }

    private func control(_ title: String, systemImage: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Label(title, systemImage: systemImage)
                .labelStyle(.iconOnly)
                .frame(maxWidth: .infinity, minHeight: 44)
        }
        .buttonStyle(.bordered)
        .accessibilityLabel(title)
    }

    private func announce(_ sentence: String) {
        guard UIAccessibility.isVoiceOverRunning else { return }
        AccessibilityNotification.Announcement(sentence).post()
    }
}
