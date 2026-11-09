// A native diagnostic for original WPR level geometry. This is not the game loop.
import AppKit
import MetalKit
import QuartzCore
import simd

struct PreviewError: Error, CustomStringConvertible {
    var description: String
    init(_ description: String) { self.description = description }
}

private struct Scene: Decodable {
    struct Camera: Decodable {
        let position: [Float]
        let yaw, pitch: Float
    }
    struct Group: Decodable {
        struct Texture: Decodable {
            let filename: String
            let width, height: Int
        }
        let vertices: [Float]
        let texture: Texture?
    }
    let schema: Int
    let level, room: String
    let camera: Camera
    let groups: [Group]
}

private let shaders = """
#include <metal_stdlib>
using namespace metal;

struct PreviewVertex {
    packed_float3 position;
    packed_float2 uv;
    packed_float3 color;
};

struct Interpolated {
    float4 position [[position]];
    float2 uv;
    float3 color;
};

vertex Interpolated vertex_main(const device PreviewVertex* vertices [[buffer(0)]],
                                constant float4x4& camera [[buffer(1)]],
                                uint id [[vertex_id]]) {
    PreviewVertex v = vertices[id];
    return {camera * float4(float3(v.position), 1), float2(v.uv), float3(v.color)};
}

fragment float4 fragment_main(Interpolated in [[stage_in]],
                              texture2d<float> image [[texture(0)]]) {
    constexpr sampler repeat_texture(coord::normalized, address::repeat, filter::linear);
    return float4(in.color * image.sample(repeat_texture, in.uv).rgb, 1);
}
"""

private final class Renderer: NSObject, MTKViewDelegate {
    struct Group {
        let geometry: MTLBuffer
        let count: Int
        let texture: MTLTexture
    }

    let device: MTLDevice
    let queue: MTLCommandQueue
    let pipeline: MTLRenderPipelineState
    let depth: MTLDepthStencilState
    let groups: [Group]
    let start: SIMD3<Float>
    let startYaw, startPitch: Float
    let sceneLabel: String
    let triangleCount: Int

    var position: SIMD3<Float>
    var yaw, pitch: Float
    var pressed = Set<UInt16>()
    var lastTick = CACurrentMediaTime()

    init(directory: URL) throws {
        let jsonURL = directory.appendingPathComponent("scene.json")
        let json = try Data(contentsOf: jsonURL, options: [.mappedIfSafe])
        guard json.count <= 32 * 1024 * 1024 else { throw PreviewError("Scene file too large") }
        let scene = try JSONDecoder().decode(Scene.self, from: json)
        guard scene.schema == 1, scene.camera.position.count == 3,
              scene.groups.count <= 1024 else { throw PreviewError("Invalid scene schema") }
        guard let gpu = MTLCreateSystemDefaultDevice(), let cmd = gpu.makeCommandQueue() else {
            throw PreviewError("Metal is unavailable")
        }
        device = gpu
        queue = cmd
        let library = try gpu.makeLibrary(source: shaders, options: nil)
        let config = MTLRenderPipelineDescriptor()
        config.vertexFunction = library.makeFunction(name: "vertex_main")
        config.fragmentFunction = library.makeFunction(name: "fragment_main")
        config.colorAttachments[0].pixelFormat = .bgra8Unorm
        config.depthAttachmentPixelFormat = .depth32Float
        pipeline = try gpu.makeRenderPipelineState(descriptor: config)
        let depthConfig = MTLDepthStencilDescriptor()
        depthConfig.depthCompareFunction = .less
        depthConfig.isDepthWriteEnabled = true
        guard let depthState = gpu.makeDepthStencilState(descriptor: depthConfig) else {
            throw PreviewError("Cannot create depth state")
        }
        depth = depthState

        func texture(width: Int, height: Int, rgba: Data) throws -> MTLTexture {
            guard width > 0, width <= 1024, height > 0, height <= 1024,
                  rgba.count == 4 * width * height else {
                throw PreviewError("Invalid RGBA texture")
            }
            let descriptor = MTLTextureDescriptor.texture2DDescriptor(
                pixelFormat: .rgba8Unorm, width: width, height: height, mipmapped: false
            )
            descriptor.usage = .shaderRead
            descriptor.storageMode = .shared
            guard let texture = gpu.makeTexture(descriptor: descriptor) else {
                throw PreviewError("Cannot allocate texture")
            }
            rgba.withUnsafeBytes { bytes in
                texture.replace(
                    region: MTLRegionMake2D(0, 0, width, height), mipmapLevel: 0,
                    withBytes: bytes.baseAddress!, bytesPerRow: width * 4
                )
            }
            return texture
        }

        let white = try texture(width: 1, height: 1, rgba: Data([255, 255, 255, 255]))
        var triangleSum = 0
        groups = try scene.groups.map { group in
            guard !group.vertices.isEmpty, group.vertices.count % 24 == 0,
                  group.vertices.allSatisfy({ $0.isFinite }) else {
                throw PreviewError("Invalid scene vertex stream")
            }
            let image: MTLTexture
            if let t = group.texture {
                guard t.filename.range(of: "^texture-[0-9]+\\.rgba$", options: .regularExpression) != nil else {
                    throw PreviewError("Invalid texture file name")
                }
                let data = try Data(contentsOf: directory.appendingPathComponent(t.filename), options: [.mappedIfSafe])
                image = try texture(width: t.width, height: t.height, rgba: data)
            } else {
                image = white
            }
            guard let buffer = group.vertices.withUnsafeBytes({ bytes in
                gpu.makeBuffer(bytes: bytes.baseAddress!, length: bytes.count, options: .storageModeShared)
            }) else {
                throw PreviewError("Cannot allocate geometry")
            }
            triangleSum += group.vertices.count / 24
            return Group(geometry: buffer, count: group.vertices.count / 8, texture: image)
        }
        guard triangleSum > 0 else { throw PreviewError("Empty geometry") }
        triangleCount = triangleSum

        start = SIMD3(scene.camera.position[0], scene.camera.position[1], scene.camera.position[2])
        startYaw = scene.camera.yaw
        startPitch = min(max(-1.569, scene.camera.pitch), 1.569)
        position = start
        yaw = startYaw
        pitch = startPitch
        sceneLabel = "\(scene.level) / \(scene.room)"
    }

    func reset() {
        position = start
        yaw = startYaw
        pitch = startPitch
    }

    func rotate(dx: Float, dy: Float) {
        yaw += dx
        pitch = min(max(pitch + dy, -1.569), 1.569)
    }

    func basis() -> (SIMD3<Float>, SIMD3<Float>, SIMD3<Float>) {
        let forward = SIMD3<Float>(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
        let right = SIMD3<Float>(cos(yaw), 0, -sin(yaw))
        let up = cross(forward, right)
        return (right, up, forward)
    }

    private func tick() {
        let now = CACurrentMediaTime()
        let dt = Float(min(now - lastTick, 0.05))
        lastTick = now
        if pressed.contains(123) { rotate(dx: -1.5 * dt, dy: 0) }
        if pressed.contains(124) { rotate(dx: 1.5 * dt, dy: 0) }
        if pressed.contains(125) { rotate(dx: 0, dy: -1.5 * dt) }
        if pressed.contains(126) { rotate(dx: 0, dy: 1.5 * dt) }
        let (right, _, forward) = basis()
        let speed: Float = 9 * dt
        if pressed.contains(13) { position += forward * speed }
        if pressed.contains(1) { position -= forward * speed }
        if pressed.contains(0) { position -= right * speed }
        if pressed.contains(2) { position += right * speed }
        if pressed.contains(49) { position.y += speed }
        if pressed.contains(12) { position.y -= speed }
    }

    private func encode(_ pass: MTLRenderPassDescriptor, width: Int, height: Int,
                        command: MTLCommandBuffer) throws {
        let (right, up, forward) = basis()
        let view = simd_float4x4(columns: (
            SIMD4(right.x, up.x, forward.x, 0),
            SIMD4(right.y, up.y, forward.y, 0),
            SIMD4(right.z, up.z, forward.z, 0),
            SIMD4(-dot(right, position), -dot(up, position), -dot(forward, position), 1)
        ))
        let sx: Float = 1 / tan(.pi / 4)
        let sy = sx * Float(width) / Float(height)
        let near: Float = 0.08
        let far: Float = 9000
        let proj = simd_float4x4(columns: (
            SIMD4(sx, 0, 0, 0), SIMD4(0, sy, 0, 0),
            SIMD4(0, 0, far / (far - near), 1),
            SIMD4(0, 0, -near * far / (far - near), 0)
        ))
        var camera = proj * view
        guard let encoder = command.makeRenderCommandEncoder(descriptor: pass) else {
            throw PreviewError("Cannot encode render pass")
        }
        encoder.setRenderPipelineState(pipeline)
        encoder.setDepthStencilState(depth)
        encoder.setCullMode(.none)
        encoder.setVertexBytes(&camera, length: MemoryLayout<simd_float4x4>.size, index: 1)
        for group in groups {
            encoder.setVertexBuffer(group.geometry, offset: 0, index: 0)
            encoder.setFragmentTexture(group.texture, index: 0)
            encoder.drawPrimitives(type: .triangle, vertexStart: 0, vertexCount: group.count)
        }
        encoder.endEncoding()
    }

    func draw(in view: MTKView) {
        tick()
        guard let pass = view.currentRenderPassDescriptor,
              let command = queue.makeCommandBuffer(),
              let drawable = view.currentDrawable else { return }
        do {
            try encode(pass, width: drawable.texture.width, height: drawable.texture.height, command: command)
            command.present(drawable)
            command.commit()
        } catch {
            fputs("Scene preview render: \(error)\n", stderr)
        }
    }

    func mtkView(_ view: MTKView, drawableSizeWillChange size: CGSize) {}

    func capture(url: URL) throws {
        let width = 1024, height = 768
        let rgba = MTLTextureDescriptor.texture2DDescriptor(
            pixelFormat: .bgra8Unorm, width: width, height: height, mipmapped: false
        )
        rgba.usage = .renderTarget
        rgba.storageMode = .shared
        let z = MTLTextureDescriptor.texture2DDescriptor(
            pixelFormat: .depth32Float, width: width, height: height, mipmapped: false
        )
        z.usage = .renderTarget
        z.storageMode = .private
        guard let color = device.makeTexture(descriptor: rgba),
              let depthTexture = device.makeTexture(descriptor: z),
              let command = queue.makeCommandBuffer() else {
            throw PreviewError("Cannot allocate offscreen render targets")
        }
        let pass = MTLRenderPassDescriptor()
        pass.colorAttachments[0].texture = color
        pass.colorAttachments[0].loadAction = .clear
        pass.colorAttachments[0].storeAction = .store
        pass.colorAttachments[0].clearColor = MTLClearColor(red: 0.04, green: 0.04, blue: 0.055, alpha: 1)
        pass.depthAttachment.texture = depthTexture
        pass.depthAttachment.loadAction = .clear
        pass.depthAttachment.storeAction = .dontCare
        pass.depthAttachment.clearDepth = 1
        try encode(pass, width: width, height: height, command: command)
        command.commit()
        command.waitUntilCompleted()
        if let error = command.error { throw error }
        guard let bitmap = NSBitmapImageRep(
            bitmapDataPlanes: nil, pixelsWide: width, pixelsHigh: height,
            bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
            colorSpaceName: .deviceRGB, bytesPerRow: width * 4, bitsPerPixel: 32
        ), let pixels = bitmap.bitmapData else {
            throw PreviewError("Cannot allocate bitmap")
        }
        color.getBytes(pixels, bytesPerRow: width * 4, from: MTLRegionMake2D(0, 0, width, height), mipmapLevel: 0)
        for i in 0..<(width * height) {
            let blue = pixels[4 * i]
            pixels[4 * i] = pixels[4 * i + 2]
            pixels[4 * i + 2] = blue
        }
        let clear = SIMD3(pixels[0], pixels[1], pixels[2])
        var different = 0
        for i in 1..<(width * height) where SIMD3(pixels[4 * i], pixels[4 * i + 1], pixels[4 * i + 2]) != clear {
            different += 1
        }
        guard different > 500 else { throw PreviewError("Capture contains too little scene variation") }
        guard let png = bitmap.representation(using: .png, properties: [:]) else {
            throw PreviewError("Cannot encode PNG")
        }
        try png.write(to: url, options: .withoutOverwriting)
        print("Metal capture: \(sceneLabel), \(triangleCount) original triangles, \(different) varied pixels; \(device.name)")
    }
}

private final class PreviewView: MTKView {
    let renderer: Renderer

    init(frame: NSRect, renderer: Renderer) {
        self.renderer = renderer
        super.init(frame: frame, device: renderer.device)
        colorPixelFormat = .bgra8Unorm
        depthStencilPixelFormat = .depth32Float
        clearColor = MTLClearColor(red: 0.04, green: 0.04, blue: 0.055, alpha: 1)
        delegate = renderer
    }

    required init(coder: NSCoder) { fatalError("init(coder:) is unsupported") }
    override var acceptsFirstResponder: Bool { true }
    override func keyDown(with event: NSEvent) {
        if event.keyCode == 15 { renderer.reset() }
        else if event.keyCode == 53 { window?.performClose(nil) }
        else { renderer.pressed.insert(event.keyCode) }
    }
    override func keyUp(with event: NSEvent) { renderer.pressed.remove(event.keyCode) }
    override func mouseDragged(with event: NSEvent) {
        renderer.rotate(dx: Float(event.deltaX) * 0.003, dy: -Float(event.deltaY) * 0.003)
    }
    override func resignFirstResponder() -> Bool {
        renderer.pressed.removeAll()
        return super.resignFirstResponder()
    }
}

private final class App: NSObject, NSApplicationDelegate {
    let renderer: Renderer
    var window: NSWindow?
    init(renderer: Renderer) { self.renderer = renderer }

    func applicationDidFinishLaunching(_ notification: Notification) {
        let rect = NSRect(x: 0, y: 0, width: 1024, height: 768)
        let view = PreviewView(frame: rect, renderer: renderer)
        let window = NSWindow(
            contentRect: rect, styleMask: [.titled, .closable, .miniaturizable, .resizable],
            backing: .buffered, defer: false
        )
        window.title = "Montezuma's Return! — Original Scene Diagnostic — \(renderer.sceneLabel)"
        window.contentView = view
        window.center()
        window.makeKeyAndOrderFront(nil)
        window.makeFirstResponder(view)
        self.window = window
        NSApplication.shared.activate(ignoringOtherApps: true)
    }

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
}

do {
    let args = CommandLine.arguments
    guard args.count == 2 || (args.count == 4 && args[2] == "--capture") else {
        throw PreviewError("Usage: ScenePreview <scene-directory> [--capture output.png]")
    }
    let renderer = try Renderer(directory: URL(fileURLWithPath: args[1], isDirectory: true))
    if args.count == 4 {
        try renderer.capture(url: URL(fileURLWithPath: args[3]))
    } else {
        let app = NSApplication.shared
        app.setActivationPolicy(.regular)
        let delegate = App(renderer: renderer)
        app.delegate = delegate
        withExtendedLifetime(delegate) { app.run() }
    }
} catch {
    fputs("ScenePreview: \(error)\n", stderr)
    exit(1)
}
