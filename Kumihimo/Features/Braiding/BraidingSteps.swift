/// **The steps of a braid's animation counted in dans** (Task 108). The animation counts
/// its steps on and on from 0 (`BraidStepStage`); a dan is the hands 「3 / 4 手目」 counts,
/// and the setting back after them where there is one.
///
/// A fast-forward counts with the dan it repeats. **No braid of the app has one now.**
struct BraidingSteps: Equatable {
    /// The step each dan of a round begins at; the first is 0.
    private let danStarts: [Int]
    private let stepsInARound: Int

    init(stage: BraidStepStage) {
        self.init(
            danStarts: (0..<stage.stepCount).filter {
                let stations = stage.stations(ofStep: $0)
                return stations.hand == 0 && !stations.isSetting && !stations.isFastForward
            },
            stepsInARound: stage.stepCount
        )
    }

    init(danStarts: [Int], stepsInARound: Int) {
        self.danStarts = danStarts.first == 0 ? danStarts : [0] + danStarts
        self.stepsInARound = max(1, stepsInARound)
    }

    /// How far the braid is when the steps before this one are done.
    func progress(atStep step: Int) -> BraidingProgress {
        let step = max(0, step)
        let within = step % stepsInARound
        let dan = danStarts.lastIndex { $0 <= within } ?? 0
        return BraidingProgress(
            dans: step / stepsInARound * danStarts.count + dan, hands: within - danStarts[dan]
        )
    }

    /// The step to go on from. **Hands a dan does not have go no further than its last
    /// step**, should its table have changed since they were saved.
    func step(at progress: BraidingProgress) -> Int {
        let dan = progress.dans % danStarts.count
        let end = dan + 1 < danStarts.count ? danStarts[dan + 1] : stepsInARound
        return progress.dans / danStarts.count * stepsInARound
            + min(danStarts[dan] + progress.hands, end - 1)
    }
}
