import CoreGraphics
import Foundation
import simd

/// A braid seen from the side, flat: the card's picture, **drawn from the same
/// surface as the solid** and facing the same way.
///
/// **No colours in it** — which thread shows at each place, and how lit it is — so
/// a change of colour paints the picture again without drawing it again.
struct BraidSilkPicture: Sendable {
    /// Pixels.
    let width: Int
    let height: Int
    /// The place in `BraidSilkSection.threads` of the thread each sample shows, by
    /// its number in section 0, or `nothing`.
    let threads: [UInt8]
    /// How lit each sample is, 0 to 255.
    let lights: [UInt8]

    static let nothing = UInt8.max
    /// Samples a pixel, each way: the silks are a few pixels thick and step
    /// without it.
    static let samples = 2
    /// How much of the picture's height the braid's widest takes.
    static let fill = 0.84

    var sampleWidth: Int { width * Self.samples }
    var sampleHeight: Int { height * Self.samples }

    /// `nil` when there is no room to draw in.
    init?(section: BraidSilkSection, mesh: BraidSilkMesh, width: Int, height: Int) {
        guard width > 0, height > 0 else { return nil }
        self.width = width
        self.height = height

        let layout = BraidSolidLayout(section: section)
        let samplesPerD = Double(height * Self.samples) * Self.fill / section.outline.widest
        var canvas = Canvas(width: width * Self.samples, height: height * Self.samples)
        let halfLength = Double(canvas.width) / 2 / samplesPerD
        let each = Int((halfLength / section.length).rounded(.up)) + 1
        let threadPlaces = Dictionary(
            uniqueKeysWithValues: section.threads.enumerated().map { ($0.element.number, $0.offset) }
        )

        for index in -each..<each {
            let origin = section.threadsOfSectionZero(inSection: index)
            canvas.draw(
                mesh,
                threads: section.threads.map { thread in
                    UInt8(origin[thread.number].flatMap { threadPlaces[$0] } ?? 0)
                },
                turn: Float(
                    (Double(layout.frontTurn) + Double(index) * section.turn)
                        .remainder(dividingBy: 2 * .pi)
                ),
                shift: Float(Double(index) * section.length),
                samplesPerD: Float(samplesPerD)
            )
        }
        threads = canvas.threads
        lights = canvas.lights
    }

    /// Samples already drawn, row by row from the top. `nil` when there are not as
    /// many as the size takes.
    init?(width: Int, height: Int, threads: [UInt8], lights: [UInt8]) {
        let count = width * height * Self.samples * Self.samples
        guard width > 0, height > 0, threads.count == count, lights.count == count else { return nil }
        self.width = width
        self.height = height
        self.threads = threads
        self.lights = lights
    }

    /// The middle of the picture, `width` pixels of it: what shows of the same
    /// braid, as large, where there is less room. `nil` when the picture is not
    /// that wide.
    func middle(ofWidth width: Int) -> BraidSilkPicture? {
        guard width > 0, width <= self.width else { return nil }
        if width == self.width { return self }
        let count = width * Self.samples
        // Whole samples, with two to a pixel, even where half a pixel is cut off.
        let first = (sampleWidth - count) / 2
        func middle(_ samples: [UInt8]) -> [UInt8] {
            var cut = [UInt8]()
            cut.reserveCapacity(count * sampleHeight)
            for row in 0..<sampleHeight {
                let start = row * sampleWidth + first
                cut.append(contentsOf: samples[start..<(start + count)])
            }
            return cut
        }
        return BraidSilkPicture(
            width: width, height: height, threads: middle(threads), lights: middle(lights)
        )
    }

    /// The picture painted: `colours` is sRGB, thread by thread in the order of
    /// `BraidSilkSection.threads`. Clear where there is no braid.
    func image(colours: [SIMD3<Float>]) -> CGImage? {
        let painted = colours.map { colour in
            (0...255).map { light in
                SIMD4<UInt16>(SIMD4<Float>(
                    ThreadColorRendering.lit(colour, by: Float(light) / 255), 1
                ) * 255, rounding: .toNearestOrAwayFromZero)
            }
        }
        let perPixel = UInt16(Self.samples * Self.samples)
        var pixels = [UInt8](repeating: 0, count: width * height * 4)
        for y in 0..<height {
            for x in 0..<width {
                var sum = SIMD4<UInt16>()
                for row in 0..<Self.samples {
                    for column in 0..<Self.samples {
                        let sample = (y * Self.samples + row) * sampleWidth
                            + x * Self.samples + column
                        let thread = Int(threads[sample])
                        guard thread < painted.count else { continue }
                        sum &+= painted[thread][Int(lights[sample])]
                    }
                }
                let mean = sum / perPixel
                let offset = (y * width + x) * 4
                for channel in 0..<4 { pixels[offset + channel] = UInt8(mean[channel]) }
            }
        }
        guard
            let space = CGColorSpace(name: CGColorSpace.sRGB),
            let provider = CGDataProvider(data: Data(pixels) as CFData)
        else { return nil }
        return CGImage(
            width: width, height: height, bitsPerComponent: 8, bitsPerPixel: 32,
            bytesPerRow: width * 4, space: space,
            bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.premultipliedLast.rawValue),
            provider: provider, decode: nil, shouldInterpolate: true, intent: .defaultIntent
        )
    }
}

/// The samples being drawn, and how near each is.
private struct Canvas {
    let width: Int
    let height: Int
    var threads: [UInt8]
    var lights: [UInt8]
    private var depths: [Float]

    /// The light from each side, and what there is everywhere. The solid's key and
    /// fill lights stand in these directions.
    private static let key = simd_normalize(SIMD3<Float>(0.5, 2.2, 3))
    private static let fill = simd_normalize(SIMD3<Float>(-1.5, -1, 2))
    private static let (keyLight, fillLight, everywhere): (Float, Float, Float) = (0.7, 0.22, 0.4)

    init(width: Int, height: Int) {
        self.width = width
        self.height = height
        threads = Array(repeating: BraidSilkPicture.nothing, count: width * height)
        lights = Array(repeating: 0, count: width * height)
        depths = Array(repeating: -.infinity, count: width * height)
    }

    /// One section, turned about the axis and moved along it. `x` to the right,
    /// `y` up, seen from `+z`.
    mutating func draw(
        _ mesh: BraidSilkMesh, threads threadNumbers: [UInt8],
        turn: Float, shift: Float, samplesPerD: Float
    ) {
        let (c, s) = (cos(turn), sin(turn))
        let middle = SIMD2(Float(width), Float(height)) / 2
        // Where each vertex falls, how near it is, and how lit.
        var corners = [SIMD4<Float>]()
        corners.reserveCapacity(mesh.positions.count)
        for index in mesh.positions.indices {
            let (p, n) = (mesh.positions[index], mesh.normals[index])
            let normal = SIMD3(n.x, c * n.y - s * n.z, s * n.y + c * n.z)
            let light = Self.everywhere
                + Self.keyLight * max(simd_dot(normal, Self.key), 0)
                + Self.fillLight * max(simd_dot(normal, Self.fill), 0)
            corners.append(SIMD4(
                middle.x + (p.x + shift) * samplesPerD,
                middle.y - (c * p.y - s * p.z) * samplesPerD,
                (s * p.y + c * p.z) * samplesPerD,
                min(light * mesh.openness[index], 1) * 255
            ))
        }
        mesh.indices.withUnsafeBufferPointer { indices in
            corners.withUnsafeBufferPointer { corners in
                for first in stride(from: 0, to: indices.count, by: 3) {
                    let a = Int(indices[first])
                    fill(
                        corners[a], corners[Int(indices[first + 1])], corners[Int(indices[first + 2])],
                        thread: threadNumbers[mesh.threadIndices[a]]
                    )
                }
            }
        }
    }

    private mutating func fill(
        _ a: SIMD4<Float>, _ b: SIMD4<Float>, _ c: SIMD4<Float>, thread: UInt8
    ) {
        // Seen from behind: the silk's own far side. The far half of the braid is
        // drawn, because it shows between the threads and along the edges.
        let area = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
        guard area < 0 else { return }
        let left = max(Int((min(a.x, b.x, c.x) - 0.5).rounded(.up)), 0)
        let right = min(Int((max(a.x, b.x, c.x) - 0.5).rounded(.down)), width - 1)
        let top = max(Int((min(a.y, b.y, c.y) - 0.5).rounded(.up)), 0)
        let bottom = min(Int((max(a.y, b.y, c.y) - 0.5).rounded(.down)), height - 1)
        guard left <= right, top <= bottom else { return }

        for row in top...bottom {
            let y = Float(row) + 0.5
            for column in left...right {
                let x = Float(column) + 0.5
                // How much of each corner there is here; none may be less than none.
                let ofA = ((b.x - x) * (c.y - y) - (b.y - y) * (c.x - x)) / area
                let ofB = ((c.x - x) * (a.y - y) - (c.y - y) * (a.x - x)) / area
                let ofC = 1 - ofA - ofB
                guard ofA >= 0, ofB >= 0, ofC >= 0 else { continue }
                let here = ofA * a + ofB * b + ofC * c
                let sample = row * width + column
                guard here.z > depths[sample] else { continue }
                depths[sample] = here.z
                threads[sample] = thread
                lights[sample] = UInt8(min(max(here.w, 0), 255))
            }
        }
    }
}
