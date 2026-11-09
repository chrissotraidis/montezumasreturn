// Private relink only. The production app never compiles this input fixture.
#include "adapters.h"
#include "host/boot.h"
#include "host/input_gate.h"

#include <arpa/inet.h>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

extern "C" void montezuma_fixture_original_tick(X86 *c);

namespace {

// Wire bit order is shared with KEYS in verify_native_feedback.py.
constexpr uint16_t mac_keys[] = {0x7e, 0x7d, 0x7b, 0x7c, 0x3b, 0x38, 0x31, 0x06, 0x07, 0x74, 0x79};
constexpr unsigned key_count = sizeof(mac_keys) / sizeof(mac_keys[0]);
constexpr uint32_t key_mask = (1u << key_count) - 1u;
constexpr uint32_t stop = 0x80000000u;

int connection = -1;
uint32_t held;
uint32_t sequence;
bool attempted;

void set_keys(uint32_t keys) {
    for (unsigned i = 0; i < key_count; ++i) {
        const uint32_t bit = 1u << i;
        if ((held & bit) && !(keys & bit))
            host_key_event(mac_keys[i], false, 0);
    }
    for (unsigned i = 0; i < key_count; ++i) {
        const uint32_t bit = 1u << i;
        if (!(held & bit) && (keys & bit))
            host_key_event(mac_keys[i], true, 0);
    }
    held = keys;
}

void disconnect(const char *reason) {
    set_keys(0);
    if (connection >= 0)
        close(connection);
    connection = -1;
    if (reason) {
        fprintf(stderr, "[feedback-fixture] %s\n", reason);
        boot_request_close("feedback controller disconnected");
    }
}

void connect_once() {
    attempted = true;
    const char *path = getenv("MONTE_FEEDBACK_SOCKET");
    if (!path || !*path)
        return;
    sockaddr_un address{};
    address.sun_family = AF_UNIX;
    if (strlen(path) >= sizeof(address.sun_path)) {
        disconnect("socket path is too long");
        return;
    }
    strcpy(address.sun_path, path);
    connection = socket(AF_UNIX, SOCK_STREAM, 0);
    const int one = 1;
    long timeout_seconds = 1;
    // Allow a local headless diagnostic to wait for a revised keyboard
    // route. The ordinary test still fails promptly on a lost controller.
    if (const char *value = getenv("MONTE_FEEDBACK_TIMEOUT")) {
        char *end = nullptr;
        const long requested = strtol(value, &end, 10);
        if (end != value && *end == '\0' && requested > 0 && requested <= 180)
            timeout_seconds = requested;
    }
    const timeval timeout{timeout_seconds, 0};
    if (connection < 0 ||
        setsockopt(connection, SOL_SOCKET, SO_NOSIGPIPE, &one, sizeof(one)) ||
        setsockopt(connection, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout)) ||
        setsockopt(connection, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout)) ||
        connect(connection, reinterpret_cast<sockaddr *>(&address), sizeof(address)))
        disconnect("could not open the private controller socket");
}

bool transfer(void *data, size_t size, bool sending) {
    auto *bytes = static_cast<unsigned char *>(data);
    while (size) {
        const ssize_t n = sending ? send(connection, bytes, size, 0) :
                                    recv(connection, bytes, size, 0);
        if (n < 0 && errno == EINTR)
            continue;
        if (n <= 0)
            return false;
        bytes += n;
        size -= static_cast<size_t>(n);
    }
    return true;
}

void feedback() {
    if (!attempted)
        connect_once();
    if (connection < 0)
        return;
    // A request names the last finished original tick. Its CSV rows are
    // already flushed. The reply selects held keys for the next real update.
    uint32_t request[] = {htonl(++sequence), htonl(rd32(0x00714b58u))};
    uint32_t reply[2];
    if (!transfer(request, sizeof(request), true) || !transfer(reply, sizeof(reply), false)) {
        disconnect("controller disconnected or timed out");
        return;
    }
    const uint32_t keys = ntohl(reply[1]);
    if (reply[0] != request[0] || (keys != stop && (keys & ~key_mask))) {
        disconnect("invalid controller reply");
    } else if (keys == stop) {
        disconnect(nullptr);
        const char *close = getenv("MONTE_FEEDBACK_CLOSE_ON_STOP");
        if (close && strcmp(close, "1") == 0)
            boot_request_close("feedback route complete");
    } else {
        set_keys(keys);
    }
}

} // namespace

extern "C" void montezuma_trace_gameplay_tick(X86 *c) {
    feedback();
    montezuma_fixture_original_tick(c);
}
