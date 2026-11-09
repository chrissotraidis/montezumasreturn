# Watcom ENTER and VERR on native ARM64

The retail game uses VERR in the Watcom nonlocal return routine and
ENTER to build a 328-byte local stack frame in its sort routine. Both
initially trapped in the AOT build. The translated instruction paths
now run in native ARM64; the reference below is a private x86
differential test of those instruction semantics.

- Machine: Apple Silicon ARM64, macOS 27.2 (26B123).
- Base checkout: `9612982`, toolkit
  `05392effc17c354a7315fd0102d2a304925be80d`, with
  [VERR](../../../../port/verr.patch) and
  [ENTER](../../../../port/enter.patch) patches.
- `DATA/wmonte.exe` SHA-256:
  `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.
- VERR sites: `0x004c88d1`, `0x004c88de`, `0x004c88eb`. The selector
  check uses the toolkit's existing user-mode Win32 code/data/TEB
  descriptors. It changes ZF and materializes the earlier deferred flags
  without changing the other flags.
- ENTER site: `0x004c64cc`. The accepted encoding is 32-bit operand and
  stack size with nesting level zero, as in the retail executable. Other
  variants still report an unsupported instruction if encountered.

```sh
local/tools/recomp-venv/bin/python -m pip install -r local/tools/recomp-toolkit/tools/requirements.txt
local/tools/recomp-venv/bin/python local/tools/recomp-toolkit/tools/test.py \
  --translator --case insn_verr --case insn_enter --jobs 6
```

Separate runs compared two VERR functions and one ENTER function, each
on 200 inputs, against Unicorn. VERR tested register and memory
operands, valid and invalid selectors, and preserved arithmetic flags.
ENTER tested the saved EBP, local allocation, preserved flags and
LEAVE/RET pairing. Both suites passed. Private logs:
`build/audit-verr/{diff-final,enter-diff}.log`.

## Real game shutdown

The instruction fixes exposed a separate host-stack issue during
cleanup: original `0x004ae9b0` consumed WM_QUIT and restored the
Watcom jmp_buf, while generated C continued in callers that had
already been unwound on the guest stack.

[The unwind patch](../../../../port/watcom-jump.patch) saves a host
continuation inside each translated Watcom setjmp call site. The
native wrapper runs the original guest longjmp first and verifies
that its saved EIP and ESP were recovered before unwinding the
matching host stack. The original program owns the guest state and
still executes its own teardown.

An independent ARM64 host opened the original Temple replay, presented
201 frames, then handled the frame cap's WM_CLOSE and reached original
`ExitProcess(2)` without a trap or undeliverable calls. The host reports
the original guest status 2; the previous abort in `0x004ae538` did
not occur. Private evidence: `build/audit-smacker/unwind-replay/run.log`.
