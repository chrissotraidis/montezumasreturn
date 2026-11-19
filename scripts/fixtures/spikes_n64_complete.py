"""Portable full T2 route, retaining the native path and robust vertical strokes."""
from fixtures.spikes_complete import SpikesComplete
from fixtures.spikes_n64_beach import SpikesN64Beach
from fixtures.spikes_n64_ball import SpikesN64Ball
from fixtures.spikes_n64_return import SpikesN64Return
from fixtures.spikes_n64_well import SpikesN64Well
from fixtures.spikes_n64_guard import SpikesN64Guard
from fixtures.spikes_n64_maze import SpikesN64Maze

class SpikesN64Complete(SpikesN64Maze,SpikesComplete,SpikesN64Well):
    swim_to=SpikesN64Beach.swim_to
    water_button=SpikesN64Beach.water_button
    fight_guard=SpikesN64Guard.fight_guard
    wait_south_wedges=SpikesN64Well.wait_south_wedges
    beach_ramp=SpikesN64Ball.beach_ramp
    maze_unlocked=SpikesN64Return.maze_unlocked

control=SpikesN64Complete().control
