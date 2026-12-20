import Foundation

/// One colour of a project and the places on the stand it is set out on: **how many
/// threads of which colour to have ready** (Task 119).
struct ThreadColorUse: Identifiable, Equatable, Sendable {
    let color: ThreadColor
    /// From the lowest.
    let places: [Int]

    var id: ThreadColorID { color.id }

    /// The places with those that follow one another taken together: 5, 6, 7 and 8 as
    /// 5...8. **Three at the least**: two are as short written one by one, and 「5〜6」
    /// can be read as "five or six".
    var runs: [ClosedRange<Int>] {
        var runs = [ClosedRange<Int>]()
        for place in places {
            if let last = runs.last, last.upperBound + 1 == place {
                runs[runs.count - 1] = last.lowerBound...place
            } else {
                runs.append(place...place)
            }
        }
        return runs.flatMap { $0.count == 2 ? [$0.lowerBound...$0.lowerBound, $0.upperBound...$0.upperBound] : [$0] }
    }

    /// The colours of a stand, **the one of most threads first, and of as many the one met
    /// first going round from place 1**. Not by the colour number: a colour tried in place
    /// of another at the same places then keeps its row, and the numbers have no order on
    /// the stand or in the list of colours either.
    ///
    /// A colour is the one it is drawn in: a former ID is the colour it became.
    static func uses(in assignments: [ThreadAssignment]) -> [ThreadColorUse] {
        Dictionary(grouping: assignments) { ThreadColorCatalog.currentID(for: $0.colorID) }
        .map { id, its in
            ThreadColorUse(
                color: ThreadColorCatalog.color(for: id) ?? ThreadColorCatalog.defaultColor,
                places: its.map(\.position).sorted()
            )
        }
        .sorted {
            $0.places.count != $1.places.count
                ? $0.places.count > $1.places.count
                : $0.places.lexicographicallyPrecedes($1.places)
        }
    }
}
