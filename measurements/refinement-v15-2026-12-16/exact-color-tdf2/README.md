# One exact Float transposed-DFII Color mechanism test

Status: source preparation only. No new V15 compiler, arithmetic calculation,
audio decode, DSP/plugin render or reference identification has run. Existing
V12/V14 failures, recordings and production raw209/UI21 remain unchanged.

This tests one graph, documented in [MATH.md](MATH.md), using fresh necessary
bounds and all five independent Float coefficients. The [prior audit](PRIOR-REVIEW.md)
retains earlier unfavorable TDFII prototypes and explains their different
arithmetic, proxy input and incomplete coefficient scope. No operation-order,
precision, bias or coefficient-target variant grid is included.

Only source copies are made under this new directory. Integer-rational Float
and named scalar-underflow helpers are copied from V12, with local import-path
binding only. The exact TDF2 kernel is owned arithmetic code, not a plugin or
private-source reconstruction. Its scope explicitly requires gradual RNE and
restores the caller's FP control word. No production source is edited.

The pre-existing 24-record V12 Color25 instrument and all its global scalar
models are reused transparently as known reference data, not new blind renders.
Both cold and silent-first histories are attempted in the fixed order, stopping
on a failed history. All required early observations are unique normal common
Float lifts under every globally retained model. All full raw files remain pinned.
Unknown forcing and the interpretation of that Float coordinate stay unresolved.

Root must first review and hash-bind `EXECUTOR-FROZEN-BEFORE.json`, then provide
an explicit synthetic-only GO with `allow_owned_synthetic_build_math:true` and
the exact `executor_freeze_sha256`. Build and synthetic commands use the existing
SDK Python, with no imports or execution before that GO:

```
SDK_PYTHON -B executor.py build --go ROOT-SYNTHETIC-GO.json
SDK_PYTHON -B executor.py synthetic --go ROOT-SYNTHETIC-GO.json
```

Only after both complete synthetic families pass and independent review may
root issue a separate actual-data GO. It must pin source, synthetic results,
BUILD receipt/library, physical freeze/causal audit, all24 reference WAV hashes
and the global scalar models. A score GO must additionally pin the entire early
lock. All ties lock before scoring; no full-tail/RMS selection alters membership.

Literal-zero and conditioned full-record predictions remain distinct. The
complete raw stereo scores retain every prefix, prime, event, zero/sign/level
case and16384+37 tail. No recorded zero, floor trace, fitted gain, alignment,
normalization, trim, lookup table or waveform correction is added. Any conditional
success still needs a justified general runtime mechanism and broad whole-plugin
tests before a production change; this source test alone permits none.
