import SwiftUI
import UIKit

/// **The hand in words, to be read from beside the stand** (Task 108): the dan, the hand
/// of it, the sentence, and small under them the book.
///
/// **As large as the room takes the longest sentence of the braid**, and so the same size
/// from hand to hand: sized for each, the words would jump as they go.
struct BraidingWords: View {
    /// 「12 段目」, or 「持ち替え」 (`BraidingStrings.heading`).
    let heading: String
    let count: String
    let sentence: String
    let source: BraidSource?
    /// The sentence's text size, from `size(of:in:)`.
    let size: CGFloat

    var body: some View {
        VStack(spacing: size * Self.gap) {
            HStack(alignment: .firstTextBaseline, spacing: size * 0.6) {
                Text(heading)
                    .font(.system(size: size, weight: .bold).monospacedDigit())
                Text(count)
                    .font(.system(size: size * Self.countShare, weight: .medium).monospacedDigit())
                    .foregroundStyle(.secondary)
            }
            .lineLimit(1)
            .minimumScaleFactor(0.5)
            Text(Self.lines(of: sentence).joined(separator: "\n"))
                .font(.system(size: size, weight: .semibold))
                .multilineTextAlignment(.center)
                .minimumScaleFactor(0.5)
            if let source {
                Text(BraidStepsStrings.source(source))
                    .font(.system(size: Self.sourceSize))
                    .foregroundStyle(.secondary)
                    .lineLimit(1)
                    .minimumScaleFactor(0.5)
            }
        }
        .frame(maxWidth: .infinity)
    }

    private static let gap: CGFloat = 0.35
    private static let countShare: CGFloat = 0.75
    private static let sourceSize: CGFloat = 12
    private static let smallest = 15

    /// **The sentence broken where it is said**: after each 「、」, and before its
    /// 「（左手・右手）」. Large letters leave few to a line, and broken anywhere they split
    /// 「左回り」 in two.
    static func lines(of sentence: String) -> [String] {
        var lines = [""]
        var isAside = false
        for character in sentence {
            if character == "（", !isAside {
                isAside = true
                if lines.last != "" { lines.append("") }
            }
            lines[lines.count - 1].append(character)
            if character == "）" { isAside = false }
            if character == "、", !isAside { lines.append("") }
        }
        return lines.filter { !$0.isEmpty }
    }

    /// **The largest text size at which every sentence, with the rest, stays inside the
    /// room**, and at which no line runs over by only a letter or two, if there is one.
    /// `largest` is where to stop however much room there is.
    static func size(of sentences: [String], in room: CGSize, largest: CGFloat) -> CGFloat {
        let sizes = stride(from: Int(largest), through: smallest, by: -1).map { CGFloat($0) }
        let sentences = sentences.map(lines)
        var fits: CGFloat?
        for size in sizes {
            let font = UIFont.systemFont(ofSize: size, weight: .semibold)
            let line = ceil(font.lineHeight)
            let source = ceil(UIFont.systemFont(ofSize: sourceSize).lineHeight)
            var lineCount: CGFloat = 0
            var leavesALetter = false
            for sentence in sentences {
                var count: CGFloat = 0
                for text in sentence {
                    let width = (text as NSString).size(withAttributes: [.font: font]).width
                    // A line gives up as much as a letter at its end to keep 「、」 off the next.
                    let rows = width <= room.width ? 1 : ceil(width / max(1, room.width - size))
                    leavesALetter = leavesALetter || (rows > 1 && width - (rows - 1) * room.width < 2.5 * size)
                    count += rows
                }
                lineCount = max(lineCount, count)
            }
            // The dan and the count on one line: 「100 段目　4 / 4 手目」.
            guard size * 7.5 <= room.width,
                  (lineCount + 1) * line + 2 * size * gap + source <= room.height else { continue }
            if !leavesALetter { return size }
            fits = fits ?? size
        }
        return fits ?? CGFloat(smallest)
    }
}
