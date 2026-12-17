# Original source contracts retained unchanged

`tools/test_model_v2.py:CPP` retains seven fixed FastApprox Float outputs,
lookup endpoint/boundary/Color-limiter assertions, finite/bounded stress across
valid and invalid rates, nonfinite audio and parameters, reset, alias and
negative-Gain settling. Finite Gain settings in the stress/preset/settle loops use
only −24 through +24 dB; no old Gain endpoint equality is asserted.

`V5/native-candidate/run_checks.py:EDGE_CPP` retains edgeSequence including
0/1/31/63/64/65/odd/oversized frames. In blockCheck(), only separate.process()
receives the zero-frame null-buffer call, while shared does not; exact later
separate/in-place comparisons establish state no-op. Canaries, mono-to-stereo,
inactive output preservation, moving controls/reset and one-second idle/reentry
assertions remain. Its edgeRates retains 0, −1, NaN and both infinities.

`V6/candidate/sanitizer/run_checks.py:WAKE_CPP` retains delays
1/7/31/32/33/63/64/65/79; independently fixed Float coefficient words predict
the exact HP2 first feedthrough without advancing its phase asleep. Each replay
retains an inserted null empty call, reset and exact in-place comparisons.
Direct IdleGate assertions retain exact threshold, next Float above threshold,
independence, zero-count quiet preservation, output-tail retention, awake at
7999/8000 samples and sleep at exactly one second. Fixture loops load every
original complete stereo recording and compare every sample against its own
unchanged tolerance, with exact reset/in-place replay.

`V6:HELPERS` retains its original RIFF/WAVE stereo Float32 reader and shape
assertions. `V7/sanitizer/results/FIXTURES.json` is the original 32-row explicit
metadata source: 16 cold 44.1k HP1/HP2 cases at 2e-18 allowance and 16 isolated
48/96k HP1/HP2 cases at zero allowance. Metadata-declared hashes are copied only
by reference; no fixture bytes were opened during preparation.

The V7 driver and DECLARATION establish the exact historical composition and
sanitizer recipe. Our source metadata checker reconstructs that composition
without imports and proves each bound C++ text differs only by core include.
No assertion or expected Float coefficient word was edited.
