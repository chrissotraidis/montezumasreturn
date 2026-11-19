"""Normal T2 guarded keys, timed skull maze and both brass-ring locks."""
import math
from fixtures.spikes_ring import SpikesRing
from fixtures.spikes_n64_funnel import SpikesN64Funnel
from fixtures.spikes_n64_return import SpikesN64Return
from fixtures.spikes_n64_maze import SpikesN64Maze

class SpikesN64Ring(SpikesN64Maze, SpikesRing, SpikesN64Funnel):
    maze_unlocked = SpikesN64Return.maze_unlocked

    def play(self):
        yield from super().play()
        yield from self.aim(-math.pi / 2)
        yield from self.hold(.2)
        self.checkpoint("viewed the raised keyholes after collecting the ring", ("MAZER",))

control = SpikesN64Ring().control
