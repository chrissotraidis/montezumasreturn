#include "disc.h"

#include <iostream>

int main(int argc, char **argv) {
    if (argc != 4)
        return 2;
    const std::string operation = argv[1];
    launcher::Spec spec;
    spec.executable = "wmonte.exe";
    spec.sha256 = "14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b";
    if (operation == "inspect") {
        const auto status = montezuma_ios::inspect_disc(spec, argv[2]);
        const std::string expected = argv[3];
        if (expected == "ready")
            return status.state == launcher::State::Ready ? 0 : 1;
        if (expected == "wrong-version")
            return status.state == launcher::State::WrongVersion ? 0 : 1;
        return status.state == launcher::State::Incomplete && !status.missing.empty() &&
                       status.missing.front() == expected ? 0 : 1;
    }
    if (operation == "disc" || operation == "cancel") {
        const auto outcome = montezuma_ios::import_disc(argv[2], argv[3], [&](const auto &progress) {
            return operation != "cancel" || progress.files_done < 2;
        });
        if (operation == "cancel")
            return outcome.result == launcher::ImportResult::Cancelled ? 0 : 1;
        if (outcome.result != launcher::ImportResult::Done) {
            std::cerr << outcome.error << '\n';
            return 1;
        }
        return montezuma_ios::inspect_disc(spec, argv[3]).state == launcher::State::Ready ? 0 : 1;
    }
    std::string error;
    const bool ok = operation == "import-saves" ? montezuma_ios::import_saves(argv[2], argv[3], &error)
                  : operation == "export-saves" ? montezuma_ios::export_saves(argv[2], argv[3], &error)
                  : false;
    if (!ok)
        std::cerr << error << '\n';
    return ok ? 0 : 1;
}
