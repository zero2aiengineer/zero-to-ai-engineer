// Apple Vision text recognition on image files (copied from Part 10 #4 and #14).
// Usage: vision_ocr [accurate|fast] img1.png img2.png ...
// Prints one JSON object per image: each observation's top text,
// confidence and bounding box (normalised 0-1, origin bottom-left).
import Foundation
import Vision

let args = Array(CommandLine.arguments.dropFirst())
let level: VNRequestTextRecognitionLevel = args.first == "fast" ? .fast : .accurate
for path in args.dropFirst() {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = level
    let handler = VNImageRequestHandler(url: URL(fileURLWithPath: path), options: [:])
    let t0 = Date()
    try handler.perform([request])
    let ms = Date().timeIntervalSince(t0) * 1000
    var lines: [[String: Any]] = []
    for obs in request.results ?? [] {
        guard let top = obs.topCandidates(1).first else { continue }
        let b = obs.boundingBox
        lines.append(["text": top.string, "conf": Double(top.confidence),
                      "box": [b.minX, b.minY, b.width, b.height]])
    }
    let out: [String: Any] = ["file": path, "ms": ms, "lines": lines]
    let data = try JSONSerialization.data(withJSONObject: out)
    print(String(data: data, encoding: .utf8)!)
}
