from pathlib import Path
import hashlib
import json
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
