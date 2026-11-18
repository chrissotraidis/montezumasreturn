"""Synthetic controller records; enemy statistics do not determine AI presence."""
import importlib.util
from pathlib import Path
import struct
import unittest
from src.formats import script

SPEC=importlib.util.spec_from_file_location("events_converter",Path(__file__).resolve().parents[1]/"n64/tools/mr64events.py")
MODULE=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ActorRecordTests(unittest.TestCase):
    def test_non_enemy_scared_controller_keeps_full_name(self):
        tree=script.parse("""
OBJECT_TYPE intelligent_actor
CONTROLLER_TYPE land
IS_ENEMY FALSE
BEHAVIOR SCARED
SCARED_RETREAT_DIST 2.75
INIT_HEALTH 3
YAW_VELOCITY 90
""")
        name,record=MODULE.actor_record(tree,4,2,(1,2,3),0,"CANARY_LONG01","land")
        self.assertEqual(name,"CANARY_LONG01")
        self.assertEqual(len(record),92)
        self.assertEqual(record[:16].rstrip(b"\0"),b"CANARY_LONG01")
        self.assertEqual(record[21]&6,6)
        self.assertEqual(struct.unpack_from(">f",record,88)[0],2.75)


if __name__=="__main__":
    unittest.main()
