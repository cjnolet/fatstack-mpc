# Independent source review: main raw206 minimal wake backport

Reviewed only `main-core/minimal-wake/H0.cpp`, `H1.cpp`, `H1.patch` and `PROTOCOL.json`. No worker files were changed, no numerical results were consulted and no additional execution tests were performed.

## Findings

No source-level blocker found within the stated native selection scope. H1 preserves the main plugin identity, version206, four parameter IDs/order/ranges (including Gain−24…+24dB), defaults and presets. Filter/Color coefficients and clocks, envelope/scalar/power/limiter math, output routing and expression order remain unchanged by the diff. No approximate recurrence replay, fitted constant, added latency or control encoding change appears.

Moving the three independent smoothers to their respective stage loops is semantically neutral when neither expired-stage reset executes: each still advances exactly once per frame using the same fixed-per-context target and same recurrence, and its per-frame value is consumed at the same audio stage. No moved smoother is read by the earlier Color/HP/output loop or by another moved smoother. Source equivalence alone cannot guarantee compiler word identity, so the protocol's complete-output zero-reset parity requirement is necessary and appropriate.

`idleGates={}` still resets every stage's `awake` flag and quiet counter. The added asleep-time increment records initial silence as well as time following expiry. Each wake predicate is sampled before `begin()` clears its stage's quiet counter. Gain wakes from its own post-filter input; compressor wakes from its own post-Gain input. Seeding occurs only when the stage was asleep with at least the integer host-rate quiet count and becomes awake. The seed is the current target followed by the normal current-chunk smoothing update. Existing block/chunk lookahead and expiry timing remain inherited. Extending asleep counters for other gates changes unused quiet metadata but not their wake or audio decisions.

The counter remains unsigned64 and can wrap on astronomically long continuous silence; the patch supplies no new saturation guard. This inherited integer type is not an immediate practical blocker, but the review is not an exhaustive lifetime or overflow proof.

## Gates and limits

The prospective protocol retains all114 main-baseline cache controls and every complete raw peak/RMS and pass outcome. It requires bitwise H0/H1 preservation for all zero-reset records, trace/H1 complete-word agreement, at least1% full peak/RMS improvement on both named factorial witnesses, strict per-record nonregression and no lost pass. It does not replace failures with a mean or diagnostic-window score. No gate omission was apparent in the protocol text; implementation of those gates and actual outcomes require separate data/executor audit.

This review authorizes no promotion. Actual VST3/SDK-wrapper parity, saved-state compatibility, callback cost, supported architecture behavior and independent validation remain explicitly outside this four-file review and required before product adoption.

## Reviewed hashes

- H0.cpp: `9c72481e63c43d46464f505d1c66c8c77d53a969e8f23e757bda0c4c999a6812`
- H1.cpp: `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`
- H1.patch: `45abb39b38855b5833198d9a8cc75a478c8e8b39b3428a384386f3b2ffcda8c5`
- PROTOCOL.json: `420c7a7e9b184603af5b60d443ce563376866244d54055d4eaf81dc6c68dcb3e`
