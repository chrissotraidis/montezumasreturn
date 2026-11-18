"""Synthetic coverage for named room entries; no retail data embedded."""
import unittest
from src.formats import script


class RoomObjectTests(unittest.TestCase):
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
