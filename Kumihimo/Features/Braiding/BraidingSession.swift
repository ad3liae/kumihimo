import Foundation
import Observation

/// **One sitting at the stand** (Task 108): a project's braid, how far it has come, and
/// what the taps, the keys and the clock do to it. Every step taken or taken back is
/// handed to `keep` at once, so that nothing is lost by leaving.
@MainActor
@Observable
final class BraidingSession: Identifiable {
    let stage: BraidStepStage
    let colours: [Int: ThreadColorID]
    /// The book the steps come from.
    let source: BraidSource?
    /// Everything the round says, so that the words can be sized for the longest.
    let sentences: [String]

    private(set) var playback: BraidingPlayback
    private let steps: BraidingSteps
    private let keep: (BraidingProgress) -> Void

    /// `nil` for a braid whose steps cannot be worked out.
    init?(
        recipe: BraidRecipe, assignments: [ThreadAssignment], progress: BraidingProgress,
        keep: @escaping (BraidingProgress) -> Void
    ) {
        guard let stand = BraidMethodCatalog.stand(for: recipe),
              let stage = BraidStepStage(recipe: recipe, stand: stand, fastForwards: false) else { return nil }
        self.stage = stage
        steps = BraidingSteps(stage: stage)
        colours = Dictionary(
            assignments.map { ($0.position, $0.colorID) }, uniquingKeysWith: { first, _ in first }
        )
        source = recipe.source
        sentences = Array(Set((0..<stage.stepCount).map { stage.stations(ofStep: $0).sentence })).sorted()
        playback = BraidingPlayback(durations: stage.durations, step: steps.step(at: progress))
        self.keep = keep
    }

    var progress: BraidingProgress { steps.progress(atStep: playback.step) }

    /// The dan a step belongs to, from 1. **A hand-over's is the dan before it**: the book
    /// does not count it as one (Task 113 追補1).
    func dan(ofStep step: Int) -> Int { steps.progress(atStep: step).dans + 1 }

    /// Whether a step is the first of its dan: a hand, or a setting (Task 142: 八つ瀬組).
    func beginsADan(atStep step: Int) -> Bool { steps.progress(atStep: step).hands == 0 }

    /// 「12 段目」, or 「持ち替え」 for a hand-over's steps.
    func heading(ofStep step: Int) -> String {
        BraidingStrings.heading(dan: dan(ofStep: step), handOver: stage.stations(ofStep: step).handOver)
    }

    /// The step whose dan and hand are shown. **The dan goes down once the setting at its end
    /// is undone**: until then it is the one come back from.
    func stepCounted(at position: BraidStepPlayback.Position) -> Int {
        position.isGoingBack && stage.stations(ofStep: position.hand).isSetting ? position.hand + 1 : position.hand
    }

    /// **Where the stand stands at a time**: the step drawn and the time into it.
    func position(at date: Date, reduceMotion: Bool) -> BraidStepPlayback.Position {
        playback.position(at: date).shown(reduceMotion: reduceMotion)
    }

    /// **The stand as it is drawn there** (Task 115): the same picture, numbers and all,
    /// whether the braid was gone on with to here or opened again here.
    func picture(at position: BraidStepPlayback.Position, reduceMotion: Bool) -> BraidStepStage.Picture {
        stage.picture(atStep: position.hand, time: position.time, reduceMotion: reduceMotion)
    }

    func tap() { change { $0.tap(at: .now) } }
    func forward() { change { $0.forward(at: .now) } }
    func back() { change { $0.back(at: .now) } }
    /// Called when the clock has been waited for, and so at no less than its time.
    func stepIfDue() { change { $0.stepIfDue(at: max(.now, $0.due ?? .now)) } }
    func startAgain() { change { $0.startAgain() } }
    func choose(_ pace: BraidingPace) { change { $0.choose(pace, at: .now) } }
    func open(at pace: BraidingPace) { change { $0.open(at: pace) } }
    func pause() { change { $0.pause() } }
    func settle() { change { $0.settle(at: .now) } }

    private func change(_ act: (inout BraidingPlayback) -> Void) {
        let before = playback.step
        act(&playback)
        if playback.step != before { keep(progress) }
    }
}
