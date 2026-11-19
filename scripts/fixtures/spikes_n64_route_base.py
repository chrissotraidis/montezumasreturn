"""Shared T2 route hooks for normal portable progression fixtures."""
from fixtures.spikes_complete import SpikesComplete
from fixtures.spikes_n64_beach import SpikesN64Beach
from fixtures.spikes_n64_ball import SpikesN64Ball
from fixtures.spikes_n64_return import SpikesN64Return
from fixtures.spikes_n64_well import SpikesN64Well
from fixtures.spikes_n64_guard import SpikesN64Guard
from fixtures.spikes_n64_maze import SpikesN64Maze

class SpikesN64RouteBase(SpikesN64Maze,SpikesComplete,SpikesN64Well):
    rope_locomotion = "4"
    press_top_button=SpikesN64Beach.press_top_button
    swim_to=SpikesN64Beach.swim_to
    water_button=SpikesN64Beach.water_button
    fight_guard=SpikesN64Guard.fight_guard
    wait_south_wedges=SpikesN64Well.wait_south_wedges
    beach_ramp=SpikesN64Ball.beach_ramp
    maze_unlocked=SpikesN64Return.maze_unlocked
