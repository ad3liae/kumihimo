// Task 107: draws every braid's card picture with the app's own code and writes the
// files the app carries. Built and run by `draw_pictures.sh`; not part of the app.
//
//     draw <sections> <out>
import Foundation

let arguments = CommandLine.arguments
guard arguments.count == 3 else {
    FileHandle.standardError.write(Data("usage: draw <sections> <out>\n".utf8))
    exit(2)
}
let sections = URL(fileURLWithPath: arguments[1]), out = URL(fileURLWithPath: arguments[2])

let ids = try FileManager.default.contentsOfDirectory(at: sections, includingPropertiesForKeys: nil)
    .filter { $0.pathExtension == "json" }
    .map { $0.deletingPathExtension().lastPathComponent }
    .sorted()
for id in ids {
    let header = try Data(contentsOf: sections.appending(path: "\(id).json"))
    let points = try Data(contentsOf: sections.appending(path: "\(id).f32"))
    let section = try BraidSilkSectionFile.section(header: header, points: points)
    let mesh = BraidSilkMesh(section: section)
    for height in BraidSilkPictureFile.heights {
        guard let picture = BraidSilkPicture(
            section: section, mesh: mesh, width: BraidSilkPictureFile.width, height: height
        ) else { fatalError("no room to draw \(id) in") }
        let name = "\(BraidSilkPictureFile.name(id: id, height: height)).\(BraidSilkPictureFile.fileExtension)"
        try BraidSilkPictureFile.data(
            of: picture, id: id,
            sectionHash: BraidSilkPictureFile.sectionHash(header: header, points: points)
        ).write(to: out.appending(path: name))
    }
}
