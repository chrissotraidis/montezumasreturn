# Temple framebuffer history investigation

22 November 2026, candidate-18 engine source `bddb7fa`, merged main `6ee296b`.
Diagnostic evidence only: no production renderer, assets, save format or owner
package changes at this checkpoint. Candidate 18 was the playtest build. Full
N5 stays open.

The subsequent [implementation and runtime checks](../temple-history-rendering/RESULT.md)
record the selected method and current delivery boundary.

## What the original retains

The [earlier coverage control](../temple-native-coverage/RESULT.md) established
that world drawing leaves the known TREASURE edge uncovered at the matched
camera. A marker inserted before world drawing cannot establish how the next
frame is initialized. This experiment tests that separate question.

Private root: `build/n64/diagnostics/temple-background-native-20261122-2`.
The private original-derived renderer uses the same supported 640×480 setting
and render-only camera override as the earlier control. Camera globals and
cached matrices are restored after drawing. Player state, logic and controller
input are not injected. Original inputs and audited extraction stay untouched.

After world drawing, eight framebuffer samples are read and then replaced by
varying palette-index markers for 256 renders. The next render's values are
compared with both the immediately preceding markers and the last markers at
the same framebuffer address. There are **2,048 observations** and exactly one
observed framebuffer base. Five samples preserve the preceding marker on
**255 of 255** subsequent renders each. Three samples are redrawn to constant
world colors; their one marker match each is an accidental palette-value
equality. This establishes actual immediate-frame retention at the five tested
uncovered locations, rather than assuming it from a pre-draw marker.

The wrapper exits 0 after the original earned-exit/profile verifier passes.
All **26,110** state rows match the accepted native control in every field except
wall-clock elapsed time; controller-key recordings are byte-identical. The last
row has SEEYA, state 4, exit flag 1, 12,700 points, eight treasures and two lives.
`report.json` records the earlier controller-stop row, so the authored finish
claim comes from the subsequent trace and fixture verifier. The configured
1,200-second wall cap posts the host close after gameplay has finished; the
accepted guest ExitProcess(2) shutdown path reports no undeliverable calls.
The actual frame-54540 image and enlarged sample strip were inspected.

An earlier attempt in `temple-background-20261122-1/native-history` stops at
SouthBridge because its reactive route omitted the required bridge observer.
It is preserved as a failed setup, without a history or full-route pass.

## Actual N64 controls

All controls use frozen private source and actual RDP framebuffer captures.
Static and moving-camera controls intentionally omit objects/sky; their other
uncovered pixels are not evidence of additional production holes.

| Private diagnostic | Result and limit |
| --- | --- |
| `temple-background-20261122-1` | Twelve static world-only frames. Simply skipping the clear alternates red/green at all 29 known gap pixels as buffers rotate. Copying the immediate previous frame before geometry, or drawing it at far depth afterward, preserves history without changing nonblack control pixels in this static scene. |
| `temple-background-motion-20261122-1` | Eight camera poses, four treatments, 32 captures. Paired black/green clears classify uncovered pixels. Both history methods preserve every covered pixel and match previous-frame color at every uncovered pixel; the two methods are pixel-identical here. No gameplay/performance claim. |
| `temple-background-route-20261122-1` | Full ordinary Temple replay with history copied before drawing. All 26,529 states match; earned exit and clean audio counters pass. All 529 retained images are compared. The known frame-13513 gap changes exactly 29 pixels to retained scene colors, with zero other changes in that image. Another 21 images have 105 changed pixels outside clear-color coverage. This is not an acceptance pass for a change restricted to uncovered pixels. |
| `temple-background-depth-20261122-1` | Far-depth history after world/objects and before HUD, 2,000 ordinary input samples. All 2,001 states match; all 53 retained images are exactly identical to candidate 18; audio counters pass. This prefix has no known gap and does not establish full-route rendering or production timing. |

The route comparison, gap enlargement, four representative edge comparisons,
and static/moving contact sheets were visually inspected. Tiny3D enables
AA_STANDARD, whose blender can read existing framebuffer color. This supplies
a plausible explanation for the pre-draw method's edge changes, not a separate
measurement proving their cause. Removing antialiasing is not part of the fix.

## Remaining decision

The next gate measures far-depth history in the production pipeline, with
completed-frame timing, memory, audio and retained captures. Then check the
full affected visual route, including the known gap. A working static history
control does not prove gameplay buffer lifetime, performance or every local
deadline. No new candidate is delivered from these diagnostic results alone.

The first private production setup, `temple-background-depth-av-20261122-1`,
fails because the owner playtest filesystem omits the automated replay file.
Both the setup exception and missing-file ROM assertion are retained; its
owned emulator terminates and no performance result is claimed. Fresh attempt
`temple-background-depth-av-20261122-2` adds the exact accepted controller
recording to its private filesystem. Its acceptance remains pending here.

Framebuffer retention explains this specific source-edge presentation issue.
It does not excuse other texture overlap, popping or missing coverage, and
does not justify extending invented floor geometry. Physical controls,
listening, GUI save/load, owner acceptance and the full-game gates remain open.
