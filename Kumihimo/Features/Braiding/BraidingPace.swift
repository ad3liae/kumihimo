/// **What moves the braiding on a hand** (Task 108): a tap, or the clock every so many
/// seconds. Kept between braids, so it has a raw value: the seconds, 0 for taps.
struct BraidingPace: RawRepresentable, Hashable, Sendable {
    let rawValue: Int

    static let byTaps = BraidingPace(seconds: 0)
    static let automatic = [2, 3, 4, 5, 6, 8].map(BraidingPace.init(seconds:))
    static let all = [byTaps] + automatic

    /// Nothing for a pace there is not.
    init?(rawValue: Int) {
        guard let pace = Self.all.first(where: { $0.rawValue == rawValue }) else { return nil }
        self = pace
    }

    private init(seconds: Int) { rawValue = seconds }

    /// How long a hand is given, or `nil` when taps move it on.
    var seconds: Double? { rawValue > 0 ? Double(rawValue) : nil }
}
