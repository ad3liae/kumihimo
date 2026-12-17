import CryptoKit
import Foundation
import simd

/// Reads a section the research wrote out (`Scripts/task097/FORMAT.md`, version 1):
/// a header, `<id>.json`, and its points, `<id>.f32` — little-endian float32,
/// x y z.
///
/// **What does not match its header is refused**, with the reason, rather than
/// drawn as whatever it happens to be.
enum BraidSilkSectionFile {
    enum ReadError: Error, Equatable {
        case missingFile(String)
        case unknownFormat(String, version: Int)
        /// The points are not the ones the header was written with.
        case pointsDoNotMatchHeader
        /// The header does not hold together: a silk of no thread, a thread or a
        /// silk that goes on as none.
        case inconsistentHeader(String)
    }

    static let format = "kumihimo-section"
    static let formatVersion = 1

    /// The section a recipe's id names, out of the app's resources.
    static func read(id: String, from bundle: Bundle) throws -> BraidSilkSection {
        let header = try data(named: id, extension: "json", in: bundle)
        let points = try data(named: id, extension: "f32", in: bundle)
        return try section(header: header, points: points)
    }

    private static func data(
        named name: String, extension fileExtension: String, in bundle: Bundle
    ) throws -> Data {
        guard let url = bundle.url(forResource: name, withExtension: fileExtension) else {
            throw ReadError.missingFile("\(name).\(fileExtension)")
        }
        return try Data(contentsOf: url)
    }

    static func section(header headerData: Data, points pointData: Data) throws -> BraidSilkSection {
        let decoder = JSONDecoder()
        // The format first: another version may not even have the other fields.
        let kind = try decoder.decode(Kind.self, from: headerData)
        guard kind.format == format, kind.formatVersion == formatVersion else {
            throw ReadError.unknownFormat(kind.format, version: kind.formatVersion)
        }
        let header = try decoder.decode(Header.self, from: headerData)

        guard
            pointData.count == header.points.bytes,
            pointData.count == header.points.count * bytesPerPoint,
            SHA256.hash(data: pointData).map({ String(format: "%02x", $0) }).joined()
                == header.points.sha256
        else { throw ReadError.pointsDoNotMatchHeader }

        return BraidSilkSection(
            id: header.id,
            length: header.section.length,
            turn: header.section.turn,
            threadsHomeAfter: header.section.yarnsHomeAfter,
            silkDiameter: header.silkDiameter,
            threads: try threads(of: header),
            silks: try silks(of: header, points: coordinates(in: pointData)),
            outline: BraidSilkSection.Outline(
                widest: header.outline.widest,
                widestAngle: header.outline.widestAngle,
                narrowest: header.outline.narrowest,
                narrowestAngle: header.outline.narrowestAngle
            ),
            front: header.front
        )
    }

    private static func threads(of header: Header) throws -> [BraidSilkSection.Thread] {
        let numbers = header.yarns.map(\.number)
        guard
            !numbers.isEmpty,
            Set(numbers).count == numbers.count,
            Set(header.yarns.map(\.next)) == Set(numbers),
            header.section.yarnsHomeAfter > 0
        else { throw ReadError.inconsistentHeader("yarns") }
        return header.yarns.map {
            BraidSilkSection.Thread(number: $0.number, silkCount: $0.silks, next: $0.next)
        }
    }

    private static func silks(
        of header: Header, points: [SIMD3<Float>]
    ) throws -> [BraidSilkSection.Silk] {
        let table = header.silks
        let count = table.yarn.count
        guard
            table.next.count == count,
            table.firstPoint.count == count,
            table.pointCount.count == count,
            Set(table.next) == Set(0..<count)
        else { throw ReadError.inconsistentHeader("silks") }

        let silks = try (0..<count).map { index in
            let first = table.firstPoint[index]
            let end = first + table.pointCount[index]
            // Two points at the least: the ring at each end needs the next one in.
            guard first >= 0, table.pointCount[index] >= 2, end <= points.count else {
                throw ReadError.inconsistentHeader("silk \(index)")
            }
            return BraidSilkSection.Silk(
                thread: table.yarn[index], next: table.next[index],
                points: Array(points[first..<end])
            )
        }
        for yarn in header.yarns {
            guard silks.filter({ $0.thread == yarn.number }).count == yarn.silks else {
                throw ReadError.inconsistentHeader("yarn \(yarn.number)")
            }
        }
        guard silks.allSatisfy({ silk in
            header.yarns.first { $0.number == silk.thread }?.next == silks[silk.next].thread
        }) else { throw ReadError.inconsistentHeader("next") }
        return silks
    }

    private static let bytesPerPoint = 3 * MemoryLayout<Float>.size

    private static func coordinates(in data: Data) -> [SIMD3<Float>] {
        data.withUnsafeBytes { raw in
            (0..<data.count / bytesPerPoint).map { index in
                func value(_ axis: Int) -> Float {
                    let offset = index * bytesPerPoint + axis * MemoryLayout<Float>.size
                    let bits = raw.loadUnaligned(fromByteOffset: offset, as: UInt32.self)
                    return Float(bitPattern: UInt32(littleEndian: bits))
                }
                return SIMD3(value(0), value(1), value(2))
            }
        }
    }

    // MARK: - The header as it is written

    private struct Kind: Decodable {
        let format: String
        let formatVersion: Int
    }

    /// The fields the app draws from. The rest — sources, how it was solved, the
    /// checking colouring — stay in the file for whoever reads it.
    private struct Header: Decodable {
        struct Section: Decodable {
            let length: Double
            let turn: Double
            let yarnsHomeAfter: Int
        }

        struct Yarn: Decodable {
            let number: Int
            let silks: Int
            let next: Int
        }

        struct Silks: Decodable {
            let yarn: [Int]
            let next: [Int]
            let firstPoint: [Int]
            let pointCount: [Int]
        }

        struct Points: Decodable {
            let count: Int
            let bytes: Int
            let sha256: String
        }

        struct Outline: Decodable {
            let widest: Double
            let widestAngle: Double
            let narrowest: Double
            let narrowestAngle: Double
        }

        let id: String
        let section: Section
        let silkDiameter: Double
        let yarns: [Yarn]
        let silks: Silks
        let points: Points
        let outline: Outline
        /// Optional (Task 113 追補1).
        let front: Double?
    }
}
