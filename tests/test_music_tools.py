"""The N64 audio cache follows the converter's contents across SDK installs."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "n64/tools"))
import mr64music


class MusicToolsTest(unittest.TestCase):
    def test_external_sdk_and_converter_update(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            sdk = root / "local/n64/sdk"
            external = Path(temp) / "external-sdk"
            for path, content in (
                (root / "local/tools/recomp-toolkit/third_party/soundfonts/generaluser-gs/GeneralUser-GS.sf2", b"font"),
                (root / "local/tools/recomp-toolkit/third_party/tsf/tsf.h", b"/* header */"),
                (root / "n64/tools/render_midi.c", b"int main(void) { return 0; }"),
                (sdk / "bin/audioconv64", b"converter"),
                (external / "bin/audioconv64", b"converter"),
            ):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            with patch.object(mr64music, "ROOT", root):
                with patch.dict(os.environ, N64_INST=str(sdk)):
                    original = mr64music.music_tools()
                with patch.dict(os.environ, N64_INST=str(external)):
                    moved = mr64music.music_tools()
                    self.assertEqual(original[:3], moved[:3])
                    self.assertEqual(moved[-1], external / "bin/audioconv64")
                    moved[-1].write_bytes(b"updated converter")
                    self.assertNotEqual(mr64music.music_tools()[1], moved[1])
