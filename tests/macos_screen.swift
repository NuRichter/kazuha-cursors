// Move the mouse like a person would, then photograph the screen with the pointer in it.
//
//   macos_screen 420 330 picture.png
//
// The screencapture command is no use here. On macOS 15 it draws every frame of an
// animated pointer below each other, whoever made the pointer. ScreenCaptureKit is right.

import AppKit
import ScreenCaptureKit

let input = CommandLine.arguments
let target = CGPoint(x: Double(input[1])!, y: Double(input[2])!)
let start = CGEvent(source: nil)!.location

for step in 1...30 {
    let part = Double(step) / 30
    let spot = CGPoint(
        x: start.x + (target.x - start.x) * part, y: start.y + (target.y - start.y) * part)
    CGEvent(
        mouseEventSource: nil, mouseType: .mouseMoved, mouseCursorPosition: spot, mouseButton: .left
    )?.post(tap: .cghidEventTap)
    usleep(25000)
}
sleep(1)

let done = DispatchSemaphore(value: 0)
Task {
    do {
        let screen = try await SCShareableContent.current.displays[0]
        let setup = SCStreamConfiguration()
        setup.showsCursor = true
        setup.width = screen.width
        setup.height = screen.height
        let picture = try await SCScreenshotManager.captureImage(
            contentFilter: SCContentFilter(display: screen, excludingWindows: []),
            configuration: setup)
        try NSBitmapImageRep(cgImage: picture).representation(using: .png, properties: [:])!
            .write(to: URL(fileURLWithPath: input[3]))
    } catch {
        print("No picture:", error)
    }
    done.signal()
}
_ = done.wait(timeout: .now() + 20)

// Every pointer in the set is 32 points wide and high. None of the normal ones are.
let shown = NSCursor.currentSystem!.image.size
print("The pointer on screen is", shown.width, "by", shown.height)
exit(shown == NSSize(width: 32, height: 32) ? 0 : 1)
