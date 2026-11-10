# Edit touch controls without advancing the original game

On iPhone 17 Pro Simulator, iOS 26.5 (23F77), the normal ARM64 app at
`bb79f7c` let the original Temple continue while **Edit Layout** was open.
The original stage clock advanced 5.032 seconds and 287 ticks over a 5.033
second observation with the editor visible. The UIKit three-dot button also
covered the editor's Pause control in portrait.

The editor now holds the original guest clock, gameplay and audio and keeps
drawing and handling its own touches. Its pause reason overlaps with the
system pause, so returning from Home does not resume the game until the editor
closes. The editor toolbar owns the view until **Done**; the three-dot button
returns with the normal controls.

On the rebuilt app, XCTest opened the editor in original live Temple
(`t1`, `NGCAVE`, replay off), dragged Jump, visited Home, returned to the
still-open editor, and saved. The same original process advanced only to
the next tick after a 27.347-second wall gap, with 27.273 seconds excluded
from the raw guest clock. The first three resumed stage steps advanced
96 ms in total. The saved portrait layout kept Jump bound to Left Control
and changed its anchor and offsets. Pressing Jump at the saved location
raised Max 0.837 world units; the next Move worked and released normally.
The audit rejects an unadjusted raw game clock. The test restored the
disposable Simulator's original control layout afterward.

The [touch driver instructions](../../../../scripts/ios_ui/README.md) describe
the test plan and trace audit. The Xcode device Release build and Simulator
packages passed verification. Simulator UUID `83a7ce93-1567-3bae-b9e5-810c74c41cd5`;
unsigned device UUID `d64aebc1-af5c-3dac-95c6-54e4bf626900`. Apple M2/macOS
27.2; U.S. V1.29W ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.

Private logs, XCTest results, screen captures, and the saved test layout are
under `build/mobile/ios-layout-editor/`. Physical hardware remains unverified.
