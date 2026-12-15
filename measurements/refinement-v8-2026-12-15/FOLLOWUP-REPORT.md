# Follow-up checkpoint after 7ecabcd

The user now explicitly prioritizes reproducing **all measured reference
behavior**, including persistent startup and control-history effects. This
supersedes the earlier own-static-response requirement; old frozen reports retain
their original requirements and results. See `docs/REFERENCE-MATCHING-POLICY.md`.

New controlled measurements distinguish startup-conditioned Color responses. At
96 kHz and fixed Color .11, the effective low-frequency denominator/numerator
coefficient sums are near 114/84 lattice units with audio at startup, and near
149/149 after eight seconds of silence before the same audio. The matched C0 live
outputs are byte-identical. These conditional fits do not identify individual
coefficient words or a complete implementation. No per-setting or history-indexed
lookup is introduced.

The scalar-audio candidate applies measured float multiplication order:
reduction before makeup, followed by split limiter normalization. Its signal
detector, Color model, controls and unmeasured-rate fallback remain unchanged.
It reproduces all 576,102 stereo words in the original quiet uncompressed
selection probes, passes the 1,056-case broad selection and sanitizer/edge tests,
and preserves all 144 tested fallback outputs exactly. Its version-only 0.2.8
private build passes native/ARM32/ARM64 validation and all 19 SDK simulator checks.

Independent fresh validation contains 102 conditions per actual product role
(72 main audio, 24 silence, six reused odd-block audio) at 44.1/48/96 kHz. All
33,901,536 new ARM words equal both the native model and Intel actual output.
Mean complete raw reference RMS improves at every rate; all regressions remain
listed. **Eight of nine declared gates pass.** One preexisting quiet sample at
96 kHz differs from the reference by one ULP, 5.551115123e-17 FS. The baseline,
candidate and both architectures share that word. This is not an identical match
or a promoted release. Combined Color/automation cases still have large residuals
(fresh main worst maxima approximately 1.479/1.318/1.160 FS by rate).

Two technical metadata-verifier failures are retained with additive, separately
frozen corrections. The first checked a JSON-rounded peak with excessive double
precision; the corrected verifier requires exact peak float words. The second
confused the public VST3 controller's cached normalized coordinate with an
internal plain-value roundtrip; public readback is checked against the exact
requested float word. Source, native DSP mapping, recordings, primary metrics and
acceptance gates were unchanged; reference and baseline recordings were reused
without rerendering. The actual ARM/native equality gate independently verifies
the modeled DSP mapping.

The float-target/float-state Color trial is retained as rejected: it worsens broad
raw error, and its own-static differences were also recorded under the old
contract. Mathematical checks, history inventories and failed instruments remain
explicitly identified as research. The current product source stays at 0.2.7
during further mechanism work. No VST3 install, MPC install, restart, catalog
publication or release tag occurs in this checkpoint.

Generated audio, numerical arrays, libraries and caches remain local. Selective
manifests retain complete source, per-case results, hashes and limitations. The
private candidate archive includes the unchanged previously approved background
asset for reproducibility; no artwork is edited.
