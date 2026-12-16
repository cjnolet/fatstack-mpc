# Color25 direct instrument with explicit underflow alternatives

The successor instrument passes all ten declared causal/metadata/parity gates, independently reconstructed by the corrected v2 auditor. This establishes instrument feasibility only. Full raw sonic agreement still fails: **20 of24 conditions fail the1e-6 FS criterion**, 4 pass, and 0 are byte-exact. The worst complete max error is **0.00026293090922990814 FS** (`main-cold/quarter/zero.wav`); worst complete RMS is **3.3034286356763445e-05 FS** (`main-cold/quarter/positive_full.wav`). No DSP coefficient, correction or runtime change was made by this study.

## Design and provenance

The frozen24-condition design is unchanged:96kHz,128-frame host block, Fatness0, Color.25 main and Color0 negative controls; cold and8-second silent-first histories; quarter/eighth Gain scalars; zero and signed2^-17/2^-18 left impulses. The117.04457092285156Hz right guard is primed at.03125FS for24000 frames, then continues at9.8e-6FS. Probe onset is2.5seconds into the shared suffix, with all16384 probe frames and37 extra frames retained. The same-Gain no-op event remains at relative frame168000. Complete stereo prefixes, prime, events, original levels, zero signs and tails are primary; no fitted alignment, gain, trimming or floor correction is used.

The predecessor `../color25-direct` remains **failed**: its gradual-only inverse rejected1564 late left-tail positions (offsets at least11738), all outside the both-normal domain. No actual H2/reference rendering occurred in that failed study. Its freeze, native predictions and failure receipt are unchanged. The successor adopts those exact24 native WAVs by hash; these reused, already-known native results are feasibility evidence, not new blind predictions.

A separately frozen exact-math extension adds named gradual, FZ-after-RNE and FZ-before-RNE scalar maps, retaining signed zeros, real/binary64 alternatives, complete symbolic Float inverse intervals and all ambiguity labels. Minimum-normal observations use exact boundary cells; only strict interior-normal outputs use the simple lifted-word shortcut. The initial source-review min-normal counterexample and unexecuted attempt remain archived. No tail is omitted and no arithmetic mode may change by sample: one global model must survive every main pair. The owned SDK's denormal scope motivates the hypotheses; it does not establish the reference's private mode or precision.

## Results and interpretation

Actual H2 matches all24 adopted native recordings byte-for-byte. The independent auditor reconstructs all24 complete H2/reference score rows over30,740,208 raw stereo words. For the reference, all327680 main quarter/eighth stereo pairs are compatible, with zero incompatible positions and zero boundary/underflow positions; all three scalar maps survive globally. This normal-domain result therefore does not identify a unique underflow policy or prove Float internal state. Native/actual H2 retain the two FZ maps globally, preserving the predecessor's gradual-only tail failures.

The right channel is invariant across the left zero/sign/level probes, scalar-word relations pass, and conditional activity/timeout gates pass. Reference conditional right-activity traces have longest quiet runs384frames, below the96000-frame timeout; observed downstream strict-quiet preprobe runs are211648frames at quarter and212096 at eighth in both histories. All four Color0 negative cases share one feasible unsigned floor-amplitude interval, unchanged from the declared prior: `(19342813*2^-84,19342815*2^-84)`, open at both ends. No amplitude is selected or applied.

These interventions support the declared sleep/stage-order interpretation under the inherited topology. They do not uniquely observe private HP/Gain state, establish literal input to an isolated Color kernel, prove stationarity/LTI/zero state, locate or bound unknown forcing, or authorize coefficient extraction. The old V11 extraction-false result remains false. Future generic early-family constraints remain explicitly conditional; all raw zero/full-tail failures must remain separate and visible.

## Metadata audit caveat

The original frozen independent auditor stopped during H2 metadata validation before H2 gate/parity scoring because it compared JSON binary64 event decimals as whole numbers. The v2 adapter was declared and frozen **after H2 metadata and producer success were known**, before its own corrected execution; it is a transparent representation repair, not a newly blind H2 audit. It requires exact event object keys/count/order, frame values, parameter key sets and requested binary32 words, rejecting adjacent words or missing/extra keys. No epsilon, event omission, audio rerender, physical gate or scoring change was introduced. Original auditor source/freeze/failure/execution receipts remain preserved. Corrected v2 independently verifies eight metadata manifests per actual role and every full raw score.

## Complete raw condition scores

Every condition below is preserved, including failures. Full per-channel/window/word-distance/zero-sign statistics and the12 planned cold/silent suffix interventions remain in `RESULTS.json` and the independent audit; the table rounds metrics for readability.

| Condition | Complete max FS | Complete RMS FS | Words >1e-6 | 1e-6 gate |
| --- | ---: | ---: | ---: | :---: |
| main-cold/quarter/zero.wav | 0.0002629309 | 3.303429e-05 | 27264 | FAIL |
| main-cold/quarter/positive_full.wav | 0.0002629309 | 3.303429e-05 | 27264 | FAIL |
| main-cold/quarter/negative_full.wav | 0.0002629309 | 3.303429e-05 | 27264 | FAIL |
| main-cold/quarter/positive_half.wav | 0.0002629309 | 3.303429e-05 | 27264 | FAIL |
| main-cold/quarter/negative_half.wav | 0.0002629309 | 3.303429e-05 | 27264 | FAIL |
| main-cold/eighth/zero.wav | 0.0001314655 | 1.662778e-05 | 25892 | FAIL |
| main-cold/eighth/positive_full.wav | 0.0001314655 | 1.662778e-05 | 25892 | FAIL |
| main-cold/eighth/negative_full.wav | 0.0001314655 | 1.662778e-05 | 25892 | FAIL |
| main-cold/eighth/positive_half.wav | 0.0001314655 | 1.662778e-05 | 25892 | FAIL |
| main-cold/eighth/negative_half.wav | 0.0001314655 | 1.662778e-05 | 25892 | FAIL |
| negative-cold/quarter/zero.wav | 4.154331e-15 | 1.300379e-16 | 0 | PASS |
| negative-cold/eighth/zero.wav | 3.499225e-15 | 1.023396e-16 | 0 | PASS |
| main-silent-first/quarter/zero.wav | 8.740462e-06 | 5.705882e-07 | 22475 | FAIL |
| main-silent-first/quarter/positive_full.wav | 8.740462e-06 | 5.705882e-07 | 22475 | FAIL |
| main-silent-first/quarter/negative_full.wav | 8.740462e-06 | 5.705882e-07 | 22475 | FAIL |
| main-silent-first/quarter/positive_half.wav | 8.740462e-06 | 5.705882e-07 | 22475 | FAIL |
| main-silent-first/quarter/negative_half.wav | 8.740462e-06 | 5.705882e-07 | 22475 | FAIL |
| main-silent-first/eighth/zero.wav | 4.370231e-06 | 2.852941e-07 | 20119 | FAIL |
| main-silent-first/eighth/positive_full.wav | 4.370231e-06 | 2.852941e-07 | 20119 | FAIL |
| main-silent-first/eighth/negative_full.wav | 4.370231e-06 | 2.852941e-07 | 20119 | FAIL |
| main-silent-first/eighth/positive_half.wav | 4.370231e-06 | 2.852941e-07 | 20119 | FAIL |
| main-silent-first/eighth/negative_half.wav | 4.370231e-06 | 2.852941e-07 | 20119 | FAIL |
| negative-silent-first/quarter/zero.wav | 1.581174e-15 | 3.010957e-17 | 0 | PASS |
| negative-silent-first/eighth/zero.wav | 7.905868e-16 | 1.50728e-17 | 0 | PASS |

No coefficient/kernel/full-sonic identity claim follows from passing the instrument gates. Root must separately approve extraction after reviewing its frozen generic executor, successful synthetic controls and these physical/audit receipts.
