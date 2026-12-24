// icon get <path|folder> <out.png> | icon set <in.png> <path> | icon reset <path>
import AppKit
import UniformTypeIdentifiers
let a = CommandLine.arguments, ws = NSWorkspace.shared
switch a[1] {
case "get":
    let icon = a[2] == "folder" ? ws.icon(for: .folder) : ws.icon(forFile: a[2])
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 1024, pixelsHigh: 1024, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    icon.draw(in: NSRect(x: 0, y: 0, width: 1024, height: 1024))
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: a[3]))
case "set", "reset":
    let path = a.last!, image = a[1] == "set" ? NSImage(contentsOfFile: a[2])! : nil
    let ok = ws.setIcon(image, forFile: path, options: [])
    print(ok ? "ok     " : "REFUSED", path)
    exit(ok ? 0 : 1)
default: exit(2)
}
