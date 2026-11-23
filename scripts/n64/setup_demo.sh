#!/usr/bin/env bash
# Restore pinned demo dependencies without translating the native game.
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/env.sh"
cd "$mr64_repo"
py="${MR64_PYTHON:-python3.13}"
"$py" -c 'import sys; assert sys.version_info >= (3,11)'
"$py" - <<'PY'
import hashlib,json,subprocess
from pathlib import Path
lock=json.loads(Path('third_party/deps.lock.json').read_text())
for key,dest in [('libdragon','ref/libdragon'),('tiny3d','ref/tiny3d'),('recomp-toolkit','local/tools/recomp-toolkit')]:
    dep=lock[key]; p=Path(dest)
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['git','clone','--no-checkout',dep['repository'],dest],check=True)
        subprocess.run(['git','-C',dest,'checkout','--detach',dep['revision']],check=True)
    actual=subprocess.check_output(['git','-C',dest,'rev-parse','HEAD'],text=True).strip()
    if actual != dep['revision']:
        raise SystemExit(f'{dest}: expected {dep["revision"]}, found {actual}; existing checkout preserved')
    print(f'{key}: {actual}')
for key,path in [('tiny-soundfont-n64-renderer','third_party/tsf/tsf.h'),('generaluser-gs-n64-renderer','third_party/soundfonts/generaluser-gs/GeneralUser-GS.sf2')]:
    p=Path('local/tools/recomp-toolkit')/path
    if hashlib.sha256(p.read_bytes()).hexdigest() != lock[key]['sha256']:
        raise SystemExit(f'Unexpected dependency hash: {p}')
PY
if [[ ! -x local/n64/venv/bin/python ]]; then "$py" -m venv local/n64/venv; fi
local/n64/venv/bin/python -m pip install Pillow
echo 'Pinned sources and Python ready. Follow docs/N64_DEMO.md to install the N64 SDK.'
