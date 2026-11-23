#!/usr/bin/env bash
# Private interactive Temple candidate with isolated keyboard/audio/Pak setup.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
export PATH="$mr64_repo/local/n64/venv/bin:$PATH"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
out="$mr64_repo/build/n64/playtests/${1:?fresh playtest label}"
[[ ! -e $out ]] || { echo "Choose a fresh label: $out" >&2; exit 1; }
mkdir -p "$out/fs/t1"
git rev-parse HEAD > "$out/base-commit.txt"
git diff > "$out/worktree.diff"
bash scripts/n64/doctor.sh > "$out/doctor.log"
bash scripts/n64/assets.sh t1 > "$out/assets.log"
cp -R build/n64/fs/t1/. "$out/fs/t1/"
make -C n64/engine -j8 BUILD_DIR="$out/obj" FS_ROOT="$out/fs" n4_play.z64 > "$out/build.log" 2>&1
mv n64/engine/n4_play.z64 "$out/Montezumas-Return-Temple.z64"
python3 n64/tools/playtest_profile.py "$out"
python3 - "$out" "$mr64_ares" <<'PY'
from pathlib import Path
import hashlib,json,shlex,subprocess,sys
out=Path(sys.argv[1]);ares=sys.argv[2]
rom=out/'Montezumas-Return-Temple.z64'
files=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z','n64','scripts'],text=True).split('\0')
manifest={'scope':'Temple interactive polish candidate; owner playtest pending',
          'rom':rom.name,'bytes':rom.stat().st_size,'sha256':hashlib.sha256(rom.read_bytes()).hexdigest(),
          'source_sha256':{f:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in sorted(set(files)) if f and Path(f).is_file()}}
(out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
launcher='''#!/bin/bash
set -euo pipefail
playtest_dir="$(cd -- "$(dirname -- "$0")" && pwd -P)"
cd "$playtest_dir"
exec /usr/bin/script -aq "$playtest_dir/session.log" '''+shlex.quote(ares)+''' --system "Nintendo 64" --settings-file "$playtest_dir/settings.bml" --no-file-prompt "$playtest_dir/Montezumas-Return-Temple.z64"
'''
p=out/'Launch Temple.command';p.write_text(launcher);p.chmod(0o755)
(out/'Playtest Guide.txt').write_text('''TEMPLE — PRIVATE POLISH CANDIDATE

Open Launch Temple.command, then click the game window.
Enter opens the title menu or pauses. Space confirms; X goes back.
Choose Restart Temple in the pause menu and confirm it.

Arrow keys: forward/back and turn
A / D: strafe left/right
W / S: hold to look up/down; release returns to the automatic view
Space: jump / release rope
X: kick in play / back in menus
Z: punch
Enter: pause/resume
Q while paused: save to Controller Pak
E while paused: open load confirmation
Space after completion/game over: play again

The keyboard profile, audio, screenshots and saves are isolated in this folder.
For a physical controller, bind it in ares Settings > Input, Controller Port 1.
Quit ares normally to flush saves. Keep the saves folder between sessions.

The normal Temple route completes in automated tests. The opening fall,
look/release and drum views now follow the observed native camera behavior.
Room seams, sky and back-face rendering have also been corrected. The known
thin black edge in TREASURE is corrected in this candidate. Brief frame
hitches and other visual differences remain. Physical input, audio listening
and your full playthrough still need testing.

Keep earlier candidate folders: each candidate has separate settings and saves.
This candidate uses the same save format as candidates 16-18. Much older builds
that predate camera-state save support cannot read these records.

For each issue, note the room shown in the HUD, what you were doing, what
went wrong and whether it repeats. A screenshot or short recording helps.
''')
if (out/'fs/t1/scene-lights.bin').is_file():
    guide=out/'Playtest Guide.txt';text=guide.read_text()
    text=text.replace('This candidate uses the same save format as candidates 16-18. Much older builds\nthat predate camera-state save support cannot read these records.',
        'Start a new save when switching from a build without this lighting profile.\nCandidates 20 and earlier use a different profile; keep their folders to\ncontinue those saves with their original builds.')
    text=text.replace('The normal Temple route completes in automated tests. The opening fall,',
        'This experimental lighting candidate completes Temple in automated tests.\nThe WATERWAY ledge now retains its texture. Other visual differences and brief\nhitches remain; objects can still look different from the original.\nThe opening fall,')
    guide.write_text(text)
print(out/'Launch Temple.command')
PY
