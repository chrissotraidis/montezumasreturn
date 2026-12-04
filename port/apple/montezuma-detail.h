#pragma once
// The original game's detail levels. Its software renderer draws at the size
// named by the R line of monte.cfg, which the Windows autorun's Graphics button
// used to write. The host writes that line into the private profile copy,
// which shadows the disc, just before the game starts.
#include <CoreFoundation/CoreFoundation.h>
#include <TargetConditionals.h>
#include <cctype>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <string>
#include <sys/sysctl.h>

namespace montezuma_detail {

struct Level {
    int width, height;
};
inline constexpr Level levels[] = {{320, 200}, {640, 480}, {800, 600}};
inline constexpr int level_count = 3;

// iPads and Macs draw the largest mode by default; iPhones the middle one.
inline int default_level() {
#if TARGET_OS_SIMULATOR
    // hw.machine describes the Mac CPU when the game runs in Simulator.
    if (const char *model_id = std::getenv("SIMULATOR_MODEL_IDENTIFIER"))
        return std::strncmp(model_id, "iPhone", 6) == 0 ? 1 : 2;
#endif
    char model[64] = {};
    size_t size = sizeof model - 1;
    if (sysctlbyname("hw.machine", model, &size, nullptr, 0) != 0)
        return 1;
    return std::strncmp(model, "iPhone", 6) == 0 ? 1 : 2;
}

inline int level() {
    Boolean valid = false;
    const CFIndex value = CFPreferencesGetAppIntegerValue(
        CFSTR("MontezumaDetail"), kCFPreferencesCurrentApplication, &valid);
    return valid && value >= 0 && value < level_count ? int(value) : default_level();
}

inline void set_level(int value) {
    if (value < 0 || value >= level_count)
        return;
    CFNumberRef number = CFNumberCreate(nullptr, kCFNumberIntType, &value);
    CFPreferencesSetAppValue(CFSTR("MontezumaDetail"), number, kCFPreferencesCurrentApplication);
    CFRelease(number);
    CFPreferencesAppSynchronize(kCFPreferencesCurrentApplication);
}

// monte.cfg in a folder, in whatever spelling it has there.
inline std::filesystem::path find_config(const std::filesystem::path &folder) {
    std::error_code error;
    for (const auto &entry : std::filesystem::directory_iterator(folder, error)) {
        std::string name = entry.path().filename().string();
        for (char &c : name)
            c = char(std::tolower(static_cast<unsigned char>(c)));
        if (name == "monte.cfg")
            return entry.path();
    }
    return {};
}

// Replace only the R line, keeping the game's other settings, line endings and
// end-of-file byte. The profile copy keeps whichever spelling the game wrote.
inline bool prepare(const std::string &exe_path, const std::string &profile_dir) {
    namespace fs = std::filesystem;
    std::error_code error;
    const fs::path existing = find_config(profile_dir);
    const fs::path target = existing.empty() ? fs::path(profile_dir) / "monte.cfg" : existing;
    const fs::path source = existing.empty() ? find_config(fs::path(exe_path).parent_path()) : existing;
    std::ifstream in(source, std::ios::binary);
    if (source.empty() || !in)
        return false;
    std::string text((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    in.close();
    size_t start = 0;
    while (start + 1 < text.size() &&
           !(text[start] == 'R' && std::isdigit(static_cast<unsigned char>(text[start + 1])))) {
        const size_t next = text.find('\n', start);
        start = next == std::string::npos ? text.size() : next + 1;
    }
    if (start + 1 >= text.size())
        return false;
    const size_t end = text.find_first_of(" \r\n", start);
    const Level chosen = levels[level()];
    const std::string line = "R" + std::to_string(chosen.width) + "x" + std::to_string(chosen.height) + "x256";
    if (text.compare(start, end - start, line) == 0)
        return true;
    text.replace(start, end - start, line);
    const fs::path staged = target.string() + ".detail";
    {
        std::ofstream out(staged, std::ios::binary | std::ios::trunc);
        if (!(out << text) || !out.flush())
            return false;
    }
    fs::rename(staged, target, error);
    return !error;
}

} // namespace montezuma_detail
