# Montezuma's Return! for Apple platforms
## Passive-research feasibility assessment

Prepared for Chris Sotraidis • 8 November 2026

**Status: background research supporting the implementation Goal Loop.** No original game executable or archive was obtained, disassembled, executed, or tested in this assessment. No repository, account, installed application, or device was changed. Public source code and documentation were inspected. Difficulty ratings below are engineering judgments, not measured estimates.

## Decision

**Engineering recommendation:** begin with ahead-of-time translation and native platform adapters, then pursue tested reconstruction where needed. This historical research is not a stop condition: the companion Goal Loop directs the agent to implement a playable native macOS, iPadOS, and iOS game, or report a genuine blocker.

The first implementation candidate should be a game-specific ahead-of-time (AOT) translation of one precisely identified original executable, with native replacements for its operating-system, graphics, input, and audio boundaries. Selective reconstruction of individual functions can complement translation. Do not begin by rebuilding the whole game in a modern engine, and do not make a byte-matching decompilation a prerequisite.

This recommendation is conditional. We have not yet established executable structure, control-flow recoverability, instruction coverage, imports, self-modifying behavior, asset-version compatibility, or the mobile memory model. An authorized source release would supersede the translation strategy. AOT failure would require an explicit, evidence-backed decision before undertaking a substantially larger engine-reimplementation project.

The first meaningful target is a repeatable native ARM64 macOS gameplay slice from authentic local data, preserving original movement and interaction. A synthetic renderer demo, an extracted texture, a menu, and a compiled executable are useful intermediate artifacts, but none is that target.

## Findings that change the plan

### A proprietary engine, with unusually useful first-person documentation

Utopia's January 1998 press release identifies UVision as its proprietary engine and announces both SVGA and 3Dfx demo versions. It emphasizes jumping, collision, dynamic lighting, and surface properties. This is not evidence of a Quake-derived engine or an existing source-port foundation. [S01]

Original programmer Rich Geldreich describes implementing the DOS-to-Windows 95 port, DirectDraw/DirectInput integration, AI, and sound work. This establishes that comparing the DOS and Windows implementations is a legitimate research route, without assuming either is easier before inspecting actual binaries. [S02]

Lead programmer Atman Binstock's archived account describes screen-aligned 8-by-8 lighting evaluation, a related 3Dfx rendering path, animation-driven collision spheres, sphere-based object interactions, and moving environmental contacts used in puzzles. This suggests that faithful timing, collision, and lighting should be tested early. A generic modern physics controller is not an adequate substitute simply because it looks plausible. [S03]

### Existing asset-container work

`nastys/wpr-unpacker` explicitly targets Utopia / Montezuma's Return Whopper archives. Its README identifies the WPR1.00 signature and an MIT license for the program, with separate Qt licensing and zlib use. The implementation reads an encoded filename table, processes gzip data, and transforms decompressed bytes. [S04, S05]

This reduces uncertainty about the outer archive container. It does not establish that all game releases are supported or that internal map, animation, model, material, and behavior formats are understood.

Source review also found reasons not to run or transplant the extractor blindly. It performs unchecked reads and output writes, scans for byte signatures to divide compressed data, ignores a decompression return value, and uses plain `char` signedness in byte transformations. In `reveal_filename`, `result` initially points at `buffer[len-1]`, followed by a write to `result[1]`; with the caller's 32-byte buffer and length 32, that first write is beyond the buffer. These are source-level observations, not results from an executed test. Treat the project as a format reference, preserve attribution, and implement/test a safe reader before using it on real inputs. [S05]

### Recompilation is a credible candidate, not a turnkey solution

M-HT's SR project supports selected DOS and Windows games and lists macOS ARM64 among its output targets. Its SRW component explicitly requires information about each original executable as well as game-specific support. Montezuma's Return is not among the documented supported games. [S06, S07]

`kanapitsas/portal2-recomp` documents x86-to-C-to-ARM64 translation for macOS and iPhone. Its Linux ELF preparation, import/runtime replacements, and indirect-call recovery are useful architectural precedents. Its maintainer reports playable Mac and iPhone builds, but those claims were not independently reproduced here. It is not a Windows PE importer or UVision compatibility layer. [S08]

Remill supplies instruction lifting to LLVM bitcode; Ghidra supplies reverse-engineering analysis. Neither by itself reconstructs a whole game's environment or proves correct behavior. [S09, S10]

### No ready-made Montezuma engine foundation was located

Targeted public web and GitHub repository searches located the WPR extractor, but did not establish a working native macOS/iOS port, a completed decompilation, or a licensed UVision source release. Searches for Montezuma also produce unrelated Atari reinforcement-learning projects and the separate 2D games; those are not foundations for this project. This is a search result, not proof that no private or unindexed work exists.

### Distribution is separate from technical feasibility

In March 2024, developer `robj` stated that legal-rights complications impeded a revival. This is a historical statement, not an independently verified map of present ownership. [S11]

A reconstructed or translated executable can contain the original game's protected code even when it contains no textures or music. The conservative project model is public tooling and original support code, with original inputs and game-derived generated code kept local unless permission and legal review establish otherwise. The Portal 2 project explicitly follows a local-generation/private-output approach. [S08]

Apple's rules concerning executable code and intellectual property are separate release constraints. Do not plan an ordinary iOS app that downloads an unsigned native game module after installation. For the AOT route, compile and sign the game-specific code on the Mac before installing it. A generic prebuilt runtime importing only data is a different product architecture and needs its own rights and review assessment. [S12]

US interoperability provisions have specific conditions; they are not blanket permission to decompile or distribute any game. Applicable law, licenses, and distribution territories still require case-specific review. This assessment is not a legal opinion. [S13]

## Proposed architecture

- **Private preparation:** fingerprint one supported release; inspect executable and resources; generate private translation output when the AOT route is selected.
- **Portable core:** translated and/or carefully reconstructed game logic, with explicit guest-memory semantics where needed.
- **Platform services:** bounded adapters for files, timing, input, audio, and observed operating-system calls, not a new general-purpose Windows implementation.
- **Renderer:** first preserve the simplest proven original rendering path. A software framebuffer uploaded to a Metal texture is an acceptable early native diagnostic. Alternatively implement the observed Glide subset over a native renderer if that boundary is cleaner. Do not assume a wrapper alone removes x86 dependencies.
- **Apple shells:** macOS first; an early minimal physical-iPad smoke test after the core micro-proof; full iPadOS and iOS user experience after the macOS gameplay slice.

SDL3 and Metal are reasonable default platform components. SDL documents iOS integration and application-lifecycle handling; its GPU API provides a modern rendering abstraction. Choose direct Metal versus SDL's GPU layer after the actual render boundary is known, not by preference alone. [S14, S15]

Never convert serialized 32-bit pointers or packed file structures into host pointers by unchecked casts. Audit floating-point behavior, integer flags, callback conventions, indirect calls, relocations, and global state against the selected original build. Whether UVision actually depends on each hazard remains to be measured.

## Difficulty assessment

| Scope | Provisional difficulty | Interpretation |
| --- | --- | --- |
| Passive research and source inventory | Moderate | Useful references exist; several decisive binary facts remain unknown. |
| Safe WPR access and asset inventory | Moderate | Container reference exists; internal asset semantics are not proven. |
| Native macOS gameplay slice without original source | Hard, approximately 8/10 | Translation correctness, host integration, rendering, and game behavior must all converge. |
| Complete faithful macOS game | Hard to very hard | Late-level behavior, saves, audiovisual differences, and coverage create a substantial long tail. |
| iOS/iPadOS after a proven portable core | Moderate to hard, approximately 5–6/10 incremental | Physical-device memory, signing, input, file import, lifecycle, performance, and polish remain real work. |
| Full engine reimplementation from scratch | Very hard, approximately 9/10 | Largest behavior-reconstruction burden; not the default first commitment. |
| Public release with settled rights | Unresolved | Technical progress does not resolve ownership or permission. |

These numbers express relative risk only. There is no defensible completion date, success percentage, function count, or performance forecast before executable inspection.

## What to borrow from Chris's existing loops

BlueWake's loop supplies Read → Do → Prove → Record → Re-plan, with explicit device/commit evidence and observable completion criteria. Its public/private artifact separation is relevant. Do not transplant its console-specific translation or GPU assumptions. [S16]

The UT99 loop supplies one falsifiable hypothesis, the smallest decisive experiment, preserved pristine inputs, one active runtime, an evidence ledger, and a real stop report. Do not transplant its ARM64 macOS-binary rehosting mechanism: an original x86 Montezuma executable presents a different problem. [S17]

## First implementation milestone

A cleanly reproducible run on Apple Silicon that loads an authentic starting area, renders it with documented fidelity limits, accepts input, performs an original jump and collision interaction, triggers one meaningful gameplay event, and records a repeatable comparison against the original. Before claiming broader viability, exercise a representative rope, moving-platform, bounce, or combat interaction present in the chosen build.

The companion Goal Loop defines executable implementation milestones, evidence requirements, and decision points without a fixed experiment limit. It is proposed work, not work already executed.

## Sources inspected

All accessed 8 November 2026 unless a historical source date is specified. Public project descriptions are not independent verification of their runtime claims.

- **S01:** Utopia Technologies, original demo announcement, 29 January 1998. https://www.gamers.org/announce/montrtrn.html
- **S02:** Rich Geldreich, biography, “First Stab at Game Development - Montezuma's Return.” https://sites.google.com/site/richgel99/
- **S03:** Atman Binstock, development history, archived July 2011. https://web.archive.org/web/20110723061515/http://www.electricsheepgames.com/games2
- **S04:** WPR extractor README; inspected blob `8e7989bdb56c71601e76b95e1300c9d3252a5c4d`. https://github.com/nastys/wpr-unpacker/blob/master/README.md
- **S05:** WPR extractor implementation; inspected blob `6de0ec987f4d1d0ec984952fee6e831b23e960a1`. https://github.com/nastys/wpr-unpacker/blob/master/main.cpp
- **S06:** M-HT/SR project documentation. https://github.com/M-HT/SR
- **S07:** SRW documentation; inspected blob `db2215f8c51a3092dc7f33df5c9bb9a92153c0a7`. https://github.com/M-HT/SR/blob/master/SRW/README.md
- **S08:** Portal 2 recompilation README and status. https://github.com/kanapitsas/portal2-recomp ; https://github.com/kanapitsas/portal2-recomp/blob/main/STATUS.md
- **S09:** Remill project. https://github.com/lifting-bits/remill
- **S10:** Ghidra project. https://github.com/NationalSecurityAgency/ghidra
- **S11:** Developer discussion, statement dated 21 March 2024. https://steamcommunity.com/app/1421120/discussions/0/2953755260420071281/
- **S12:** Apple App Review Guidelines, especially 2.5.1, 2.5.2, and 5.2. https://developer.apple.com/app-store/review/guidelines/
- **S13:** US Copyright Office, Title 17, Chapter 12, especially 1201(f). https://www.copyright.gov/title17/92chap12.html
- **S14:** SDL3 iOS documentation. https://wiki.libsdl.org/SDL3/README-ios
- **S15:** SDL3 GPU API documentation. https://wiki.libsdl.org/SDL3/CategoryGPU
- **S16:** BlueWake Goal Loop; search returned commit `4de92c2ee10c4cad9edd14c0bd1831385c2f8cff`; loop rules and recent-plan sections read. https://github.com/chrissotraidis/bluewake/blob/4de92c2ee10c4cad9edd14c0bd1831385c2f8cff/docs/GOAL_LOOP.md
- **S17:** UT99 Agent Goal Loop; mission, read-first rules, operating rules, main loop, and early phases read. https://github.com/chrissotraidis/utp/blob/1eee38172b785d0ea95feee1bb0135c40efe1c29/docs/UT99_Agent_Goal_Loop.md
