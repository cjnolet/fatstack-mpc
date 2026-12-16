The independent frozen auditor reconstructs all producer results exactly (audit PASS), and confirms that the 24-output native C25 instrument fails its declared common-real-and-Float-family gate. Nine other gates pass. The producer correctly stopped before actual H2 and reference rendering. This is an instrument failure, not a new reference-matching result.

There are 1,564 incompatible paired stereo positions out of 327,680. All occur in left-channel impulse tails, with 782 distinct pairs repeated between cold and silent-first histories. Each history has 186 failures for each full impulse and 205 for each half impulse. Zero-left and right-channel pairs have no failures. The first half-impulse failure is offset 11,738 (`80873291/80000000`); the first full-impulse failure is offset 13,315 (`80ca84c6/80000000`). All failed pairs are in the recorded zero/subnormal/FTZ ambiguity family and have a nonempty FTZ-real alternative. That alternative is retained as evidence and does not change the frozen gradual-RNE/Float conjunction or make this instrument eligible.

Right-channel probe invariance and q=2e pass. The declared center-lift activity test has a maximum quiet run of 384 frames for every history/scalar. Quarter stereo is strictly quiet for 211,648 frames before the probe; eighth for 212,096. Native C0 negative controls match raw stereo input exactly. The separate conservative common-real activity diagnostic has 448 incompatible samples per history and a 448-frame longest run without a definitely hot chunk; it remains conditional and non-gating.

The raw/even companion was created after native outputs existed. Its original unfinished source is preserved in `raw_even-original-preparation.py.txt`; `RAW-EVEN-DECLARED-AFTER-NATIVE.json` explicitly records this chronology. No pre-output companion freeze is claimed. The primary auditor source and its genuine pre-output freeze are unchanged. A separate read-only reviewer checked the companion formulas and chronology requirements. Raw sign/even and normalized zero are zero in these native windows. Raw full-minus-half maxima are 9.397793016970971e-38 at quarter and 1.8731607230215957e-37 at eighth, well below the old diagnostic limit. These algebraic statistics do not amend eligibility or establish LTI, private Float state, or isolation.

No DSP/plugin library was loaded, no audio was rendered by the auditor, and no traces, production source, Git, UI, device, off-grid holdout or reserved C.067 scores were changed. No bias was selected or applied. No kernel or coefficient was extracted; the old V11 C1 extraction failure remains unchanged. Any new instrument requires its own declaration and authorization.

Evidence:

- `AUDIT-native-h2.json`: dd98379b2904ce0d542b999fa9fccbbbea5baf21451fb0878a7a5edee6b0ff27
- Genuine primary auditor freeze: 0a93c77e50ba417f8e205ac9b4c91705347f125a9d36f58bfba0e62407c16e15
- Post-native companion declaration: c0b37e5eccebb70cd59611a7e6a56f1fea08d5f76683a226ab39a74d30f34435
- `RAW-EVEN-native-h2.json`: 8814f6d3c4ee17d43cc18300640af7986f46607f68e08156e01e40f586d4c377
