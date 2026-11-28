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
        self.assertEqual(len(record),124)
        self.assertEqual(record[:16].rstrip(b"\0"),b"CANARY_LONG01")
        self.assertEqual(record[21]&6,6)
        self.assertEqual(struct.unpack_from(">f",record,88)[0],2.75)

    def test_flyer_with_only_a_birth_lifetime(self):
        tree = script.parse("CONTROLLER_TYPE bat2\nLIFETIME 15\n")
        _, record = MODULE.actor_record(tree, 0, 0, (0, 0, 0), 0, "FLYER", "bat2")
        self.assertTrue(record[21] & 16)
        self.assertEqual(struct.unpack_from(">f", record, 96)[0], 15)
        tree.children.append(script.Node("die_time", ["2"]))
        _, record = MODULE.actor_record(tree, 0, 0, (0, 0, 0), 0, "FLYER", "bat2")
        self.assertFalse(record[21] & 16)
        self.assertEqual(struct.unpack_from(">f", record, 96)[0], 2)

    def test_movable_and_authored_death_fields(self):
        node=lambda key,*args:script.Node(key,list(args))
        message=script.Node("message",[],[node("target","object"),node("contents","set_lifetime"),node("lifetime","1.7")])
        action=script.Node("action",[],[script.Node("message_list",[],[message])])
        tree=script.Node("",[],[node("gravity_affected","false"),node("collide_with_env","false"),node("collide_with_obj","false"),
                              node("bounce_factor",".65"),node("air_resistance_factor","4"),
                              script.Node("die_actions",[],[script.Node("entry",[],[action])])])
        _,record=MODULE.actor_record(tree,0,0,(0,0,0),0,"","movable")
        self.assertEqual(record[20],3)
        self.assertEqual(struct.unpack_from(">H",record,22)[0],0)
        self.assertAlmostEqual(struct.unpack_from(">f",record,92)[0],.65,places=6)
        self.assertAlmostEqual(struct.unpack_from(">f",record,96)[0],1.7,places=6)
        self.assertEqual(struct.unpack_from(">f",record,112)[0],4)

if __name__=="__main__":
    unittest.main()
