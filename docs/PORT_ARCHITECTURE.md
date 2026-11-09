# Port architecture

`wmonte.exe` plus a private Ghidra map feed the offline recompilation tool.
Generated functions compile to ARM64 and run in a 32-bit guest address space
inside the Mac process. Native host adapters supply imported Windows services
and DirectDraw/DirectInput object methods. Unknown code targets remain fatal;
the JIT and interpreter are omitted from the runtime build.

The same ahead-of-time generated sources and portable host adapters are the
candidate shared core for a later mobile phase. Current optical mount
plumbing is macOS-specific. A mobile data import must implement an equivalent
read-only optical file and volume view before testing on physical devices.

The independent original geometry preview in `src/render` is for asset and
coordinate diagnosis. It does not execute original simulation.
