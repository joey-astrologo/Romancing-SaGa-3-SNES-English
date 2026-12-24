// Optional macOS exporter. Run from the project root with a verified expanded replay directory.
import Foundation
import CoreGraphics
import ImageIO

guard CommandLine.arguments.count == 2 else {
    print("Usage: swift tools/battle_gifs.swift <expanded replay directory>")
    exit(2)
}
let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true)
let output = URL(fileURLWithPath: "work/battle-gifs", isDirectory: true)
let reportURL = root.appendingPathComponent("results.json")
let report = try JSONSerialization.jsonObject(with: Data(contentsOf: reportURL)) as? [String: Any]
guard report?["passed"] as? Bool == true,
      report?["effects"] as? [String: Int] == ["miss": 31, "stun": 31, "blind": 31] else {
    print("A passing expanded replay with all three labels is required.")
    exit(1)
}
try FileManager.default.createDirectory(at: output, withIntermediateDirectories: true)

struct Shot {
    let tick: Int
    let rect: CGRect
    let scale: Int
    let hundredths: Int
}

enum ExportError: Error {
    case invalidFrame(URL)
    case cannotEncode(String)
}

func encode(_ name: String, _ path: String, _ shots: [Shot]) throws {
    let source = root.appendingPathComponent(path)
    let data = NSMutableData()
    guard let stream = CGImageDestinationCreateWithData(data, "com.compuserve.gif" as CFString,
                                                         shots.count, nil) else {
        throw ExportError.cannotEncode(name)
    }
    let loop = [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFLoopCount: 0]]
    CGImageDestinationSetProperties(stream, loop as CFDictionary)
    for shot in shots {
        try autoreleasepool {
            let png = source.appendingPathComponent("\(shot.tick).png")
            guard let input = CGImageSourceCreateWithURL(png as CFURL, nil),
                  let frame = CGImageSourceCreateImageAtIndex(input, 0, nil),
                  frame.width == 256, frame.height == 224,
                  let pixels = frame.cropping(to: shot.rect) else { throw ExportError.invalidFrame(png) }
            let w = pixels.width * shot.scale, h = pixels.height * shot.scale
            guard let context = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8,
                                          bytesPerRow: 4*w, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                          bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else {
                throw ExportError.cannotEncode(name)
            }
            context.interpolationQuality = .none
            context.setShouldAntialias(false)
            context.draw(pixels, in: CGRect(x: 0, y: 0, width: w, height: h))
            let delay = Double(shot.hundredths) / 100
            let props = [kCGImagePropertyGIFDictionary: [kCGImagePropertyGIFDelayTime: delay,
                                                        kCGImagePropertyGIFUnclampedDelayTime: delay]]
            guard let image = context.makeImage() else { throw ExportError.invalidFrame(png) }
            CGImageDestinationAddImage(stream, image, props as CFDictionary)
        }
    }
    guard CGImageDestinationFinalize(stream),
          let gif = CGImageSourceCreateWithData(data, nil),
          CGImageSourceGetCount(gif) == shots.count else { throw ExportError.cannotEncode(name) }
    try (data as Data).write(to: output.appendingPathComponent(name+".gif"), options: .atomic)
    print(name, shots.count, "frames")
}

let battle = "battle/en/popup"
let scenes = [("stun", battle, 11046, 46, 120, 101),
              ("miss", battle, 12724, 46, 160, 118),
              ("blind", "status/english", 12954, 41, 46, 152)]
for (name, path, start, count, x, y) in scenes {
    let rect = CGRect(x: x, y: y, width: 96, height: 72)
    // At quarter speed three ticks take 20 centiseconds. Preserve repeated frames.
    let shots = (0..<count).map { i in
        Shot(tick: start+i, rect: rect, scale: 6, hundredths: i%3 == 1 ? 6 : 7)
    }
    try encode(name, path, shots)
}

// The full-speed clips use alternate ticks so viewers can honor the GIF delays.
let screen = CGRect(x: 0, y: 0, width: 256, height: 224)
var full = [Shot]()
for start in [11026, 12704] {
    for i in 0..<48 {
        full.append(Shot(tick: start+2*i, rect: screen, scale: 2, hundredths: i%3 == 1 ? 4 : 3))
    }
}
try encode("battle", battle, full)
let template = try Data(contentsOf: URL(fileURLWithPath: "tools/battle_gifs.html"))
try template.write(to: output.deletingLastPathComponent().appendingPathComponent("battle-gifs.html"), options: .atomic)
