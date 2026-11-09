#include "atomic-save.h"

#include <csignal>
#include <cstring>

int main(int argc, char **argv) {
    using Save = monte_ios::AtomicSave;
    if (argc != 3)
        return 2;
    const std::string target = argv[1], action = argv[2];
    if (action == "recover") {
        monte_ios::discard_interrupted_saves(std::filesystem::path(target).parent_path().string());
        return 0;
    }
    const bool update = action == "update";
    auto save = Save::begin(target, target, update ? Save::Open::Existing : Save::Open::Replace,
                            update ? 2 : 0);
    if (!save)
        return 3;
    const char *bytes = update ? "Z" : "replacement";
    const size_t length = std::strlen(bytes);
    if (write(save->fd(), bytes, length) != static_cast<ssize_t>(length))
        return 4;
    if (action == "interrupt") {
        if (!save->flush())
            return 5;
        puts("replacement staged and flushed");
        fflush(stdout);
        kill(getpid(), SIGKILL);
        return 6;
    }
    if (action == "failed") {
        save->fail();
        return save->publish() ? 7 : 0;
    }
    return save->publish() ? 0 : 8;
}
