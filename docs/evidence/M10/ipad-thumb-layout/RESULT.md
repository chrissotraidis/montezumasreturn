# iPad controls at the edges

The previous tablet preset put the yellow Look stick in the middle of the
picture. The new preset anchors both sticks to the lower safe-area corners.
The D-pad stays beside Move, and A/B/X/Y/Z sit above Look. All existing
GalaxyPad bindings are retained. In the original menus, the confirm button
sits closer to the corner to leave the campaign map controls accessible.

The bundled circles fit without overlap at Small, Default, and Large
control sizes, including a 600-point-wide tablet surface. The Simulator
and unsigned device package checks confirmed the updated layout and the
existing controller profile. This was a bundled layout change; no
physical device was tested.

On the iPad Air 11-inch (M4) Simulator, the original Temple registered
15 ticks with Move and Look held together. Jump, Punch, and Kick each
registered independently, and Start paused and resumed the same level.
Both sticks worked after rotating to the opposite landscape orientation.
Plan: `scripts/ios_ui/ipad-air-temple-hud.json`.

The private captures, guest trace, and package report are under
`build/mobile/thumb-layout/`.
