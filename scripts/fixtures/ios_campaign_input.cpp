// Linked only into the private iOS campaign verifier. Drives ordinary keys
// before the original gameplay update, at the same seam as the Mac fixture.
#include "adapters.h"
#include "disc.h"
#include "game_config.h"
#include "host/boot.h"
#include "host/input_gate.h"
#include "platform/os.h"
#include "runtime/win_path.h"

#include <array>
#include <charconv>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string_view>
#include <vector>
#include <unistd.h>

extern "C" void montezuma_fixture_original_tick(X86 *c);
void montezuma_fixture_original_script_tick(uint32_t presents);
int montezuma_fixture_original_main();

namespace {
struct Key {
    std::string_view name;
    uint16_t code;
};
constexpr std::array<Key, 11> keys{{{"up", 0x7e}, {"down", 0x7d}, {"left", 0x7b},
    {"right", 0x7c}, {"ctrl", 0x3b}, {"shift", 0x38}, {"space", 0x31},
    {"z", 0x06}, {"x", 0x07}, {"pageup", 0x74}, {"pagedown", 0x79}}};
constexpr unsigned stop = 0x80000000u;

struct Transition {
    uint32_t tick;
    unsigned mask;
    std::string held;
};
std::vector<Transition> route;
size_t next;
uint32_t sequence;
unsigned held;
bool finished;
FILE *observed;
const char *close_file;

bool number(std::string_view text, uint32_t *value) {
    const auto r = std::from_chars(text.data(), text.data() + text.size(), *value);
    return r.ec == std::errc{} && r.ptr == text.data() + text.size();
}

bool input_mask(std::string_view text, unsigned *mask) {
    *mask = 0;
    if (text == "stop") {
        *mask = stop;
        return true;
    }
    while (!text.empty()) {
        const auto end = text.find(':');
        size_t i = 0;
        while (i < keys.size() && keys[i].name != text.substr(0, end))
            ++i;
        if (i == keys.size() || (*mask & (1u << i)))
            return false;
        *mask |= 1u << i;
        if (end == text.npos)
            break;
        text.remove_prefix(end + 1);
        if (text.empty())
            return false;
    }
    return true;
}

bool load_route(const char *path) {
    std::ifstream file(path);
    std::string line;
    if (!std::getline(file, line) || (line != "sequence,prior_tick,held_for_next_tick" &&
                                     line != "sequence,prior_tick,held_for_next_tick\r"))
        return false;
    while (std::getline(file, line)) {
        if (!line.empty() && line.back() == '\r')
            line.pop_back();
        const std::string_view row(line);
        const auto first = row.find(',');
        const auto second = first == row.npos ? row.npos : row.find(',', first + 1);
        uint32_t count, tick;
        unsigned mask;
        if (second == row.npos || !number(row.substr(0, first), &count) || !count ||
            !number(row.substr(first + 1, second - first - 1), &tick) || count - 1 != tick ||
            !input_mask(row.substr(second + 1), &mask) ||
            (route.empty() ? tick != 0 || mask != 0 : tick <= route.back().tick ||
                route.back().mask == stop || mask == route.back().mask))
            return false;
        route.push_back({tick, mask, std::string(row.substr(second + 1))});
    }
    return !file.bad() && !route.empty() && route.back().mask == stop;
}

void set_keys(unsigned mask) {
    for (size_t i = 0; i < keys.size(); ++i)
        if ((held & (1u << i)) && !(mask & (1u << i)))
            host_key_event(keys[i].code, false, 0);
    for (size_t i = 0; i < keys.size(); ++i)
        if (!(held & (1u << i)) && (mask & (1u << i)))
            host_key_event(keys[i].code, true, 0);
    held = mask;
}
} // namespace

extern "C" void montezuma_trace_gameplay_tick(X86 *c) {
    if (!finished) {
        const uint32_t tick = rd32(0x00714b58u);
        if (tick != sequence++) {
            fprintf(stderr, "[campaign-input] unexpected original tick %u (expected %u)\n",
                    tick, sequence - 1);
            finished = true;
            set_keys(0);
            boot_request_close("campaign input tick mismatch");
        } else if (next < route.size() && route[next].tick == tick) {
            const auto &step = route[next++];
            set_keys(step.mask == stop ? 0 : step.mask);
            fprintf(observed, "%u,%u,%s\r\n", sequence, tick, step.held.c_str());
            if (step.mask == stop) {
                finished = true;
                printf("[campaign-input] released at original tick %u\n", tick);
                fflush(stdout);
            }
        }
    }
    montezuma_fixture_original_tick(c);
}

void host_input_script_tick(uint32_t presents) {
    montezuma_fixture_original_script_tick(presents);
    // STOP releases keys. The runner signals close only after the game has
    // recorded its result and, on Halls, finished the original finale.
    static uint64_t check_after;
    const uint64_t now = os_monotonic_ns();
    if (finished && !boot_close_requested() && now >= check_after) {
        check_after = now + 100000000;
        if (access(close_file, F_OK) == 0)
            boot_request_close("original campaign result captured");
    }
}

int main() {
    const char *disc = getenv("MONTE_IOS_DISC");
    const char *input = getenv("MONTE_IOS_KEYS");
    const char *output = getenv("MONTE_IOS_KEYS_LOG");
    close_file = getenv("MONTE_IOS_CLOSE_FILE");
    launcher::Spec spec;
    spec.executable = RECOMP_EXECUTABLE;
    spec.sha256 = RECOMP_EXE_SHA256;
    if (!disc || !input || !output || !close_file || !*close_file ||
        montezuma_ios::inspect_disc(spec, disc).state != launcher::State::Ready ||
        !load_route(input) || !(observed = fopen(output, "wx"))) {
        fputs("[campaign-input] expected verified disc, keyboard route and new output\n", stderr);
        return 2;
    }
    setvbuf(observed, nullptr, _IOLBF, 0);
    fputs("sequence,prior_tick,held_for_next_tick\r\n", observed);
    win_path_set_imported_optical(disc, montezuma_ios::volume_label);
    const int code = montezuma_fixture_original_main();
    fclose(observed);
    return code;
}
