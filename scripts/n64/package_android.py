"""Bundle the private Temple and full campaign compatibility builds for Android."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

from rom_order import little_endian_image


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/n64/overlay"))
import harkinian_overlay  # noqa: E402
import harkinian_fz_skin  # noqa: E402

OVERLAY_FOLDER = "Touch Overlay"


def overlay_files():
    """The Harkinian Pad style touch overlay, generated from source."""
    with tempfile.TemporaryDirectory() as scratch:
        base = Path(scratch)
        harkinian_overlay.write(base)
        return {f"{OVERLAY_FOLDER}/{path.relative_to(base).as_posix()}": path.read_bytes()
                for path in sorted(base.rglob("*")) if path.is_file()}


def fz_skin_bytes():
    """The Harkinian Pad style touchscreen skin ZIP for M64Plus FZ."""
    with tempfile.TemporaryDirectory() as scratch:
        path = Path(scratch) / "skin.zip"
        harkinian_fz_skin.write(path)
        return path.read_bytes()


def package(temple, campaign, output, fz=None, fz_temple=None):
    options = subprocess.check_output(["bash", ROOT / "scripts/n64/launch_parallel_demo.sh", "--print-core-options"])
    files = {}
    for folder, big, little, name in (
        (temple, "Temple-Demo.z64", "Temple-Demo", "Temple-Demo-ParaLLEl"),
        (campaign, "n5_campaign_play.z64", "Campaign-Entry", "Full-Campaign-ParaLLEl"),
    ):
        profile = (folder / (little + ".opt")).read_bytes()
        rom = (folder / (little + ".n64")).read_bytes()
        if profile != options:
            raise ValueError(f"unexpected ParaLLEl core options in {folder}")
        if rom != little_endian_image((folder / big).read_bytes()):
            raise ValueError(f"cartridge byte orders differ in {folder}")
        files[name + ".n64"] = rom
        files[name + ".opt"] = profile
    files["Android Play Guide.txt"] = (ROOT / "n64/ANDROID_PLAY_GUIDE.txt").read_bytes()
    files["Runtime and Font Notices.txt"] = (ROOT / "n64/REVIEW_NOTICES.txt").read_bytes()
    files.update(overlay_files())
    if fz is not None:
        # The separate M64Plus FZ cartridge from scripts/n64/fz_campaign.sh.
        files["FZ/Campaign-FZ.z64"] = (fz / "Campaign-FZ.z64").read_bytes()
    if fz_temple is not None:
        # The standalone Temple for FZ from scripts/n64/fz_temple.sh.
        files["FZ/Temple-FZ.z64"] = (fz_temple / "Temple-FZ.z64").read_bytes()
    if fz is not None or fz_temple is not None:
        # FZ lets players pick an image for homebrew missing from its gallery.
        files["FZ/Montezuma-Campaign-FZ.png"] = (campaign / "converted/t1/menu/title.png").read_bytes()
        files["FZ/Harkinian Pad FZ Skin.zip"] = fz_skin_bytes()
    files["SHA256SUMS.txt"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode()
    # Publish only after the closed archive can be read back. Linking keeps
    # the existing exclusive-create guarantee even for concurrent packagers.
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        candidate = Path(scratch) / "Android.zip"
        with zipfile.ZipFile(candidate, "x") as archive:
            for name, data in sorted(files.items()):
                entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                entry.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(entry, data)
        with zipfile.ZipFile(candidate) as archive:
            if archive.namelist() != sorted(files) or any(
                    archive.read(name) != data for name, data in files.items()):
                raise ValueError("Android transfer ZIP differs from its input files")
        os.link(candidate, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("temple", "campaign", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--fz", type=Path, help="fz_campaign.sh output directory to include")
    parser.add_argument("--fz-temple", type=Path, help="fz_temple.sh output directory to include")
    args = parser.parse_args()
    package(args.temple, args.campaign, args.output, args.fz, args.fz_temple)
