from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]

class DemoPackageTests(unittest.TestCase):
    def test_transfer_and_relocation_preserve_configuration(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);demo=root/'build';demo.mkdir()
            rom=bytes.fromhex("80371240") + bytes(range(256)) * 16
            (demo/'Temple-Demo.z64').write_bytes(rom)
            (demo/'manifest.json').write_text(json.dumps(dict(bytes=len(rom),sha256=hashlib.sha256(rom).hexdigest(),base_commit='fixture')))
            for name in ['Play Guide.txt','Verification.md','delivery.json']:(demo/name).write_text('fixture')
            archive=root/'review.zip'
            subprocess.run([sys.executable,str(ROOT/'scripts/n64/package_demo.py'),str(demo),str(archive)],check=True,capture_output=True)
            with zipfile.ZipFile(archive) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(z.getinfo('Temple-N64-Review/Launch Temple.command').external_attr>>16 & 0o777,0o755)
                z.extractall(root/'first machine')
            original=root/'first machine/Temple-N64-Review'
            subprocess.run([sys.executable,str(original/'configure.py'),str(original)],check=True)
            self.assertEqual((original/'Runtime and Font Notices.txt').read_bytes(),
                             (ROOT/'n64/REVIEW_NOTICES.txt').read_bytes())
            little=(original/'Temple-Demo.n64').read_bytes()
            self.assertEqual(little[:4], bytes.fromhex("40123780"))
            restored=b''.join(little[i:i+4][::-1] for i in range(0,len(little),4))
            self.assertEqual(restored,rom)
            settings=original/'settings.bml'
            settings.write_text(settings.read_text().replace('Defocus: Pause','Defocus: Allow'))
            moved=root/'second machine/Review moved folder';moved.parent.mkdir();shutil.move(original,moved)
            subprocess.run([sys.executable,str(moved/'configure.py'),str(moved)],check=True)
            content=(moved/'settings.bml').read_text()
            self.assertIn('Defocus: Allow',content)
            self.assertIn(str(moved/'saves'),content)
            self.assertNotIn(str(original),content)
            metadata=json.loads((moved/'review-build.json').read_text())
            for name,digest in metadata['file_sha256'].items():
                self.assertEqual(hashlib.sha256((moved/name).read_bytes()).hexdigest(),digest,name)
            self.assertFalse(any(n.startswith('saves/') or n.endswith('session.log') for n in metadata['file_sha256']))
            subprocess.run(['bash','-n',str(moved/'Launch Temple.command')],check=True)


    def test_compatibility_archive_includes_game_options(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            rom = bytes.fromhex("80371240") + bytes(4096)
            (root / "Temple-Demo.z64").write_bytes(rom)
            manifest = dict(bytes=len(rom), sha256=hashlib.sha256(rom).hexdigest(),
                            base_commit="fixture", render_mode="rdp-compat")
            (root / "manifest.json").write_text(json.dumps(manifest))
            for name in ("Play Guide.txt", "Verification.md", "delivery.json"):
                (root / name).write_text("fixture")
            profile = subprocess.check_output(["bash", ROOT / "scripts/n64/launch_parallel_demo.sh",
                                               "--print-core-options"])
            (root / "Temple-Demo.opt").write_bytes(profile)
            archive = root / "review.zip"
            subprocess.run([sys.executable, ROOT / "scripts/n64/package_demo.py", root, archive],
                           check=True, capture_output=True)
            with zipfile.ZipFile(archive) as packed:
                prefix = "Temple-N64-Review/"
                self.assertEqual(packed.read(prefix + "Temple-Demo.opt"), profile)
                self.assertIn(b"Temple-Demo.opt", packed.read(prefix + "README.txt"))
                self.assertIn(b'parallel-n64-gfxplugin = "angrylion"', profile)

            # Simulate interruption between publishing the checksum and the ZIP.
            saved_zip = archive.read_bytes()
            archive.unlink()
            command = [sys.executable, ROOT / "scripts/n64/package_demo.py", root, archive]
            subprocess.run(command, check=True, capture_output=True)
            self.assertEqual(archive.read_bytes(), saved_zip)
            archive.unlink()
            sidecar = root / "review.zip.sha256"
            sidecar.write_bytes(b"previous review checksum")
            conflict = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(conflict.returncode, 0)
            self.assertIn("Existing checksum differs", conflict.stderr)
            self.assertFalse(archive.exists())
            self.assertEqual(sidecar.read_bytes(), b"previous review checksum")

    def test_android_transfer_is_published_only_after_readback(self):
        from unittest.mock import patch
        with patch.object(sys, "path", [str(ROOT / "scripts/n64"), *sys.path]):
            from package_android import package, little_endian_image

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            options = subprocess.check_output(["bash", ROOT / "scripts/n64/launch_parallel_demo.sh",
                                               "--print-core-options"])
            for index, (big, little) in enumerate((("Temple-Demo", "Temple-Demo"),
                                                   ("n5_campaign_play", "Campaign-Entry"))):
                rom = bytes.fromhex("80371240") + bytes([index]) * 4096
                (root / (big + ".z64")).write_bytes(rom)
                (root / (little + ".n64")).write_bytes(little_endian_image(rom))
                (root / (little + ".opt")).write_bytes(options)
            output = root / "Android.zip"
            with patch.object(zipfile.ZipFile, "read", return_value=b"corrupted"):
                with self.assertRaisesRegex(ValueError, "differs from its input"):
                    package(root, root, output)
            self.assertFalse(output.exists())
            package(root, root, output)
            previous = output.read_bytes()
            with zipfile.ZipFile(output) as archive:
                names = set(archive.namelist())
                config = archive.read("Touch Overlay/montezuma-harkinian-n64.cfg").decode()
            # Every image the overlay names ships beside it, and each layout's
            # descriptor count matches its entries.
            images = re.findall(r'_overlay = "([^"]+)"', config)
            self.assertTrue(images)
            for image in images:
                self.assertIn("Touch Overlay/" + image, names)
            for index, count in re.findall(r"^overlay(\d+)_descs = (\d+)$", config, re.M):
                found = re.findall(rf"^overlay{index}_desc\d+ = ", config, re.M)
                self.assertEqual(len(found), int(count))
            self.assertIn('overlay0_name = "landscape"', config)
            self.assertIn('overlay1_name = "portrait"', config)
            with self.assertRaises(FileExistsError):
                package(root, root, output)
            self.assertEqual(output.read_bytes(), previous)

            cover = root / "converted/t1/menu/title.png"
            cover.parent.mkdir(parents=True)
            cover.write_bytes(b"disc title artwork")
            (root / "Campaign-FZ.z64").write_bytes(rom)
            with_fz = root / "Android-FZ.zip"
            package(root, root, with_fz, fz=root)
            with zipfile.ZipFile(with_fz) as archive:
                name = "FZ/Montezuma-Campaign-FZ.png"
                self.assertEqual(archive.read(name), cover.read_bytes())
                digest = hashlib.sha256(cover.read_bytes()).hexdigest()
                self.assertIn(f"{digest}  {name}\n", archive.read("SHA256SUMS.txt").decode())
