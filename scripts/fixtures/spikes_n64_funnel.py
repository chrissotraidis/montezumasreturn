"""Normal T2 guarded keys and the authored FUNNEL return bumpers."""
from fixtures.spikes_n64_guard import SpikesN64Guard
from fixtures.spikes_guard_key import SpikesGuardKey


class SpikesN64Funnel(SpikesN64Guard):
    leave_lower = SpikesGuardKey.leave_lower


control = SpikesN64Funnel().control
