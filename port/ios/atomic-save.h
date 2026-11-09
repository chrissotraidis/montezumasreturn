#pragma once

#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <fcntl.h>
#include <filesystem>
#include <memory>
#include <string>
#include <sys/stat.h>
#include <unistd.h>
#include <utility>

namespace monte_ios {

inline constexpr char save_staging_prefix[] = ".montezuma-guest-";

inline void discard_interrupted_saves(const std::string &profile) {
    namespace fs = std::filesystem;
    constexpr size_t prefix_size = sizeof save_staging_prefix - 1;
    std::error_code directory_error;
    for (fs::directory_iterator it(profile, directory_error), end;
         !directory_error && it != end; it.increment(directory_error)) {
        const std::string name = it->path().filename().string();
        if (name.size() != prefix_size + 6 || name.compare(0, prefix_size, save_staging_prefix))
            continue;
        std::error_code file_error;
        if (it->symlink_status(file_error).type() == fs::file_type::regular && !file_error)
            unlink(it->path().c_str());
    }
}

inline bool is_profile_save(const std::string &path, const std::string &profile) {
    namespace fs = std::filesystem;
    const fs::path target(path);
    if (profile.empty() || target.parent_path().lexically_normal() != fs::path(profile).lexically_normal())
        return false;
    std::string name = target.filename().string();
    for (char &c : name)
        if (c >= 'A' && c <= 'Z')
            c += 'a' - 'A';
    return name == "player.lst" || (name.size() == 12 && name.compare(8, 4, ".plr") == 0);
}

// Preserve the last closed retail save until the next one is flushed and can
// replace it in one filesystem operation. A discarded handle never publishes.
class AtomicSave {
public:
    enum class Open { New, Replace, Existing, OpenOrCreate, Truncate };

    static std::unique_ptr<AtomicSave> begin(const std::string &target, const std::string &source,
                                             Open mode, off_t offset = 0) {
        struct stat st{};
        const bool exists = lstat(source.c_str(), &st) == 0;
        if ((exists && (!S_ISREG(st.st_mode) || mode == Open::New)) ||
            (!exists && (errno != ENOENT || mode == Open::Existing || mode == Open::Truncate)))
            return nullptr;
        auto save = std::unique_ptr<AtomicSave>(new AtomicSave(target, mode == Open::New));
        std::string temporary = (std::filesystem::path(target).parent_path() /
                                 (std::string(save_staging_prefix) + "XXXXXX")).string();
        save->fd_ = mkstemp(temporary.data());
        if (save->fd_ < 0)
            return nullptr;
        save->temporary_ = std::move(temporary);
        if (exists && (mode == Open::Existing || mode == Open::OpenOrCreate) && !save->copy(source))
            return nullptr;
        if (lseek(save->fd_, offset, SEEK_SET) < 0)
            return nullptr;
        return save;
    }

    AtomicSave(const AtomicSave &) = delete;
    AtomicSave &operator=(const AtomicSave &) = delete;
    ~AtomicSave() {
        if (fd_ >= 0)
            close(fd_);
        if (!temporary_.empty())
            unlink(temporary_.c_str());
    }

    int fd() const { return fd_; }
    void fail() { failed_ = true; }

    bool flush() {
        int status;
        do {
            status = fsync(fd_);
        } while (status < 0 && errno == EINTR);
        if (status < 0)
            fail();
        return !failed_;
    }

    bool publish() {
        const bool ready = flush();
        const int closed = close(fd_);
        fd_ = -1;
        if (!ready || closed != 0)
            return false;
        if (exclusive_)
            return link(temporary_.c_str(), target_.c_str()) == 0;
        if (rename(temporary_.c_str(), target_.c_str()) != 0)
            return false;
        temporary_.clear();
        return true;
    }

private:
    AtomicSave(const std::string &target, bool exclusive) : target_(target), exclusive_(exclusive) {}

    bool copy(const std::string &source) {
        const int from = open(source.c_str(), O_RDONLY | O_NOFOLLOW);
        if (from < 0)
            return false;
        bool success = true;
        char bytes[4096];
        for (;;) {
            const ssize_t n = read(from, bytes, sizeof bytes);
            if (n < 0 && errno == EINTR)
                continue;
            if (n <= 0) {
                success = n == 0;
                break;
            }
            ssize_t at = 0;
            while (at < n) {
                const ssize_t written = write(fd_, bytes + at, n - at);
                if (written < 0 && errno == EINTR)
                    continue;
                if (written <= 0) {
                    success = false;
                    break;
                }
                at += written;
            }
            if (!success)
                break;
        }
        close(from);
        return success;
    }

    int fd_ = -1;
    std::string target_, temporary_;
    bool exclusive_, failed_ = false;
};

} // namespace monte_ios
