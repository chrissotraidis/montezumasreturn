#import <AppKit/AppKit.h>
#import <UniformTypeIdentifiers/UniformTypeIdentifiers.h>
#include <CommonCrypto/CommonDigest.h>

#include "mac-disc.h"
#include <cstdlib>
#include <unistd.h>
#include <vector>

// A Mac app opened from Finder has no launcher script: it asks for the disc
// once, remembers it, and mounts it read-only as the original CD on each start.
namespace {
NSString *const disc_sha256 = @"9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af";
constexpr unsigned long long disc_bytes = 255111168;
NSString *mounted_here;

NSString *sha256(NSString *path) {
    NSInputStream *in = [NSInputStream inputStreamWithFileAtPath:path];
    [in open];
    CC_SHA256_CTX context;
    CC_SHA256_Init(&context);
    std::vector<uint8_t> buffer(1 << 20);
    NSInteger count;
    while ((count = [in read:buffer.data() maxLength:buffer.size()]) > 0)
        CC_SHA256_Update(&context, buffer.data(), CC_LONG(count));
    [in close];
    if (count < 0)
        return nil;
    unsigned char digest[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256_Final(digest, &context);
    NSMutableString *hex = [NSMutableString string];
    for (unsigned char byte : digest)
        [hex appendFormat:@"%02x", byte];
    return hex;
}

NSDictionary *hdiutil(NSArray<NSString *> *arguments) {
    NSTask *task = [NSTask new];
    task.executableURL = [NSURL fileURLWithPath:@"/usr/bin/hdiutil"];
    task.arguments = arguments;
    NSPipe *pipe = [NSPipe pipe];
    task.standardOutput = pipe;
    task.standardError = NSFileHandle.fileHandleWithNullDevice;
    if (![task launchAndReturnError:nil])
        return nil;
    NSData *data = [pipe.fileHandleForReading readDataToEndOfFile];
    [task waitUntilExit];
    if (task.terminationStatus != 0 || !data.length)
        return nil;
    return [NSPropertyListSerialization propertyListWithData:data options:0 format:nil error:nil];
}

NSString *mount_point(NSDictionary *image) {
    for (NSDictionary *entity in image[@"system-entities"])
        if (entity[@"mount-point"])
            return entity[@"mount-point"];
    return nil;
}

NSString *existing_mount(NSString *iso) {
    NSString *wanted = iso.stringByResolvingSymlinksInPath;
    for (NSDictionary *image in hdiutil(@[@"info", @"-plist"])[@"images"])
        if ([[image[@"image-path"] stringByResolvingSymlinksInPath] isEqualToString:wanted])
            if (NSString *mount = mount_point(image))
                return mount;
    return nil;
}

void detach() {
    if (mounted_here)
        hdiutil(@[@"detach", mounted_here, @"-quiet"]);
}

bool supported(NSString *path, bool hash) {
    NSDictionary *attributes = [NSFileManager.defaultManager attributesOfItemAtPath:path error:nil];
    return attributes && attributes.fileSize == disc_bytes &&
           (!hash || [sha256(path) isEqualToString:disc_sha256]);
}

void alert(NSString *title, NSString *text) {
    NSAlert *message = [NSAlert new];
    message.messageText = title;
    message.informativeText = text;
    [NSApp activateIgnoringOtherApps:YES];
    [message runModal];
}

NSString *choose_disc() {
    for (;;) {
        NSOpenPanel *panel = [NSOpenPanel openPanel];
        panel.message = @"Choose your Montezuma’s Return! disc image: the U.S. English V1.29W retail ISO.";
        panel.prompt = @"Use Disc";
        if (UTType *iso = [UTType typeWithFilenameExtension:@"iso"])
            panel.allowedContentTypes = @[iso];
        [NSApp activateIgnoringOtherApps:YES];
        if ([panel runModal] != NSModalResponseOK)
            return nil;
        if (supported(panel.URL.path, true))
            return panel.URL.path;
        alert(@"This disc image isn’t supported",
              @"Montezuma’s Return! needs the complete U.S. English Windows retail ISO, version 1.29W. "
               "Choose another file.");
    }
}
} // namespace

void montezuma_mac_disc_prepare() {
    const char *given = getenv("RECOMP_OPTICAL_MOUNT");
    if (given && *given)
        return; // scripts/run_native.py has already mounted the disc
    @autoreleasepool {
        [NSApplication sharedApplication];
        NSUserDefaults *defaults = NSUserDefaults.standardUserDefaults;
        NSString *iso = [defaults stringForKey:@"MontezumaDiscPath"];
        if (!iso || !supported(iso, false)) {
            iso = choose_disc();
            if (!iso)
                exit(0);
            [defaults setObject:iso forKey:@"MontezumaDiscPath"];
        }
        NSString *mount = existing_mount(iso);
        if (mount && [mount.lastPathComponent hasPrefix:@"montezuma-cd-"]) {
            // Left by an earlier run that could not detach it; one instance
            // holds the profile at a time, so this run owns it now.
            mounted_here = mount;
            atexit(detach);
        } else if (!mount) {
            NSString *point = [NSTemporaryDirectory() stringByAppendingPathComponent:
                [NSString stringWithFormat:@"montezuma-cd-%d", getpid()]];
            [NSFileManager.defaultManager createDirectoryAtPath:point withIntermediateDirectories:YES
                                                     attributes:nil error:nil];
            mount = mount_point(hdiutil(@[@"attach", @"-plist", @"-readonly", @"-nobrowse",
                                          @"-mountpoint", point, iso]));
            if (!mount) {
                alert(@"The disc image couldn’t be opened", iso);
                exit(2);
            }
            mounted_here = mount;
            atexit(detach);
        }
        setenv("RECOMP_OPTICAL_MOUNT", mount.fileSystemRepresentation, 1);
        setenv("RECOMP_OPTICAL_LABEL", "MONTEZUMA", 1);
        setenv("RECOMP_EXE", [mount stringByAppendingPathComponent:@"DATA/wmonte.exe"].fileSystemRepresentation, 0);
        setenv("RECOMP_DDRAW_MODES", "320x200x8,320x240x8,640x400x8,640x480x8,800x600x8", 0);
        setenv("RECOMP_SOFTWARE_FRAMEBUFFER", "1", 0);
        setenv("RECOMP_SHOW_WINDOW_ON_BOOT", "1", 0);
    }
}

void montezuma_mac_disc_forget() {
    [NSUserDefaults.standardUserDefaults removeObjectForKey:@"MontezumaDiscPath"];
}
