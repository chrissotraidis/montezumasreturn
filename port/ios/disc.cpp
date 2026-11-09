#include "disc.h"

#include <CommonCrypto/CommonDigest.h>
#include <algorithm>
#include <array>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fcntl.h>
#include <set>
#include <stdexcept>
#include <string_view>
#include <sys/stat.h>
#include <unistd.h>

namespace montezuma_ios {
namespace {
namespace fs = std::filesystem;
using launcher::ImportResult;

constexpr uint32_t block_size = 2048;
constexpr uint64_t image_size = 255111168;
// The authored volume ends before the last 150 sectors of disc padding.
constexpr uint32_t volume_blocks = 124416;
constexpr char image_hash[] = "9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af";
constexpr char stamp_name[] = ".montezuma-disc";

struct DiscFile {
    const char *path;
    uint64_t bytes;
    const char *sha256;
};
#include "monte_disc_manifest.inc"

struct BadImage : std::runtime_error { using std::runtime_error::runtime_error; };
struct Cancelled {};

struct File {
    int fd;
    explicit File(int f) : fd(f) {}
    File(const File &) = delete;
    File &operator=(const File &) = delete;
    ~File() { if (fd >= 0) close(fd); }
};

struct Stage {
    fs::path path;
    ~Stage() {
        if (!path.empty()) {
            std::error_code error;
            fs::remove_all(path, error);
        }
    }
};

void read_at(int fd, uint64_t offset, void *dst, size_t bytes) {
    auto *p = static_cast<uint8_t *>(dst);
    while (bytes) {
        const ssize_t n = pread(fd, p, bytes, static_cast<off_t>(offset));
        if (n < 0 && errno == EINTR)
            continue;
        if (n <= 0)
            throw BadImage("The image is unreadable or truncated.");
        offset += static_cast<uint64_t>(n);
        p += n;
        bytes -= static_cast<size_t>(n);
    }
}

void write_all(int fd, const void *src, size_t bytes) {
    const auto *p = static_cast<const uint8_t *>(src);
    while (bytes) {
        const ssize_t n = write(fd, p, bytes);
        if (n < 0 && errno == EINTR)
            continue;
        if (n <= 0)
            throw std::system_error(errno, std::generic_category(), "write imported data");
        p += n;
        bytes -= static_cast<size_t>(n);
    }
}

std::string sha256(int fd, uint64_t bytes, std::vector<uint8_t> &buffer,
                   const std::function<void(size_t)> &advance = {}) {
    CC_SHA256_CTX ctx;
    CC_SHA256_Init(&ctx);
    for (uint64_t off = 0; off < bytes;) {
        const auto n = static_cast<size_t>(std::min<uint64_t>(buffer.size(), bytes - off));
        read_at(fd, off, buffer.data(), n);
        CC_SHA256_Update(&ctx, buffer.data(), static_cast<CC_LONG>(n));
        off += n;
        if (advance)
            advance(n);
    }
    unsigned char digest[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256_Final(digest, &ctx);
    std::string hex;
    constexpr char digits[] = "0123456789abcdef";
    for (unsigned char b : digest) {
        hex += digits[b >> 4];
        hex += digits[b & 15];
    }
    return hex;
}

uint32_t both(const uint8_t *p, unsigned n) {
    uint32_t little = 0, big = 0;
    for (unsigned i = 0; i < n; ++i) {
        little |= uint32_t(p[i]) << (8 * i);
        big = (big << 8) | p[n + i];
    }
    if (little != big)
        throw BadImage("The ISO has inconsistent extent fields.");
    return little;
}

std::string fold(std::string name) {
    for (char &c : name)
        if (c >= 'A' && c <= 'Z')
            c += 'a' - 'A';
    return name;
}

std::string iso_name(const uint8_t *p, size_t n) {
    std::string name(reinterpret_cast<const char *>(p), n);
    const size_t semicolon = name.find(';');
    if (semicolon != std::string::npos) {
        const std::string version = name.substr(semicolon + 1);
        if (version.empty() || version.find_first_not_of("0123456789") != std::string::npos)
            throw BadImage("The ISO has an invalid file version.");
        name.resize(semicolon);
    }
    if (name.empty() || name == "." || name == ".." || name.size() > 64 ||
        name.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
                               "0123456789_.!@~+()-") != std::string::npos)
        throw BadImage("The ISO has an invalid file name.");
    return name;
}

struct Entry {
    fs::path path;
    uint64_t offset;
    uint32_t size;
    bool directory;
};

Entry record(const uint8_t *p, size_t length, fs::path path) {
    if (length < 34 || p[0] != length || !p[32] || 33u + p[32] > length || p[1] ||
        p[26] || p[27] || (p[25] & 0x80) || both(p + 28, 2) != 1)
        throw BadImage("The ISO uses an unsupported directory record.");
    const uint64_t offset = uint64_t(both(p + 2, 4)) * block_size;
    const uint32_t size = both(p + 10, 4);
    constexpr uint64_t volume_size = uint64_t(volume_blocks) * block_size;
    if (offset > volume_size || size > volume_size - offset)
        throw BadImage("The ISO has an extent outside the disc.");
    return {std::move(path), offset, size, (p[25] & 2) != 0};
}

void visit(int fd, const Entry &dir, unsigned depth, std::set<uint64_t> &dirs,
           std::vector<Entry> &entries) {
    if (!dir.directory || depth > 8 || !dir.size || dir.size > (1u << 20) ||
        dir.size % block_size || !dirs.insert(dir.offset).second)
        throw BadImage("The ISO has an invalid directory extent.");
    std::array<uint8_t, block_size> block;
    std::set<std::string> names;
    for (uint32_t at = 0; at < dir.size; at += block_size) {
        read_at(fd, dir.offset + at, block.data(), block.size());
        for (size_t i = 0; i < block.size() && block[i];) {
            const size_t length = block[i];
            if (length < 34 || length > block.size() - i)
                throw BadImage("An ISO directory record crosses its sector.");
            const uint8_t *p = block.data() + i;
            i += length;
            if (p[32] == 1 && p[33] < 2)
                continue; // the directory itself and its parent
            if (33u + p[32] > length || entries.size() >= 4096)
                throw BadImage("The ISO has an invalid directory listing.");
            const std::string name = iso_name(p + 33, p[32]);
            if (!names.insert(fold(name)).second)
                throw BadImage("The ISO has conflicting file names.");
            Entry child = record(p, length, dir.path / name);
            entries.push_back(child);
            if (child.directory)
                visit(fd, child, depth + 1, dirs, entries);
        }
    }
}

std::vector<Entry> directory(int fd) {
    std::array<uint8_t, block_size> pvd;
    read_at(fd, 16u * block_size, pvd.data(), pvd.size());
    if (pvd[0] != 1 || std::memcmp(pvd.data() + 1, "CD001\1", 6) != 0 ||
        both(pvd.data() + 80, 4) != volume_blocks ||
        both(pvd.data() + 128, 2) != block_size)
        throw BadImage("The image does not have the supported ISO9660 volume.");
    std::string label(reinterpret_cast<const char *>(pvd.data() + 40), 32);
    label.erase(label.find_last_not_of(' ') + 1);
    if (label != volume_label)
        throw BadImage("The image does not have the MONTEZUMA volume label.");
    std::vector<Entry> entries;
    std::set<uint64_t> dirs;
    visit(fd, record(pvd.data() + 156, pvd[156], {}), 0, dirs, entries);
    return entries;
}

void put_file(const fs::path &path, const void *data, size_t n) {
    const File output(open(path.c_str(), O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC,
                           0600));
    if (output.fd < 0)
        throw std::system_error(errno, std::generic_category(), "create imported file");
    write_all(output.fd, data, n);
    if (fsync(output.fd) != 0)
        throw std::system_error(errno, std::generic_category(), "finish imported file");
}

bool regular_file(const fs::path &path, uint64_t bytes) {
    struct stat st {};
    return lstat(path.c_str(), &st) == 0 && S_ISREG(st.st_mode) && uint64_t(st.st_size) == bytes;
}

bool real_dir(const fs::path &path) {
    struct stat st {};
    return lstat(path.c_str(), &st) == 0 && S_ISDIR(st.st_mode);
}

// A terminated app can leave only a private stage behind, never a partial
// live disc. The launcher holds the app's profile lock during import.
void clean_stages(const fs::path &parent) {
    constexpr std::string_view prefix = ".montezuma-disc-";
    std::error_code error;
    for (fs::directory_iterator it(parent, error), end; !error && it != end;
         it.increment(error)) {
        const std::string name = it->path().filename().string();
        if (name.size() == prefix.size() + 6 && name.compare(0, prefix.size(), prefix) == 0 &&
            name.find_first_not_of("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
                                   prefix.size()) == std::string::npos && real_dir(it->path())) {
            std::error_code ignored;
            fs::remove_all(it->path(), ignored);
        }
    }
}

bool stamp_matches(const fs::path &path) {
    const std::string expected = std::string(image_hash) + '\n';
    if (!regular_file(path, expected.size()))
        return false;
    const File fd(open(path.c_str(), O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK));
    if (fd.fd < 0)
        return false;
    std::string contents(expected.size(), '\0');
    read_at(fd.fd, 0, contents.data(), contents.size());
    return contents == expected;
}

} // namespace

launcher::Status inspect_disc(const launcher::Spec &spec, const std::string &root) {
    launcher::Status status;
    if (root.empty() || !real_dir(root))
        return status;
    status.root = root;
    const fs::path disc(root), data = disc / "DATA";
    status.exe = (data / spec.executable).string();
    status.state = launcher::State::Incomplete;
    const char *checking = "verified disc import";
    try {
        if (!stamp_matches(disc / stamp_name)) {
            status.missing.emplace_back(checking);
            return status;
        }
        // The generated list orders parents before children. Check each parent
        // before reading its entries, so a substituted directory link is rejected.
        for (const char *dir : disc_directories) {
            if (!real_dir(disc / dir)) {
                status.missing.emplace_back(dir);
                return status;
            }
        }
        std::vector<uint8_t> buffer(1u << 20);
        for (const DiscFile &entry : disc_files) {
            checking = entry.path;
            const fs::path path = disc / entry.path;
            const File file(open(path.c_str(), O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK));
            struct stat st {};
            if (file.fd < 0 || fstat(file.fd, &st) != 0 || !S_ISREG(st.st_mode) ||
                uint64_t(st.st_size) != entry.bytes) {
                status.missing.emplace_back(checking);
                return status;
            }
            const std::string digest = sha256(file.fd, entry.bytes, buffer);
            if (path == status.exe) {
                status.digest = digest;
                if (digest != spec.sha256) {
                    status.state = launcher::State::WrongVersion;
                    return status;
                }
            }
            if (digest != entry.sha256) {
                status.missing.emplace_back(checking);
                return status;
            }
        }
        if (status.digest.empty())
            status.missing.push_back(spec.executable);
        else
            status.state = launcher::State::Ready;
    } catch (const std::exception &) {
        status.missing.emplace_back(checking);
    }
    return status;
}

launcher::ImportOutcome import_disc(const std::string &image, const std::string &dest,
                                    const std::function<bool(const launcher::Progress &)> &progress) {
    launcher::ImportOutcome outcome;
    try {
        const File input(open(image.c_str(), O_RDONLY | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK));
        if (input.fd < 0)
            throw std::system_error(errno, std::generic_category(), "open the chosen disc image");
        struct stat before {};
        if (fstat(input.fd, &before) != 0 || !S_ISREG(before.st_mode) ||
            uint64_t(before.st_size) != image_size)
            throw BadImage("Choose the original U.S. Montezuma's Return disc image (.iso).");

        launcher::Progress state;
        state.bytes_total = image_size;
        state.current = "Checking the original disc image";
        auto report = [&] {
            if (progress && !progress(state))
                throw Cancelled{};
        };
        report();
        std::vector<uint8_t> buffer(1u << 20);
        if (sha256(input.fd, image_size, buffer, [&](size_t n) { state.bytes_done += n; report(); }) != image_hash)
            throw BadImage("The disc does not match the supported U.S. retail edition.");
        const auto entries = directory(input.fd);
        const fs::path target(dest), parent = target.parent_path();
        if (!target.is_absolute() || parent.empty())
            throw std::runtime_error("The app's private storage is unavailable.");
        fs::create_directories(parent);
        clean_stages(parent);
        for (const Entry &entry : entries)
            if (!entry.directory) {
                state.bytes_total += entry.size;
                ++state.files_total;
            }
        std::error_code error;
        const auto free = fs::space(parent, error).available;
        const auto required = state.bytes_total - image_size + (16u << 20);
        if (!error && free < required) {
            outcome.result = ImportResult::NoSpace;
            outcome.bytes_needed = required;
            outcome.bytes_free = free;
            return outcome;
        }
        std::string staging = (parent / ".montezuma-disc-XXXXXX").string();
        if (!mkdtemp(staging.data()))
            throw std::system_error(errno, std::generic_category(), "prepare private disc storage");
        Stage stage{staging};
        for (const Entry &entry : entries) {
            const fs::path out = stage.path / entry.path;
            if (entry.directory) {
                fs::create_directory(out);
                continue;
            }
            state.current = entry.path.string();
            const File file(open(out.c_str(), O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC,
                                 0600));
            if (file.fd < 0)
                throw std::system_error(errno, std::generic_category(), "create disc file");
            for (uint32_t off = 0; off < entry.size;) {
                const auto n = std::min<uint32_t>(buffer.size(), entry.size - off);
                read_at(input.fd, entry.offset + off, buffer.data(), n);
                write_all(file.fd, buffer.data(), n);
                off += n;
                state.bytes_done += n;
                report();
            }
            if (fchmod(file.fd, 0400) != 0 || fsync(file.fd) != 0)
                throw std::system_error(errno, std::generic_category(), "finish disc file");
            ++state.files_done;
            report();
        }
        struct stat after {};
        if (fstat(input.fd, &after) != 0 || before.st_size != after.st_size ||
            before.st_mtimespec.tv_sec != after.st_mtimespec.tv_sec ||
            before.st_mtimespec.tv_nsec != after.st_mtimespec.tv_nsec ||
            before.st_ctimespec.tv_sec != after.st_ctimespec.tv_sec ||
            before.st_ctimespec.tv_nsec != after.st_ctimespec.tv_nsec)
            throw BadImage("The image changed while it was being imported. Choose it again.");
        const std::string stamp = std::string(image_hash) + '\n';
        put_file(stage.path / stamp_name, stamp.data(), stamp.size());
        report();
        if (fs::exists(fs::symlink_status(target))) {
            if (!real_dir(target) || renamex_np(stage.path.c_str(), target.c_str(), RENAME_SWAP) != 0)
                throw std::runtime_error("The app could not replace its private disc copy.");
            // The old copy is now at the staging path and the guard removes it.
        } else {
            fs::rename(stage.path, target);
            stage.path.clear();
        }
        outcome.result = ImportResult::Done;
        outcome.files_copied = state.files_done;
    } catch (const Cancelled &) {
        outcome.result = ImportResult::Cancelled;
    } catch (const BadImage &error) {
        outcome.result = ImportResult::WrongVersion;
        outcome.error = error.what();
    } catch (const std::system_error &error) {
        outcome.error = error.what();
    } catch (const std::exception &error) {
        outcome.error = error.what();
    }
    return outcome;
}

} // namespace montezuma_ios
