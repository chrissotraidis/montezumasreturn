# Touch swimming in the original Dragonfly Dungeon

The normal ARM64 app used the original U.S. V1.29W Files import on iPhone
17 Pro Simulator, iOS 26.5. The ISO SHA-256 was
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
The test used the original `-wwater.wpr water` direct start with replay
off. It tests touch swimming independently of the earned campaign.

The original opening fall landed Max in the HICHAIR pool. Pressing the
bottom of Move delivered the original Down scan `d0` and aimed him upward
from −1.515 to 1.571 radians. Holding Jump delivered the original Ctrl
scan `1d` and raised him 6.428 world units. At tick 818 the engine switched
to its surface swim state and restored the air meter from 79% to 100%.
Both inputs cleared on release and all three lives remained. The audit
rejected the initial attempt, whose touches arrived after a respawn.

The three-dot menu's Control Guide now explains that the top of Move aims
down, the bottom aims up, and holding Jump propels Max underwater. The
final test opened the actual guide, captured the visible instructions, and
closed the game through Stop Game. All 154 imported files and both original
profile files matched afterward.

The Simulator executable UUID was `878f2c8e-b279-3b44-9048-3c68248a4be7`.
The unsigned device SDK executable UUID was
`d116f558-7f0a-30a4-86de-fe0e3f01f96c`; both packages passed inspection.
The [touch test guide](../../../../scripts/ios_ui/README.md) describes the
repeatable launch and trace audit. Private traces and screenshots are in
`build/mobile/current-clean-repro/ios-dragonfly-touch/`. Physical-device
validation remains open.
