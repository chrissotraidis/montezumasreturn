"""Replay the original Mac statue approach and collect its four concealed gems."""
from fixtures.cat_caves_john_wall import JohnWall
from fixtures.cat_caves_native_statue_punch import CatCavesNativeStatuePunch


class NativeJohnWall(JohnWall, CatCavesNativeStatuePunch):
    def branch(self):
        yield from self.open_john_wall()
        self.describe("collected the four gems behind John's Wall")


control = NativeJohnWall().control
