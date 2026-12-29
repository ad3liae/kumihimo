// Task 137 追補2: 画面の録画から、紐が一度にそろって出たか、一部だけ先に出たコマがあるかを読む（appears.sh が使う）。
//   appears <録画.mov>
// 最後のコマで紐のある行（地と違う色が横いっぱいに続く行）を選び、その色のある画素の何割が最後のコマと同じ色かを、
// 1コマずつ数える。塊が1つずつ見えたなら、2% と 98% の間のコマができる。
// 録画は変わったコマだけを持つ。
import AVFoundation
import Foundation

let asset = AVURLAsset(url: URL(fileURLWithPath: CommandLine.arguments[1]))
let done = DispatchSemaphore(value: 0)
struct Frame { let time: Double; let pixels: [UInt8]; let columns: Int }

func read(_ buffer: CVPixelBuffer, at time: Double) -> Frame {
    CVPixelBufferLockBaseAddress(buffer, .readOnly)
    defer { CVPixelBufferUnlockBaseAddress(buffer, .readOnly) }
    let (width, height) = (CVPixelBufferGetWidth(buffer), CVPixelBufferGetHeight(buffer))
    let row = CVPixelBufferGetBytesPerRow(buffer)
    let base = CVPixelBufferGetBaseAddress(buffer)!.assumingMemoryBound(to: UInt8.self)
    var pixels = [UInt8]()
    for y in stride(from: height / 10, to: height * 6 / 10, by: 8) {
        for x in stride(from: 4, to: width, by: 8) {
            for channel in 0..<3 { pixels.append(base[y * row + x * 4 + channel]) }
        }
    }
    return Frame(time: time, pixels: pixels, columns: (width - 4 + 7) / 8)
}

Task {
    defer { done.signal() }
    guard let track = try? await asset.loadTracks(withMediaType: .video).first,
          let reader = try? AVAssetReader(asset: asset) else { print("読めない"); return }
    let output = AVAssetReaderTrackOutput(
        track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA]
    )
    reader.add(output)
    reader.startReading()
    var frames = [Frame]()
    while let sample = output.copyNextSampleBuffer() {
        guard let image = CMSampleBufferGetImageBuffer(sample) else { continue }
        frames.append(read(image, at: CMSampleBufferGetPresentationTimeStamp(sample).seconds))
    }
    guard let last = frames.last?.pixels, let columns = frames.last?.columns else { print("コマが無い"); return }
    let inked = stride(from: 0, to: last.count, by: columns * 3).flatMap { row in
        let here = stride(from: row, to: min(row + columns * 3, last.count), by: 3).filter {
            let p = last[$0..<($0 + 3)]
            return Int(p.max()!) - Int(p.min()!) > 18 || p.max()! < 215
        }
        return here.count * 10 > columns * 9 ? here : []
    }
    guard inked.count > 200 else { print("紐が出ていない"); return }
    let shares = frames.map { frame in
        Double(inked.filter { place in
            (0..<3).allSatisfy { abs(Int(frame.pixels[place + $0]) - Int(last[place + $0])) <= 24 }
        }.count) / Double(inked.count)
    }
    guard let first = shares.firstIndex(where: { $0 > 0.98 }) else { print("そろわない"); return }
    // 紐が何割か見えているコマ。起動の動きの色と紛れないよう、出る前の 1 秒だけを見る。
    let second = (0..<first).filter { frames[first].time - frames[$0].time < 1 }
    let part = second.filter { shares[$0] > 0.02 }
    if CommandLine.arguments.contains("all") {
        print(second.map { String(format: "%.2f 秒 %.1f%%", frames[$0].time, shares[$0] * 100) }.joined(separator: "、"))
    }
    let before = shares[max(0, first - 4)..<first].map { String(format: "%.0f%%", $0 * 100) }.joined(separator: " ")
    print(String(format: "そろって出たコマ %.2f 秒。その前の 4 コマ: ", frames[first].time) + before
        + "。前の 1 秒の \(second.count) コマのうち、一部だけのコマ \(part.count)")
}
done.wait()
