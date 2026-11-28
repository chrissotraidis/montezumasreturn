"""Synthetic coverage for named room entries; no retail data embedded."""
import unittest
from src.formats import script


class RoomObjectTests(unittest.TestCase):
    def test_wrapped_attributes_resolve_inheritance_and_keep_outer_placement(self):
        class Archive:
            def read(self, name):
                if name != "BASE.OAT":
                    raise KeyError(name)
                return b"OBJECT_TYPE bumper\nOBJSTR OBJECT 9 9 9\nBUMPER_VELOCITY -6\n"
        raw = script.parse("""
OBJSTR OBJECT 1 2 3
OBJATTRIBS {
 BASEFILE BASE
 BUMPER_VELOCITY -12
 SHAPE TRIANGLE ( 0 0 0 1 0 0 0 0 1 )
}
""")
        library = script.Library(Archive())
        props = library.resolve(raw)
        tree = script.merge_tree(library, raw)
        self.assertEqual(props["object_type"], ["bumper"])
        self.assertEqual(props["bumper_velocity"], ["-12"])
        self.assertEqual(script.object_frame(tree)[0], (1., 2., 3.))
        self.assertEqual(tree.find("shape").args[0], "TRIANGLE")
        self.assertEqual(tree.find("object_type").args, ["bumper"])
        self.assertIsNotNone(raw.find("objattribs"))
        self.assertEqual(script.object_frame(library.oat_tree("BASE"))[0], (9., 9., 9.))

    def test_room_list_include_keeps_order_and_rejects_cycles(self):
        files = {"PAIR.OAT": b"first {\n ID one\n}\nBASEFILE nested",
                 "NESTED.OAT": b"second {\n ID two\n}"}
        archive = type("Archive", (), {"read": lambda _, name: files[name]})()
        library = script.Library(archive)
        room = script.parse("objects {\nBASEFILE pair\nlast {\n ID three\n}\n}")
        self.assertEqual([n.key for n in script.objects(room, library)], ["first", "second", "last"])
        files["NESTED.OAT"] = b"BASEFILE pair"
        with self.assertRaisesRegex(ValueError, "recursive"):
            script.objects(room, library)
        del files["NESTED.OAT"]
        with self.assertRaisesRegex(ValueError, "missing"):
            script.objects(room, library)

    def test_ambiguous_wrappers_fail(self):
        for text in ("OBJATTRIBS plain", "OBJATTRIBS {\n}\nOBJATTRIBS {\n}",
                     "OBJECT_TYPE bumper\nOBJATTRIBS {\n}"):
            with self.assertRaisesRegex(ValueError, "OBJATTRIBS"):
                script.merge_tree(script.Library(), script.parse(text))

    def test_named_and_anonymous_entries_keep_order(self):
        root=script.parse("""
RAT_COMMANDS {
 ? SOUND something
}
OBJECTS {
 ? {
  OBJSTR OBJECT 1 2 3
  BASEFILE ordinary
 }
 Reward {
  OBJSTR OBJECT 4 5 6
  BASEFILE bonus
 }
 # Ignored {
 #  BASEFILE absent
 # }
}
""")
        objects=script.objects(root)
        self.assertEqual([node.key for node in objects],["?","reward"])
        self.assertEqual([script.object_frame(node)[0] for node in objects],[(1.,2.,3.),(4.,5.,6.)])
        self.assertEqual(objects[1].find("basefile").args,["bonus"])


if __name__=="__main__":
    unittest.main()
