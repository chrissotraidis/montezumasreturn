#include "disc.h"
#include "third_party/miniz/miniz.h"

#include <algorithm>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fcntl.h>
#include <map>
#include <set>
#include <stdexcept>
#include <sys/stat.h>
#include <unistd.h>

namespace montezuma_ios {
namespace {
namespace fs = std::filesystem;
constexpr size_t save_bytes = 0x982;
constexpr size_t max_list_bytes = 4096;
constexpr size_t max_players = 64;
constexpr size_t max_zip_bytes = 1u << 20;
using Files = std::map<std::string, std::string>;

struct Player {
    std::string name;
    bool selected;
};

std::string fold(std::string s) {
    for (char &c : s)
        if ('A' <= c && c <= 'Z')
            c += 'a' - 'A';
    return s;
}

bool name_char(char c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') ||
           c == ' ' || c == '_' || c == '-';
}

bool save_name(const std::string &name) {
    return name.size() == 12 && fold(name.substr(8)) == ".plr" &&
           std::all_of(name.begin(), name.begin() + 8, name_char);
}

std::string player_file(std::string name) {
    name.resize(8, '_');
    return fold(name) + ".plr";
}

void check_save(const std::string &data) {
    if (data.size() != save_bytes || static_cast<unsigned char>(data[0]) > 9 ||
        data[1] || data[2] || data[3])
        throw std::runtime_error("A player file is not a supported V1.29 save.");
}

std::vector<Player> read_players(const std::string &list) {
    if (list.size() > max_list_bytes)
        throw std::runtime_error("The player list is too large.");
    std::vector<Player> players;
    std::set<std::string> names;
    bool selected = false;
    for (size_t start = 0; start < list.size();) {
        const size_t end = list.find('\n', start);
        std::string line = list.substr(start, end - start);
        start = end == std::string::npos ? list.size() : end + 1;
        if (!line.empty() && line.back() == '\r')
            line.pop_back();
        if (line.empty())
            continue;
        const bool current = line.back() == '*';
        if (current)
            line.pop_back();
        if (line.empty() || line.size() > 32 || players.size() >= max_players ||
            !std::all_of(line.begin(), line.end(), name_char) ||
            (current && selected) || !names.insert(player_file(line)).second)
            throw std::runtime_error("The retail player list is invalid.");
        selected |= current;
        players.push_back({std::move(line), current});
    }
    return players;
}

std::string read_file(const fs::path &path, size_t limit) {
    const int fd = open(path.c_str(), O_RDONLY | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK);
    if (fd < 0)
        throw std::runtime_error("Could not open " + path.filename().string() + '.');
    FILE *file = fdopen(fd, "rb");
    if (!file) {
        close(fd);
        throw std::runtime_error("Could not read a player file.");
    }
    const std::unique_ptr<FILE, decltype(&fclose)> owner(file, fclose);
    struct stat st {};
    if (fstat(fd, &st) || !S_ISREG(st.st_mode) || uint64_t(st.st_size) > limit)
        throw std::runtime_error("A player file has an invalid size.");
    std::string data(static_cast<size_t>(st.st_size), '\0');
    if (fread(data.data(), 1, data.size(), file) != data.size() || fgetc(file) != EOF || ferror(file))
        throw std::runtime_error("Could not read a complete player file.");
    return data;
}

Files load_zip(const std::string &path) {
    const std::string bytes = read_file(path, max_zip_bytes);
    mz_zip_archive zip{};
    if (!mz_zip_reader_init_mem(&zip, bytes.data(), bytes.size(), 0))
        throw std::runtime_error("Choose a ZIP containing player.lst and its retail .plr files.");
    const std::unique_ptr<mz_zip_archive, decltype(&mz_zip_reader_end)> owner(&zip, mz_zip_reader_end);
    const mz_uint count = mz_zip_reader_get_num_files(&zip);
    if (count > max_players + 1)
        throw std::runtime_error("The save ZIP contains too many files.");
    Files files;
    for (mz_uint i = 0; i < count; ++i) {
        mz_zip_archive_file_stat info;
        char filename[24];
        const auto name_size = mz_zip_reader_get_filename(&zip, i, filename, sizeof filename);
        if (name_size < 2 || name_size > sizeof filename ||
            !mz_zip_reader_file_stat(&zip, i, &info) || info.m_is_directory ||
            ((info.m_external_attr >> 16 & S_IFMT) != 0 &&
             (info.m_external_attr >> 16 & S_IFMT) != S_IFREG))
            throw std::runtime_error("The save ZIP contains an unsupported entry.");
        const std::string name(filename, name_size - 1);
        const std::string key = fold(name);
        const bool list = key == "player.lst";
        if ((!list && !save_name(name)) || (list && info.m_uncomp_size > max_list_bytes) ||
            (!list && info.m_uncomp_size != save_bytes) || files.count(key))
            throw std::runtime_error("Only player.lst and unique, retail .plr files belong in the ZIP.");
        std::string data(static_cast<size_t>(info.m_uncomp_size), '\0');
        if (!mz_zip_reader_extract_to_mem(&zip, i, data.data(), data.size(), 0))
            throw std::runtime_error("The save ZIP contains a damaged entry.");
        if (!list)
            check_save(data);
        files.emplace(key, std::move(data));
    }
    return files;
}

std::vector<Player> validate_files(const Files &files) {
    const auto list = files.find("player.lst");
    if (list == files.end())
        throw std::runtime_error("The save ZIP is missing player.lst.");
    auto players = read_players(list->second);
    if (players.empty() || players.size() + 1 != files.size())
        throw std::runtime_error("The save ZIP must contain a .plr file for every listed player.");
    for (const Player &p : players)
        if (!files.count(player_file(p.name)))
            throw std::runtime_error("The save ZIP is missing " + player_file(p.name) + '.');
    return players;
}

std::map<std::string, fs::path> available(const fs::path &profile) {
    std::map<std::string, fs::path> found;
    for (const auto &entry : fs::directory_iterator(profile)) {
        const std::string name = entry.path().filename().string(), key = fold(name);
        if (key != "player.lst" && !save_name(name))
            continue;
        if (!fs::is_regular_file(entry.symlink_status()) || !found.emplace(key, entry.path()).second)
            throw std::runtime_error("A conflicting or non-regular player file already exists.");
    }
    return found;
}

void write_atomic(const fs::path &target, const void *bytes, size_t size) {
    std::string part = (target.parent_path() / ".montezuma-save-XXXXXX").string();
    int fd = mkstemp(part.data());
    if (fd < 0)
        throw std::runtime_error("Could not prepare a private save file.");
    FILE *file = fdopen(fd, "wb");
    if (!file) {
        close(fd);
        unlink(part.c_str());
        throw std::runtime_error("Could not open a private save file.");
    }
    const bool written = fwrite(bytes, 1, size, file) == size && fflush(file) == 0 && fsync(fd) == 0;
    if (fclose(file) || !written || rename(part.c_str(), target.c_str())) {
        unlink(part.c_str());
        throw std::runtime_error("Could not finish writing a player file.");
    }
}

} // namespace

bool import_saves(const std::string &path, const std::string &profile, std::string *error) {
    try {
        const Files files = load_zip(path);
        auto players = validate_files(files);
        const auto existing = available(profile);
        const auto list = existing.find("player.lst");
        if (list != existing.end()) {
            for (const Player &p : read_players(read_file(list->second, max_list_bytes)))
                if (!files.count(player_file(p.name)))
                    players.push_back({p.name, false});
        }
        if (players.size() > max_players)
            throw std::runtime_error("There are too many players after importing this ZIP.");
        std::string merged;
        for (const auto &p : players)
            merged += p.name + (p.selected ? "*\r\n" : "\r\n");
        for (const auto &[key, data] : files) {
            if (key == "player.lst")
                continue;
            const auto it = existing.find(key);
            const fs::path target = it != existing.end() ? it->second : fs::path(profile) / key;
            write_atomic(target, data.data(), data.size());
        }
        const fs::path target = list != existing.end() ? list->second : fs::path(profile) / "player.lst";
        write_atomic(target, merged.data(), merged.size());
        return true;
    } catch (const std::exception &exc) {
        if (error)
            *error = exc.what();
        return false;
    }
}

bool export_saves(const std::string &profile, const std::string &path, std::string *error) {
    try {
        const auto files = available(profile);
        const auto list = files.find("player.lst");
        if (list == files.end())
            throw std::runtime_error("There are no players to export yet.");
        const std::string contents = read_file(list->second, max_list_bytes);
        const auto players = read_players(contents);
        if (players.empty())
            throw std::runtime_error("There are no players to export yet.");
        mz_zip_archive zip{};
        if (!mz_zip_writer_init_heap(&zip, 0, 4096))
            throw std::runtime_error("Could not create a save ZIP.");
        const std::unique_ptr<mz_zip_archive, decltype(&mz_zip_writer_end)> owner(&zip, mz_zip_writer_end);
        auto add = [&](const std::string &name, const std::string &data) {
            if (!mz_zip_writer_add_mem(&zip, name.c_str(), data.data(), data.size(), MZ_BEST_SPEED))
                throw std::runtime_error("Could not add a player file to the ZIP.");
        };
        add("player.lst", contents);
        for (const Player &p : players) {
            const std::string name = player_file(p.name);
            const auto f = files.find(name);
            if (f == files.end())
                throw std::runtime_error("The profile is missing " + name + '.');
            const std::string data = read_file(f->second, save_bytes);
            check_save(data);
            add(name, data);
        }
        void *data = nullptr;
        size_t size = 0;
        if (!mz_zip_writer_finalize_heap_archive(&zip, &data, &size))
            throw std::runtime_error("Could not finish the save ZIP.");
        const std::unique_ptr<void, decltype(&mz_free)> archive(data, mz_free);
        write_atomic(path, data, size);
        return true;
    } catch (const std::exception &exc) {
        if (error)
            *error = exc.what();
        return false;
    }
}

} // namespace montezuma_ios
