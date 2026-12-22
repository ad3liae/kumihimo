// Task 104: 画面の録画から「アプリの画面が出てから、紐の絵が出るまで」を読む（weigh.sh が使う）。
//   opened <録画.mov> [色のある割合の線、既定 0.9]
// 生成りのような淡い糸は地と見分けられない。そういう配色では線を下げ、比べる組みも同じ線で読み直す（Task 124: 0.7）。
// 紐は地と違う画素が横いっぱいに続く行の帯。画面の幅の 9 割以上に色のある行が、紐の高さ（画面の幅の 5% 以上）だけ続いたら「出た」。
// 録画は変わったコマだけを持つので、時刻はコマの時刻のまま使う。アプリの画面が出た時は、最後に起動画面へ切り替わり始めたコマ。
import AVFoundation
import Foundation

let asset = AVURLAsset(url: URL(fileURLWithPath: CommandLine.arguments[1]))
let share = CommandLine.arguments.count > 2 ? Double(CommandLine.arguments[2]) ?? 0.9 : 0.9
let done = DispatchSemaphore(value: 0)

struct Frame { let time: Double; let braid: Bool; let picture: [UInt8] }

func read(_ buffer: CVPixelBuffer, at time: Double) -> Frame {
    CVPixelBufferLockBaseAddress(buffer, .readOnly)
    defer { CVPixelBufferUnlockBaseAddress(buffer, .readOnly) }
    let width = CVPixelBufferGetWidth(buffer), height = CVPixelBufferGetHeight(buffer)
    let row = CVPixelBufferGetBytesPerRow(buffer)
    let base = CVPixelBufferGetBaseAddress(buffer)!.assumingMemoryBound(to: UInt8.self)
    var run = 0, longest = 0
    var picture = [UInt8]()
    for y in stride(from: 0, to: height, by: 2) {
        var inked = 0, counted = 0
        for x in stride(from: Int(Double(width) * 0.08), to: Int(Double(width) * 0.92), by: 6) {
            let p = base + y * row + x * 4
            let (b, g, r) = (Int(p[0]), Int(p[1]), Int(p[2]))
            counted += 1
            // 地は白か薄い灰。紐の色はどれもそれより暗いか、色がある。
            if max(r, g, b) - min(r, g, b) > 18 || max(r, g, b) < 215 { inked += 1 }
            if y % 40 == 0, x % 36 < 6 { picture.append(p[1]) }
        }
        run = Double(inked) > share * Double(counted) ? run + 2 : 0
        longest = max(longest, run)
    }
    return Frame(time: time, braid: Double(longest) > 0.05 * Double(width), picture: picture)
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
    guard let first = frames.first else { print("コマが無い"); return }
    // ホーム画面から変わり始めたコマ。
    let began = frames.first { frame in
        zip(frame.picture, first.picture).reduce(0) { $0 + abs(Int($1.0) - Int($1.1)) } > 2 * first.picture.count
    }
    // 紐が出て、そのまま最後まで出ているコマ。
    let lastWithout = frames.lastIndex { !$0.braid } ?? -1
    guard let began, lastWithout + 1 < frames.count else { print("紐が出ていない（コマ \(frames.count)）"); return }
    print(String(format: "起動が画面に出てから紐が出るまで %.2f 秒（コマ %d）", frames[lastWithout + 1].time - began.time, frames.count))
}
done.wait()
