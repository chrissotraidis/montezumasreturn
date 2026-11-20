# Allocation-level memory bounds without per-allocation heap walks

The AV profiler's allocation hooks queried `sys_get_heap_stats` after each
allocation. A normal Temple crossing measured 163 queries / 45.109 ms, including
7.927 ms within asset loading. Those timings include observer overhead; the
ordinary play ROM never linked this profiler.

Keep conservative arena/top footprint observations at every allocation/growth
hook. Sample expensive live-used bytes at start/frame/report and label the
scope explicitly. The existing 8 MiB and 30 fps gates remain unchanged. The
checker rejects frame-only footprint sampling and labels historical inferred
observer scopes.

A synthetic real-allocator test allocates and frees 3 MiB before a frame sample,
then checks the peak against the payload's actual physical end plus reserved
stack. Both observer methods retain the peak; removing allocation/growth
observations misses it. Live-used sampling is diagnostic and may miss temporary
allocations; it is not the footprint gate.

In the existing Temple polish worktree, the corrected full AV run
`temple-observer-final-av-20261120-1` passes 26,529 exact states, 13,483 completed
frames at 31.258304 fps, a 5,769,216-byte footprint and zero audio underruns or
clipping. Four actual captures preserve their reference pixels. That worktree
also contains separate unmerged rendering changes; these numbers are not a
clean-branch full-game claim. The ordinary candidate-5 ROM rebuild is byte
identical after the profiler correction.

Reproduce the independent asset-free test with:

```sh
bash scripts/n64/memory.sh <fresh-label>
```

The normal baseline invokes this check. Private ROMs, logs and negative-control
artifacts remain ignored. This slice corrects measurement; it does not claim
an improvement in the shipped game's performance or full-game completion.

The independent branch based on `390328b` passes all **82 host tests** and
`memory.sh heap-observer-isolated-20261120-1` in ares. It uses no disc data or
other Temple-polish changes. Logs remain in the private worktree's ignored
build directory; the host suite log is retained in the main worktree's ignored
`build/n64/diagnostics/heap-observer-isolated-host-20261120-1.log`.
