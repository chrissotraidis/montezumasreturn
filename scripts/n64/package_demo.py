#!/usr/bin/env python3
"""Package an existing verified demo for private review on another machine."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import tempfile
import zipfile

from demo_provenance import checkout_revision
from rom_order import little_endian_image

ROOT=Path(__file__).resolve().parents[2]
CONFIGURE='''from pathlib import Path
import sys
from playtest_profile import profile

folder=Path(sys.argv[1]).resolve()
for name in ("saves","screenshots"):
    (folder/name).mkdir(exist_ok=True)
settings=folder/"settings.bml"
content=settings.read_text() if settings.exists() else profile(folder)
lines=[]
in_paths=False
found=set()
for line in content.splitlines():
    if line and not line.startswith(" "):
        in_paths=line=="Paths"
    if in_paths:
        for key,directory in (("Saves","saves"),("Screenshots","screenshots")):
            if line.strip().startswith(key+":"):
                line="  "+key+": "+str(folder/directory)+"/"
                found.add(key)
    lines.append(line)
if found!={"Saves","Screenshots"}:
    raise SystemExit("Missing Paths entries; preserve or rename settings.bml and retry")
settings.write_text("\\n".join(lines)+"\\n")
'''
LAUNCHER='''#!/bin/bash
set -euo pipefail
review_dir="$(cd -- "$(dirname -- "$0")" && pwd -P)"
ares_bin="${MR64_ARES:-/Applications/ares.app/Contents/MacOS/ares}"
[[ -x "$ares_bin" ]] || { echo "Install ares, or set MR64_ARES to its executable."; exit 1; }
python3 "$review_dir/configure.py" "$review_dir"
cd "$review_dir"
exec /usr/bin/script -aq "$review_dir/session.log" "$ares_bin" --system "Nintendo 64" --settings-file "$review_dir/settings.bml" --no-file-prompt "$review_dir/Temple-Demo.z64"
'''
README='''TEMPLE N64 DEMO — PRIVATE REVIEW BUILD

Unzip this entire folder. On macOS, install ares and Python 3, then open
Launch Temple.command. The launcher creates settings and saves here, using
this machine's paths. Moving the folder preserves custom input mappings and
updates its save/screenshot paths next launch. Original user saves are excluded.

Enter opens the title menu. Arrows select, Space confirms, X goes back.
In play: arrows move/turn; Space jumps; Z punches; X kicks; Enter pauses.
Read Play Guide.txt for all controls and Verification.md for actual checks.

Both cartridge files contain the same Temple demo. Load Temple-Demo.z64
(big-endian) or Temple-Demo.n64 (little-endian) directly in a compatible N64 emulator
with 8 MiB RAM / Expansion Pak and controller port 1 configured. The tested
launcher uses ares v148 on macOS. See Verification.md for the emulator
versions and gameplay checks for this particular build.
Preview images are actual emulator captures; end-screen fixtures are not
included as proof of a new playthrough. Verification records the source Mac's
tests, not a manual run on the machine where you extracted this package.

The source and both Mac/N64 build paths are at:
https://github.com/chrissotraidis/montezumasreturn
docs/REVIEW_HANDOFF.md explains rebuilding and the separate source checkpoint.
This review bundle is for the private repository. Retail inputs and generated
game-bearing outputs stay out of Git.
'''

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('demo',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--screenshots',type=Path)
    args=parser.parse_args()
    if args.output.exists():raise SystemExit('Existing review archive preserved; use a fresh output path')
    manifest_bytes = (args.demo/'manifest.json').read_bytes()
    manifest = json.loads(manifest_bytes)
    rom=(args.demo/'Temple-Demo.z64').read_bytes()
    if len(rom)!=manifest['bytes'] or hashlib.sha256(rom).hexdigest()!=manifest['sha256']:
        raise SystemExit('ROM differs from its build manifest')
    entries={name:(args.demo/name).read_bytes() for name in (
        'Play Guide.txt','Verification.md','delivery.json')}
    entries['Temple-Demo.z64'] = rom
    entries['manifest.json'] = manifest_bytes
    entries['Temple-Demo.n64'] = little_endian_image(rom)
    if 'n64_sha256' in manifest:
        digest = hashlib.sha256(entries['Temple-Demo.n64']).hexdigest()
        if digest != manifest['n64_sha256']:
            raise SystemExit('Little-endian ROM differs from its build manifest')
    entries.update({'README.txt':README.encode(),
                    'Runtime and Font Notices.txt':(ROOT/'n64/REVIEW_NOTICES.txt').read_bytes(),'configure.py':CONFIGURE.encode(),
                    'Launch Temple.command':LAUNCHER.encode(),
                    'playtest_profile.py':(ROOT/'n64/tools/playtest_profile.py').read_bytes()})
    if manifest.get('render_mode') == 'rdp-compat':
        profile = args.demo / 'Temple-Demo.opt'
        if profile.is_file():
            entries[profile.name] = profile.read_bytes()
            entries['README.txt'] += (
                "\nThe ParaLLEl-N64 settings for this build are in Temple-Demo.opt. "
                "Install it in ParaLLEl N64 under RetroArch's Config directory and enable "
                "content-specific core options. Use the same base filename for the ROM and .opt file.\n"
            ).encode()
        entries['Launch Temple in RetroArch.command']=(ROOT/'scripts/n64/launch_parallel_demo.sh').read_bytes()
    if args.screenshots:
        for frame,name in [(0,'title'),(15,'main-menu'),(152,'pause'),(244,'controls'),(31,'gameplay')]:
            entries['previews/'+name+'.png']=(args.screenshots/f'frame-{frame}.png').read_bytes()
    entries['review-build.json']=(json.dumps({
        'rom_source':manifest['base_commit'],'rom_sha256':manifest['sha256'],
        'packaged_commit':checkout_revision(ROOT),
        'packager_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'file_sha256':{n:hashlib.sha256(b).hexdigest() for n,b in sorted(entries.items())},
        'scope':'Private standalone Temple demo review'},indent=2)+'\n').encode()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as folder:
        candidate = Path(folder) / 'review.zip'
        with zipfile.ZipFile(candidate,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
            for name,data in sorted(entries.items()):
                info=zipfile.ZipInfo('Temple-N64-Review/'+name,date_time=(2026,11,24,0,0,0))
                info.create_system=3;info.compress_type=zipfile.ZIP_DEFLATED
                info.external_attr=((0o100755 if name.endswith('.command') else 0o100644)<<16)
                archive.writestr(info,data)
        with zipfile.ZipFile(candidate) as archive:
            if any(archive.read('Temple-N64-Review/' + name) != data for name, data in entries.items()):
                raise ValueError('Review archive differs from its inputs')
        digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
        receipt = Path(folder) / 'checksum'
        receipt.write_text(digest + '  ' + args.output.name + '\n')
        sidecar = args.output.with_suffix(args.output.suffix + '.sha256')
        # Publish the ZIP last. An interrupted attempt can reuse its matching receipt.
        try:
            os.link(receipt, sidecar)
        except FileExistsError:
            if sidecar.read_bytes() != receipt.read_bytes():
                raise SystemExit('Existing checksum differs; use a fresh output path')
        os.link(candidate, args.output)
    print(str(args.output));print('SHA-256: '+digest)

if __name__=='__main__':main()
