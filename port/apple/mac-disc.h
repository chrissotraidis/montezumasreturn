#pragma once

// Before the game path is resolved: unless a launcher script already mounted
// the disc, find or ask for the player's ISO, mount it read-only and point the
// host at it.
void montezuma_mac_disc_prepare();
// The next start asks for the disc again.
void montezuma_mac_disc_forget();
