import CryptoKit
import Foundation

/// A braid's picture, **drawn before the app is built and carried in it** (Task
/// 107): the cards only paint it, and none has to be drawn on the device.
///
/// The app's braids are the ones it carries, so there is nothing to draw that could
/// not be drawn beforehand. `Scripts/task107/draw_pictures.sh` draws them, with this
/// very code, and has to be run again when a section or the drawing changes.
///
/// A file is four bytes, the length of the header; the header, as JSON; and the
/// samples, LZFSE: every thread, then every light less the light to its left, which
/// packs smaller than the lights themselves.
enum BraidSilkPictureFile {
    enum ReadError: Error, Equatable {
        case missingFile(String)
        case unknownFormat(String, version: Int)
        /// Cut short, or not the samples the header was written with.
        case samplesDoNotMatchHeader
    }

    static let format = "kumihimo-picture"
    static let formatVersion = 1
    static let fileExtension = "picture"

    /// How tall the cards draw a braid, points. **One height for the braids to start
    /// from and the braids to compare**, so that the same pictures do for both.
    static let cardHeight = 112
    static let displayScales = [2, 3]
    /// Pixels. What the widest card takes: 580 points of an iPad's two pixels, 386
    /// of an iPhone's three. A wider one is drawn on the device.
    static let width = 1_160

    static var heights: [Int] { displayScales.map { $0 * cardHeight } }

    struct Header: Codable, Equatable {
        let format: String
        let formatVersion: Int
        /// The recipe's id.
        let id: String
        /// What the section's own files were when it was drawn (`sectionHash`).
        let section: String
        /// Pixels, and samples a pixel each way.
        let width: Int
        let height: Int
        let samples: Int
    }

    static func name(id: String, height: Int) -> String { "\(id)-\(height)" }

    /// The two files of a section in one hash: SHA-256 of the header, then the points.
    static func sectionHash(header: Data, points: Data) -> String {
        var hash = SHA256()
        hash.update(data: header)
        hash.update(data: points)
        return hash.finalize().map { String(format: "%02x", $0) }.joined()
    }

    // MARK: - Reading

    static func read(id: String, height: Int, from bundle: Bundle) throws -> BraidSilkPicture {
        try picture(from: data(id: id, height: height, from: bundle))
    }

    static func data(id: String, height: Int, from bundle: Bundle) throws -> Data {
        let name = name(id: id, height: height)
        guard let url = bundle.url(forResource: name, withExtension: fileExtension) else {
            throw ReadError.missingFile("\(name).\(fileExtension)")
        }
        return try Data(contentsOf: url)
    }

    static func header(of data: Data) throws -> Header { try parts(of: data).header }

    static func picture(from data: Data) throws -> BraidSilkPicture {
        let (header, packed) = try parts(of: data)
        guard
            header.samples == BraidSilkPicture.samples,
            let samples = try? (packed as NSData).decompressed(using: .lzfse) as Data,
            samples.count.isMultiple(of: 2),
            let picture = BraidSilkPicture(
                width: header.width, height: header.height,
                threads: [UInt8](samples.prefix(samples.count / 2)),
                lights: summed(samples.suffix(samples.count / 2), across: header.width * header.samples)
            )
        else { throw ReadError.samplesDoNotMatchHeader }
        return picture
    }

    private static func parts(of data: Data) throws -> (header: Header, samples: Data) {
        // Counted from 0, whatever the data was cut from.
        let data = Data(data)
        guard data.count > headerStart else { throw ReadError.samplesDoNotMatchHeader }
        let length = data.prefix(headerStart).reversed().reduce(0) { $0 << 8 | Int($1) }
        guard data.count > headerStart + length else { throw ReadError.samplesDoNotMatchHeader }
        let header = try JSONDecoder().decode(
            Header.self, from: data[headerStart..<(headerStart + length)]
        )
        guard header.format == format, header.formatVersion == formatVersion else {
            throw ReadError.unknownFormat(header.format, version: header.formatVersion)
        }
        return (header, data.suffix(from: headerStart + length))
    }

    // MARK: - Writing

    static func data(of picture: BraidSilkPicture, id: String, sectionHash: String) throws -> Data {
        let encoder = JSONEncoder()
        encoder.outputFormatting = .sortedKeys
        let header = try encoder.encode(Header(
            format: format, formatVersion: formatVersion, id: id, section: sectionHash,
            width: picture.width, height: picture.height, samples: BraidSilkPicture.samples
        ))
        let samples = Data(picture.threads + differences(picture.lights, across: picture.sampleWidth))
        var data = Data((0..<headerStart).map { UInt8(truncatingIfNeeded: header.count >> (8 * $0)) })
        data.append(header)
        data.append(try (samples as NSData).compressed(using: .lzfse) as Data)
        return data
    }

    /// The header's length, little-endian, stands before it.
    private static let headerStart = 4

    private static func differences(_ lights: [UInt8], across width: Int) -> [UInt8] {
        lights.indices.map { index in
            index.isMultiple(of: width) ? lights[index] : lights[index] &- lights[index - 1]
        }
    }

    private static func summed(_ differences: Data, across width: Int) -> [UInt8] {
        guard width > 0 else { return [] }
        var lights = [UInt8](differences)
        lights.withUnsafeMutableBufferPointer { lights in
            for start in stride(from: 0, to: lights.count, by: width) {
                var light: UInt8 = 0
                for index in start..<min(start + width, lights.count) {
                    light = light &+ lights[index]
                    lights[index] = light
                }
            }
        }
        return lights
    }
}
