#pragma once

#include "host/launcher/launcher.h"

namespace montezuma_ios {

// Authenticates the pinned image and installs its original ISO9660 tree.
launcher::ImportOutcome import_disc(
    const std::string &image, const std::string &dest,
    const std::function<bool(const launcher::Progress &)> &progress);

// `root` is the private optical tree, not the DATA directory.
launcher::Status inspect_disc(const launcher::Spec &spec, const std::string &root);

bool import_saves(const std::string &path, const std::string &profile, std::string *error);
bool export_saves(const std::string &profile, const std::string &path, std::string *error);

inline constexpr const char *volume_label = "MONTEZUMA";

} // namespace montezuma_ios
