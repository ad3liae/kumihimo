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
    /// 「3 / 4 手目」; `nil` while the threads are lined up, and the heading stands alone.
    let count: String?
    let sentence: String
    let source: BraidSource?
    /// The sentence's text size, from `size(of:in:)`.
    let size: CGFloat

    var body: some View {
        VStack(spacing: size * Self.gap) {
            let separator = BraidingStrings.separator
            HStack(alignment: .firstTextBaseline, spacing: size * (separator.isEmpty ? 0.6 : 0.25)) {
                Text(heading)
                    .font(.system(size: size, weight: .bold).monospacedDigit())
                if let count {
                    if !separator.isEmpty {
                        Text(separator)
                            .font(.system(size: size, weight: .bold))
                            .foregroundStyle(.secondary)
                    }
                    Text(count)
                        .font(.system(size: size * Self.countShare, weight: .medium).monospacedDigit())
                        .foregroundStyle(.secondary)
                }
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
    /// What the words are not made smaller than for the look of their rows (Task 108's 22).
    private static let readable: CGFloat = 22

    /// **The sentence broken where it is said**: after each 「、」, and before its
    /// 「（左手・右手）」. Large letters leave few to a line, and broken anywhere they split
    /// 「左回り」 in two. **English keeps its words whole by itself** (Task 118), so it is
    /// broken only after the part of the braid it names, "S spiral (work these 4 moves 6
    /// times):", and before the "(left hand, right hand)" it ends with.
    static func lines(of sentence: String) -> [String] {
        guard !breaksAtSpaces(sentence) else {
            var lines = sentence.replacingOccurrences(of: ": ", with: ":\n").components(separatedBy: "\n")
            if let last = lines.last, last.hasSuffix(")"), let aside = last.range(of: " (", options: .backwards) {
                lines[lines.count - 1] = String(last[..<aside.lowerBound])
                lines.append("(" + last[aside.upperBound...])
            }
            return lines
        }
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

    /// Whether a line is broken only at its spaces, as English is: not if it has a letter
    /// of Japanese, which breaks anywhere.
    private static func breaksAtSpaces(_ text: String) -> Bool {
        !text.unicodeScalars.contains { $0.value >= 0x3000 }
    }

    /// **How many rows a line takes, and how wide the last of them is**, at a size and in a
    /// width. Japanese breaks between any two letters, and a row gives up as much as one at
    /// its end to keep 「、」 off the next. **English breaks only at its spaces** (Task 118):
    /// its words are laid in one after another, and `nil` says one of them is wider than
    /// the room.
    private static func rows(of line: String, font: UIFont, in room: CGFloat) -> (count: CGFloat, last: CGFloat)? {
        func width(_ text: String) -> CGFloat { (text as NSString).size(withAttributes: [.font: font]).width }
        guard breaksAtSpaces(line) else {
            let whole = width(line)
            let count = whole <= room ? 1 : ceil(whole / max(1, room - font.pointSize))
            return (count, whole - (count - 1) * room)
        }
        var count: CGFloat = 1
        var row = ""
        for word in line.split(separator: " ") {
            guard width(String(word)) <= room else { return nil }
            let longer = row.isEmpty ? String(word) : row + " " + word
            if width(longer) <= room {
                row = longer
            } else {
                count += 1
                row = String(word)
            }
        }
        return (count, width(row))
    }

    /// **The largest text size at which every sentence, with the rest, stays inside the
    /// room**, and at which no line runs over by only a letter or two, if there is one that
    /// is still large enough to read: 十二平唐組's lines, longer than the others', would
    /// be made 20 on an iPhone for the sake of it (Task 127).
    /// `largest` is where to stop however much room there is.
    static func size(of sentences: [String], in room: CGSize, largest: CGFloat) -> CGFloat {
        let sizes = stride(from: Int(largest), through: smallest, by: -1).map { CGFloat($0) }
        let sentences = sentences.map(lines)
        var fits: CGFloat?
        for size in sizes {
            if size < readable, let fits { return fits }
            let font = UIFont.systemFont(ofSize: size, weight: .semibold)
            let line = ceil(font.lineHeight)
            let source = ceil(UIFont.systemFont(ofSize: sourceSize).lineHeight)
            var lineCount: CGFloat = 0
            var leavesALetter = false
            var splitsNoWord = true
            for sentence in sentences {
                var count: CGFloat = 0
                for text in sentence {
                    guard let rows = Self.rows(of: text, font: font, in: room.width) else {
                        splitsNoWord = false
                        break
                    }
                    leavesALetter = leavesALetter || (rows.count > 1 && rows.last < 2.5 * size)
                    count += rows.count
                }
                lineCount = max(lineCount, count)
            }
            // The dan and the count on one line: 「100 段目　4 / 4 手目」.
            guard splitsNoWord, size * 7.5 <= room.width,
                  (lineCount + 1) * line + 2 * size * gap + source <= room.height else { continue }
            if !leavesALetter { return size }
            fits = fits ?? size
        }
        return fits ?? CGFloat(smallest)
    }
}
