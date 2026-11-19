"""Synthetic inventory protocol, condition and converter checks."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from types import SimpleNamespace
from src.formats import script
from n64.tools.mr64inventory import compile_inventory
ROOT=Path(__file__).resolve().parents[1]
class InventoryTests(unittest.TestCase):
    def test_named_stock_entry_conditions_and_consumption(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'probe'
            sources=['host/inventory_probe.c','engine/events.c','engine/bodies.c','engine/player.c',
                     'engine/world.c','engine/actors.c','engine/combat.c']
            subprocess.run(['clang','-std=c2x','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                            '-I'+str(ROOT/'n64/engine'),*[str(ROOT/'n64'/s) for s in sources],'-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
            self.assertTrue(json.loads(result.stdout)['passed'])
    def test_names_are_case_insensitive_and_missing_config_is_optional(self):
        conv=SimpleNamespace(event_trees=[script.parse('OBJECT_TYPE body_object\nCAN_PICKUP true\nINV_ITEM_NAME key\n')])
        self.assertIsNone(compile_inventory(conv)[0])
        conv.event_trees.append(script.parse('OBJECT_TYPE ACTION_ZONE\nINV_CONDITION KEY 2\nINV_DELETE true\n'))
        raw,report=compile_inventory(conv)
        self.assertEqual(raw[:8],b'MR64IV01')
        self.assertEqual((report['names'],report['pickups'],report['conditions']),(['KEY'],1,1))
    def test_invalid_conditions_fail(self):
        for condition in ('KEY 0','KEY -1','KEY 65536','KEY 1 extra'):
            conv=SimpleNamespace(event_trees=[script.parse('OBJECT_TYPE action_zone\nINV_CONDITION '+condition+'\n')])
            with self.assertRaises(ValueError):compile_inventory(conv)
