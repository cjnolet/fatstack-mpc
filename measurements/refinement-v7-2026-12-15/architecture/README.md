# Own-source architecture arithmetic isolation

The proposed core and desktop patches make the intended ARM floating-point operations explicit. They preserve every existing ARM audio word in 859 complete recordings (273,656,764 stereo channel samples), without a shared SDK change. Generic x86_64 matches 858 recordings exactly. One remaining float word differs by 3.725290298461914e-9 FS and is traced to platform double math. This is an engineering candidate for actual-plugin validation; it is not a claim of sample identity to Sausage Fattener.

All experiments use our source/builds and preexisting frozen audio inputs/plans. No reference plugin was loaded, inspected, disassembled or rendered. Existing commercial-reference recordings were not read for this task. The independent settled-controls audit reads only the separately authorized public rendered audio; it is distinct from the architecture study.

## Frozen source and handoff

- Baseline raw 0.2.6: `c6f67baa4009195b02f52ef749c23173df394e5e8076b35b53e7954ca5ac9167`.
- Unchanged public FastApproxMath helper: `045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4`.
- Proposed core: `candidate/plugins/Fatstack/src/Fatstack.cpp`, SHA-256 `ae54820ce984419292a53b43d5b89a2530bd998f7f102c3bcd8791f0983f831a`.
- Proposed desktop: `candidate/desktop/PluginProcessor.cpp`, SHA-256 `9dfd6ca5538d1c3bfdd1eb94b2cdb39c750ffb99ab66ad951955ffafdc12fcc7`; its separate patch SHA-256 is `72dfbedb0c011c95ca4d5db94aca867e0a697bf6722a960275df3366fba32502`.

The proposal snapshot still reports core version 206. The parent owns any version bump, actual desktop build, release validation and check-in. `candidate/PROPOSAL.json` records the handoff and pending checks. No production source, shared SDK, wrapper, UI, asset, device or original Git index was changed by this child.

`snapshot/` holds unmodified own source/helper, the exact SDK headers and the native bridge. `FROZEN-BEFORE.json` pins those sources, flags, compiler version, the existing 243 fresh-case inputs/plans and previous native/ARM/Intel audio before output generation. Later derivative locks pin each own source/build before its outputs. `FLAGS.json`, `PRODUCTION-FLAGS.txt` and each `BUILD.json` retain flags and hashes. All core native bridges use the unchanged SDK normalized/plain roundtrip unless a variant explicitly identifies a private test-only SDK header change.

## Contraction is the dominant cause

The default ARM harness reproduces all 243 frozen ARM recordings exactly; the default Intel harness reproduces all 243 frozen Intel recordings exactly. This transfers the discrepancy into our own source harness rather than attributing it to the host.

| Private test variant, 243 reused cases | ARM recordings equal to ARM golden | Intel recordings equal to ARM golden | Intel maximum difference FS |
|---|---:|---:|---:|
| Original source/default flags | 243 | 30 | 2.4557113647460938e-5 |
| Only SDK Float decoding explicitly fused | 243 | 93 | 5.960464477539063e-8 |
| Intel FMA instruction availability (`-mfma`) | — | 243 | 0 |
| Source-local explicit decoding and explicit DSP order | 243 | 243 | 0 |

`-mfma` is a diagnostic compiler variant. The proposal uses explicit standard `std::fma` calls, not a new CPU instruction requirement or global fast-math.

Naively converting every eligible multiply/add to a left-to-right FMA sequence changed ARM golden bytes. That failed variant remains in `EXPLICIT-RESULTS.json`. Inspecting only our compiler IR/assembly showed why: for the first pair of terms in the double biquad, the ARM backend rounds `b1*x1`, then fuses `b0*x` into it. The correct explicit first operation is `std::fma(c.b0, x, c.b1*x1)`, followed by the b2 and feedback terms. IR eligibility alone did not specify the backend's selected rounded product. `CORRECT-FIRST-RESULTS.json` retains both the narrow and complete corrected variants. No assertions or tolerances were weakened.

The proposal also names existing contractions in coefficient interpolation, Color target/control expressions, Color coefficient numerators, makeup/knee targets, envelope/Output smoothing and limiter interpolation. It retains measured coefficients, control targets, first-Color-wake snapping, gates and all other signal flow. It introduces no history lookup, parameter-history target table or endpoint correction.

## Legacy check and the remaining word

The source-local candidate reproduces all 616 older complete ARM recordings exactly over 226,967,716 channel samples. Intel matches 615 recordings; only right-channel frame 26071 of the 44.1 kHz F25/C100/G0 quiet multitone differs: ARM word 1031648576, Intel word 1031648577. The maximum is one float ULP, 3.725290298461914e-9 FS. The same word differs in the Intel `-mfma` and private-SDK complete explicit variants, so it is not specific to the final source-local decoding approach. Full per-recording failures remain in `LEGACY-RESULTS.json` and `LEGACY-ONE-CONTROLS.json`.

Own-source instrumentation is byte-verified against uninstrumented audio on each architecture. Control tracks and HP1/HP2 match exactly. Color rate/frequency/gain and w inputs match as double words. The first coefficient discrepancy comes from `std::cos(w)` at coefficient call 17: ARM `0x1.9469d3603f9fbp-1`, Intel `0x1.9469d3603f9fap-1`. It reaches interpolated b1/a1 at frame 513 and double Color output at frame 528; only the named later float output word crosses a rounding boundary. `std::sin` and two `std::pow` calls also return different low double bits for identical arguments. `TRACE-MATH-RESULTS.json` and `TRACE-ONE-RESULTS.json` retain the checkpoints. No libm endpoint adjustment was fitted.

## Desktop mapping must be explicit too

Actual JUCE `NormalisableRange<float>` and unchanged SDK inverse mapping were checked on 65,565 random/boundary normalized words for each of four parameters (262,260 cases). The original mappings produce 3,669 different normalized Output roundtrips and 882 different Gain roundtrips across architectures. Decoding locally with FMA cannot recover those earlier lost normalized bits.

The proposed desktop range uses `std::fma(end-start, normalized, start)` for normalized-to-plain conversion and the existing subtraction/division for its inverse. It changes zero old ARM plain/roundtrip words and produces zero cross-architecture differences in this sample. Direct normalized input often differs from the existing roundtrip path, so the desktop bridge is deliberately not replaced with direct normalized assignment. `MAPPING-RESULTS.json` retains all counts.

Factory values require the same treatment: original SDK `factory.get()` differs in six of 28 program/parameter plain words across architectures. Explicit FMA decoding of its existing stored normalized values changes zero old ARM factory words and produces zero cross-architecture differences. `FACTORY-RESULTS.json` records every word. State fields, serialization and parameter IDs/ranges remain unchanged.

The mapping probe's first link attempt lacked JUCE's empty release-mode sentinel definition. Its failed log is retained. The corrected one-TU probe supplies the exact empty definition from public `juce_core.cpp`; it changes no range implementation or assertion.

## Scope and remaining checks

These results establish deterministic operation-order preservation on the named own native corpora and characterize one remaining platform-math word. They do not establish exact reference equality, all-rate/all-control parity, perceptual identity or hardware behavior. The parent must build the actual desktop plugin and validate new random/off-grid controls and static settled response before promoting the patch. Existing SDK/native parity in a comparison corpus is not a substitute for those checks.

The Python scripts retain preparations, transformations, exact commands, dependencies and complete results. They intentionally reject existing build/lock directories. Reproduction should use a fresh evidence directory with the same repository layout and frozen v6 dependencies. Generated binaries, `.f32`/`.trace` data, compiler `.ll`/`.s` intermediates and binary inputs remain local; the selective handoff manifest includes source/text evidence only.
