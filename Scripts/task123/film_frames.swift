// Task 123 追補1: 画面の録画（`simctl io … recordVideo`）から、決まった時刻ごとのコマを PNG に書き出す。
//   swift Scripts/task123/film_frames.swift <録画.mov> <書き出す場所> <はじめの秒> <終わりの秒> <刻みの秒>
// コマは v000.png から順に番号を付ける。録画は機体の向きのまま（iPad の横の画面は、横に倒れたコマになる）。
import AppKit
import AVFoundation

let arguments = CommandLine.arguments
guard arguments.count == 6, let from = Double(arguments[3]), let to = Double(arguments[4]), let step = Double(arguments[5]), step > 0
else {
    print("swift film_frames.swift <録画.mov> <書き出す場所> <はじめの秒> <終わりの秒> <刻みの秒>")
    exit(1)
}
let asset = AVURLAsset(url: URL(fileURLWithPath: arguments[1]))
let generator = AVAssetImageGenerator(asset: asset)
generator.requestedTimeToleranceBefore = .zero
generator.requestedTimeToleranceAfter = .zero
var time = from
var index = 0
var written = 0
while time <= to + 1e-9 {
    let at = CMTime(seconds: time, preferredTimescale: 600)
    if let image = try? generator.copyCGImage(at: at, actualTime: nil),
       let data = NSBitmapImageRep(cgImage: image).representation(using: .png, properties: [:]) {
        try data.write(to: URL(fileURLWithPath: String(format: "%@/v%03d.png", arguments[2], index)))
        written += 1
    }
    time += step
    index += 1
}
print("コマ \(written)、録画の長さ \(CMTimeGetSeconds(asset.duration)) 秒")
