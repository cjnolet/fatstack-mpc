# Actual VST3 verification

All **1,102 actual VST recordings** match the locked native audio data and raw
reference metrics exactly:

| Actual artifact / dataset | Exact comparisons |
|---|---:|
| 0.2.6 candidate, fresh main + reused odd conditions | 243 |
| 0.2.5 baseline, same fresh conditions | 243 |
| 0.2.6 candidate, legacy matrix/reused suite | 616 |
| Total | 1,102 |

Candidate executable SHA-256:
`0a162d987e0995a6db562529514728681937e189944463c2c4b5874569120e24`.
Baseline executable SHA-256:
`732684206d48ebe813ffb4038ef2d2bca128460fbcb8c9f85c3cd86ac3ad8536`.

The fresh candidate source remains `c6f67baa…`, with no model changes after the
primary freeze. The legacy expected audio hashes come from parent processing
source `431d5f48…`; metadata/comment-only lineage to the candidate was verified.
The frozen host and original host-style plans render both actual artifacts.
No fitting, alignment, gain normalization, startup removal or new reference
plugin rendering occurs in this verification.

This proves that the native comparison metrics describe the signed artifacts.
It does not establish equality to Sausage Fattener. The fresh main suite is
168 audio comparisons; another 48 odd-block audio comparisons reuse its input
waveforms. Silence controls are separate, as detailed in the parent report.

`FROZEN-BEFORE.json` pins artifacts, expected outputs, input/reference files and
verification code before actual rendering. `RENDER-PROVENANCE.json` retains
all 1,102 actual WAV hashes. `PROOF.json` records audio hashes and exact metric
equality for every comparison.

The first concurrent rendering attempt encountered shared output-directory
creation failures; its logs and partial outputs are preserved under
`orchestration-attempt1/`. The common parent was explicitly created, then the
unchanged frozen script reran successfully. No first-attempt output is used in
the proof. See `ORCHESTRATION-ATTEMPT1.json`.

Reproduction: `tools/verify_actual_full_plugin_v6.py`. Create the common
`generated-renders/` parent before running the frozen `render` command. Generated
WAVs, helper binaries and local input symlinks remain local artifacts.
