# Frozen v0.2.5 candidate native sanitizer regression

**PASS.** The actual frozen private candidate passed the established native
regression at `-O1` and the complete regression plus fixed-buffer edge cases at
`-O3`, both with AddressSanitizer and UndefinedBehaviorSanitizer enabled.

Source SHA-256:
`6fd286c1f4768fdfc87805a5164559564360b8c59b7d6a594540f39715e1b1ee`.

Unchanged `FastApproxMath.h` SHA-256:
`045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4`.

## Established checks retained unchanged

Each optimization run retained the full C++ body from `tools/test_model_v2.py`:

- 1,863,400 stress frames / 3,726,800 finite and bounded output sample checks.
- 304,920 separate versus in-place output sample comparisons, maximum error 0.
- Valid rates 8,000 through 384,000 Hz plus zero, negative, NaN and both infinite
  sample rates; existing six block sizes, random control transitions and resets.
- Maximum finite float, both infinities and NaN audio inputs; NaN plain and
  normalized parameters followed by reset.
- Seven exact public fastapprox float-output golden checks, table boundaries,
  tiny negative dB endpoints, 100,005 Color limiter cases and negative input-gain
  settling at 44.1, 48 and 96 kHz.

Both runs reported maximum stress output `1.972420692443848`, below the existing
2.0 limit. Table error limits passed. No sanitizer diagnostic was produced.

## Fixed 64-frame buffer and I/O edge checks

The `-O3` extension processed 5,050,660 frames in 58,460 calls and checked
7,575,990 output samples with exact separate versus in-place equality. It also
performed 2,829,312 buffer-canary checks and 1,262,665 mono-to-stereo symmetry
checks. Its 44 rate/I/O combinations cover the same 11 rate values with
input/output counts 1/1, 1/2, 2/1 and 2/2.

Declared frame counts include 0, 1, 31, 63, 64, 65, 3, 5, 17, 33, 67, 127,
129, 157, 511, 513 and 1025. Control changes, resets, silence, subthreshold
signals, threshold-adjacent samples, noise and impulses exercise partial and
multiple internal chunks. Quiet intervals exceed one second at the effective
sample rate before reentry. Inactive output channels and out-of-place inputs
remain unchanged.

There were 484 zero-frame calls with null input/output buffer pointers. Only
one member of the matched processor pair received these calls; later output
remained bitwise equal, checking that zero-frame calls neither dereference
buffers nor advance observable DSP state.

## Provenance and scope

`results/DECLARATION.json` records the source/header/harness hashes and test
scope before execution. `baseline-report.json` and `edge-report.json` contain
the counters; exact C++ harnesses, compiled executables, commands, stdout and
stderr are retained in `results/`. The C++ body used by the established suite is
unchanged; the edge harness inserts an additional test block before its result.

The first launcher attempt enabled leak detection, which this macOS ASan runtime
rejects before `main`. That failed launch and its stderr are preserved in
`results-unsupported-leak-option/`. Successful runs use
`ASAN_OPTIONS=detect_leaks=0:halt_on_error=1:abort_on_error=1` and
`UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1`, with
`-fno-sanitize-recover=all`. Memory-bounds and undefined-behavior checks remained
active. No claim is made about leak detection.

This is a native runtime regression, not a reference-audio accuracy evaluation.
The candidate, production source, header and original test tool were not edited.
Only the owned `native-candidate/` evidence directory was written; no Git,
deployment or device operation was performed. `MANIFEST.json` hashes every
retained artifact other than the manifest itself.
