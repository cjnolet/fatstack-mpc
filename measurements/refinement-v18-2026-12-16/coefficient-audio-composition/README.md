# One coefficient/audio source composition — not built

Root authorized this source-only preparation after the bounded prior inventory.
It contains one complete owned candidate: V16's exact normalized-five
current-origin coefficient corrector plus V15's one-line Float audio fallback
inside `processUnityAware`. Missing-combination status does not establish a
mechanism or an improvement. V8, V12, V15 and V16 exact/broad failures remain
unchanged. V17's public word-step pattern and earlier conditional C1 Float-DFI
evidence provide limited motivation only.

The baseline `canonical209/model.cpp` is copied from the authoritative worktree,
SHA `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`.
The candidate is `composition/model.cpp`, SHA
`5f6e5d7dd17a4aa4312ee3b07ff08f7c95b5089f74f08da2455014672ef1826f`.
No compiler, DSP, plugin, numerical prediction or audio renderer has executed.

## Exact inherited composition

At the existing measured-rate predicate only, coefficients retain the V16
program: Float current C[5], canonical Double target T, Double current-origin
delta `(T-Double(C))/32` on global phase0 modulo32, emit C before the Double-add
then Float conversion. Reset current is normalized identity; delta is an
all-zero `std::array<double,5>`. First raw activation snaps current to Float(T)
and explicitly zeroes all deltas. The original target/control update ordering,
Float smoothers, raw activation and global frame counter are unchanged.

The only further edit relative to V16 is:

```cpp
return processMeasured(static_cast<float>(x));
```

This replaces only `return process(x);` in the non-unity fallback. The entire
identity condition and shortcut remain exact. The complete candidate Biquad
struct is byte-identical to the previously tested V15 source. The original
stage-dispatch predicates stay `stage<2 && identifiedHpPair`, then
`stage==2 && identifiedHpPair`; a literal `stage<3` rewrite would bypass the
unity-aware helper and is deliberately not this graph. Unmeasured rates retain
the original Double coefficient/audio path.

The target calculator, numerator FMAs, controls, prepare/value methods,
high-pass code, Gain mapping, all parameter IDs/ranges/defaults, version and
other processing are unchanged. No floor, clock/wake change, endpoint snap,
coefficient repair, target constant, measured table, output correction or
precision variant is added. Existing coefficient-level C1 misses are not fixed
or reclassified by changing downstream audio arithmetic.

## Source proofs and dependencies

`SOURCE-DIFF.patch` is the complete canonical-to-candidate diff and
`REVERSE-TO-CANONICAL.patch` its inverse. Both were applied as pure text and
verified against the complete exact sources. Inverting just the fallback line
first recovers the exact V16 candidate. There are four logical edited regions
and four unified `@@` hunks in the saved patch. `SequenceMatcher` with
`autojunk=False` reports five non-equal opcodes because shared brace matching
splits a coefficient branch; its default mode reports four. These are text-diff
groupings, not additional algorithms. `SOURCE-PREPARATION-ATTEMPT-01.json`
preserves the initial metadata assertion which expected four non-equal opcodes,
including its superseded hunk wording. The candidate was not changed to correct
either bookkeeping label. Earlier README/metadata/handoff bytes are retained in
`superseded-hunk-bookkeeping/`.

The 21 accepted raw209 header/license dependencies are copied byte-for-byte
under `source209/`, with exact accepted bridges under both model folders. MIT
and SDK license files remain separate and unchanged. `EDIT-PROVENANCE.json`
pins the two prior model sources and all text-projection checks.
`SOURCE-PREPARATION.json` retains every source copy and digest. Provenance copies
of V16's preparation, diff, command and old compile receipt are clearly prefixed
`V16-`; that old compile receipt is not evidence that this composition is built.

`BUILD-COMMANDS.json` records the accepted explicit CLT/sysroot/C++-header recipe,
strict no-fast-math/contraction-off/no-associative-math flags, and command keys
`canonical209` and `composition`. It is command data, not executed work.
`TOOLCHAIN-PROVENANCE.json` retains historical accepted toolchain pins and states
that Root owns fresh freeze verification. `RUNTIME-PINS.json` confirms all 57
already named protected production hashes still match; no Git or runtime code
was executed and no product file was written.

Root and an independent reviewer must review/pin these final sources before
Root creates `SOURCE-FROZEN.json` and separately authorizes any compile or
calculation. `COMPILE-composition.json` and `composition/render.dylib` are future
build outputs and do not exist from this preparation. The independent broad930
harness is prepared separately; no fresh72, reserved32 or C.067 data is read.

This directory changes no production/Desktop/MPC/UI/wrapper source, version,
installation, Git state or device. No full identity, sonic improvement, stability
or new-data validation is claimed by this source handoff.
