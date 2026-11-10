#include "native-probe.h"

#import <UIKit/UIKit.h>
#include <TargetConditionals.h>
#include <mach-o/dyld.h>
#include <mach-o/loader.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/sysctl.h>
#include <uuid/uuid.h>

namespace {

bool safe_run_id(const char *id) {
    const size_t count = strlen(id);
    if (!count || count > 48)
        return false;
    for (const unsigned char *p = reinterpret_cast<const unsigned char *>(id); *p; ++p) {
        if (!((*p >= 'A' && *p <= 'Z') || (*p >= 'a' && *p <= 'z') ||
              (*p >= '0' && *p <= '9') || *p == '-' || *p == '_'))
            return false;
    }
    return true;
}

NSString *app_uuid() {
    // The first image is the main executable. Read its LC_UUID so a copied
    // capture can be matched to the actual build, not just the app version.
    const auto *header = reinterpret_cast<const mach_header_64 *>(_dyld_get_image_header(0));
    if (!header || header->magic != MH_MAGIC_64)
        return nil;
    const auto *bytes = reinterpret_cast<const unsigned char *>(header + 1);
    size_t remaining = header->sizeofcmds;
    for (uint32_t i = 0; i < header->ncmds && remaining >= sizeof(load_command); ++i) {
        const auto *command = reinterpret_cast<const load_command *>(bytes);
        if (command->cmdsize < sizeof(load_command) || command->cmdsize > remaining)
            return nil;
        if (command->cmd == LC_UUID && command->cmdsize >= sizeof(uuid_command)) {
            char result[37];
            uuid_unparse_lower(reinterpret_cast<const uuid_command *>(command)->uuid, result);
            return [NSString stringWithUTF8String:result];
        }
        remaining -= command->cmdsize;
        bytes += command->cmdsize;
    }
    return nil;
}

NSString *hardware_model() {
#if TARGET_OS_SIMULATOR
    const char *model = getenv("SIMULATOR_MODEL_IDENTIFIER");
    return model ? [NSString stringWithUTF8String:model] : nil;
#else
    char model[128] = {};
    size_t count = sizeof(model) - 1;
    if (sysctlbyname("hw.machine", model, &count, nullptr, 0) != 0)
        return nil;
    return [NSString stringWithUTF8String:model];
#endif
}

} // namespace

void montezuma_prepare_ios_probe() {
    const char *run = getenv("MONTE_IOS_PROBE");
    if (!run)
        return;
    if (!safe_run_id(run)) {
        fputs("[ios probe] invalid run ID\n", stderr);
        return;
    }
    @autoreleasepool {
        NSString *identity = app_uuid();
        NSString *model = hardware_model();
        NSString *bundle = NSBundle.mainBundle.bundleIdentifier;
        if (!identity.length || !model.length || !bundle.length) {
            fputs("[ios probe] could not identify the executable or device\n", stderr);
            return;
        }
        NSURL *cache = [NSFileManager.defaultManager URLsForDirectory:NSCachesDirectory
                                                            inDomains:NSUserDomainMask].firstObject;
        NSURL *base = [cache URLByAppendingPathComponent:@"MontezumaDeviceProbe" isDirectory:YES];
        NSURL *session = [base URLByAppendingPathComponent:[NSString stringWithUTF8String:run]
                                              isDirectory:YES];
        if (!session || ![NSFileManager.defaultManager createDirectoryAtURL:base
                                                withIntermediateDirectories:YES attributes:nil error:nil] ||
            mkdir(session.fileSystemRepresentation, 0700) != 0) {
            fputs("[ios probe] could not create a fresh capture directory\n", stderr);
            return;
        }
#if TARGET_OS_SIMULATOR
        NSString *platform = @"IOSSIMULATOR";
#else
        NSString *platform = @"IOS";
#endif
        NSDictionary *metadata = @{
            @"schema": @2, @"run_id": [NSString stringWithUTF8String:run],
            @"platform": platform, @"app_uuid": identity, @"bundle_id": bundle,
            @"hardware_model": model, @"os_version": UIDevice.currentDevice.systemVersion,
        };
        NSData *encoded = [NSJSONSerialization dataWithJSONObject:metadata options:0 error:nil];
        if (![encoded writeToURL:[session URLByAppendingPathComponent:@"session.json"]
                           options:NSDataWritingAtomic error:nil]) {
            fputs("[ios probe] could not write the capture identity\n", stderr);
            return;
        }
        setenv("MONTE_CAMPAIGN_TRACE",
               [session URLByAppendingPathComponent:@"campaign.csv"].fileSystemRepresentation, 1);
        setenv("MONTE_CAMPAIGN_HOST_UPTIME", "1", 1);
        setenv("RECOMP_FRAME_TIMINGS",
               [session URLByAppendingPathComponent:@"presentation.csv"].fileSystemRepresentation, 1);
        setenv("RECOMP_CONTROLS_TRACE", "1", 1);
        fprintf(stderr, "[ios probe] recording run %s (%s)\n", run, identity.UTF8String);
    }
}
