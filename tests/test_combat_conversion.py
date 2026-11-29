"""Authored punch interruption is independent of a finite recovery clip."""
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from src.formats import script
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'n64/tools'))
from n64.tools.mr64combat import compile_combat


class CombatConversionTests(unittest.TestCase):
    def packet(self,extra):
        actor=script.parse('CONTROLLER_TYPE land\n'+extra)
        clip=script.parse('PLAY_TYPE TIMES\n')
        conv=SimpleNamespace(combat_trees=[actor],library=None)
        with patch('n64.tools.mr64combat.definitions',return_value=[dict(path=('stuns',),tree=clip)]):
            raw,report=compile_combat(conv)
        self.assertEqual(len(raw),32)
        return struct.unpack_from('>H',raw,18)[0],report

    def test_punch_stun_override_is_exported(self):
        self.assertEqual(self.packet('STUN_WHILE_PUNCHING true\n')[0],13)

    def test_default_and_false_preserve_previous_recipe(self):
        self.assertEqual(self.packet('')[0],5)
        self.assertEqual(self.packet('STUN_WHILE_PUNCHING false\n')[0],5)

    def test_body_without_a_hit_animation_cannot_deliver_damage_mode(self):
        actor=script.parse('CONTROLLER_TYPE bat2\n')
        conv=SimpleNamespace(combat_trees=[actor],library=None)
        with patch('n64.tools.mr64combat.definitions',return_value=[]):
            raw,_=compile_combat(conv)
        self.assertEqual(struct.unpack_from('>H',raw,18)[0],19)
        self.assertEqual(struct.unpack_from('>f',raw,28)[0],-1)

    def test_unresolved_hit_cue_on_an_animated_flyer_still_rejects(self):
        actor=script.parse('CONTROLLER_TYPE bat2\nBODY_ANIM FLIGHT\n')
        conv=SimpleNamespace(combat_trees=[actor],library=None)
        with patch('n64.tools.mr64combat.definitions',return_value=[]), self.assertRaises(ValueError):
            compile_combat(conv)
