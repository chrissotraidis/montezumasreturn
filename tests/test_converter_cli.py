"""CLI routing uses synthetic archive handles; real assets stay private."""
import contextlib
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from n64.tools import mr64conv


class ConverterCliTests(unittest.TestCase):
    def invoke(self, filename, *options, failure=None):
        manifest = {"rooms": [], "textures": [], "level_bin": {"bytes": 0}, "warnings": []}
        with patch.object(sys, "argv", ["mr64conv", filename, "unused", "--viewer-only", *options]), \
                patch.object(mr64conv.WprArchive, "open") as archive, \
                patch.object(mr64conv, "Converter") as converter, \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            converter.return_value.write.return_value = manifest
            converter.return_value.write.side_effect = failure
            if failure:
                with self.assertRaises(SystemExit) as error:
                    mr64conv.main()
                self.assertEqual(error.exception.code, 1)
            else:
                self.assertEqual(mr64conv.main(), 0)
                converter.return_value.write.assert_called_once_with(Path("unused"), viewer_only=True)
            self.assertEqual(converter.call_args.args[0], archive.return_value)
            return converter.call_args.args[1]

    def test_default_record_follows_archive(self):
        for stem in ("t1", "t2", "Bonus5", "water"):
            with self.subTest(stem=stem):
                self.assertEqual(self.invoke(stem + ".wpr"), stem.upper() + ".LEV")

    def test_explicit_alternate_record_is_preserved(self):
        self.assertEqual(self.invoke("water.wpr", "--level", "waterb.lev"), "WATERB.LEV")

    def test_unsupported_conversion_is_a_cli_failure(self):
        self.invoke("t2.wpr", failure=ValueError("unsupported factory"))
