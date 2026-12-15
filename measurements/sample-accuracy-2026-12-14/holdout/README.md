# Independent sample-domain holdout

Created December 15, 2026. Seven new deterministic float32 stereo input files at each of 44.1, 48, and 96 kHz are frozen under input-*/manifest.json. Each lasts 4.25 seconds plus 53 samples. Seed 2026121501 and file hashes are recorded. Reference renders use locally installed Sausage Fattener 1.4.1; baseline renders use the preserved FATSTACK 0.2.0 bundle.

There are six control cases at each rate: three arbitrary off-grid Fatness/Color pairs, two known corner controls, and one previously unused combined automation trajectory. Four event frames deliberately avoid normal block boundaries. Gain positions use the measured reference 72 dB span and the candidate’s 48 dB span to request overlapping −9 / +9 / −3 dB settings. There is no output level fit.

## Holes in the previous broad suites

- Static regular grids do not establish behavior at arbitrary control positions or during new trajectories.
- Warm full-spectrum sweeps intentionally reduce initialization effects; a separate complete cold-start suite is needed.
- Isolated impulses and fixed fades do not fully exercise alternate-channel detector linking, unequal phases, and held-channel carriers during strong opposite-channel keys.
- Existing silence tails were mostly shorter than the approximately 1 second stage-idle interval. Subthreshold nonzero carriers across longer gaps are needed to distinguish bypass/idle from processed silence.
- Some existing automation events aligned with convenient frame multiples. Odd event boundaries can alter host chunk splitting and expose scheduling differences.
- Similar power spectra do not establish sample equality. Raw maximum and RMS differences must remain primary, with no corrective alignment or normalization.

## New probe files

1. Digital silence, counted separately.
2. Signed impulse amplitude ladder on alternating channels at previously unused onset phases, including overload.
3. Quiet independent carriers with alternating-channel signed transient keys.
4. Near-Nyquist AM/FM and independently modulated low-frequency carrier.
5. Opposite-polarity stereo material with a sudden unequal-balance segment.
6. Active bursts, more than 1.4 seconds of subthreshold nonzero carriers, gaps, and activity re-entry.
7. A new seeded sparse-band/percussive/tonal sequence, described as procedural material rather than recorded music.

The suite contains 126 paired cases: 108 with audio and 18 named digital-silence controls. Input hashes, output hashes, plugin binary hashes, rate, blocks, normalized controls, and exact event frames are recorded or checked. All renders use 128-frame blocks and the same host's event-boundary splitting.

The analyzer verifies complete automation parameter maps separately for the reference and candidate, frozen plan hashes, declared frame counts, and decoded audio boundaries. The original reference and baseline provenance records predate render-time plan/input metadata capture; those fields are explicitly labeled as post-render verification against the saved manifests and frozen audio. Later renders capture them at render time. [Analyzer validation](../validation/holdout-analyzer-checks.json) confirms that changed event values, plan drift, incorrect frame metadata, and equally truncated output pairs are rejected.

## Baseline result

The frozen 0.2.0 baseline meets raw maximum sample error ≤ 1e-6 in 0 of 108 audio cases. Maximum difference is 0.898587 FS. Mean per-case raw error RMS is 0.005345; median relative waveform error is −50.15 dB. All 18 digital-silence controls meet numerical tolerance and are excluded from the audio aggregates.

The largest baseline discrepancies occur in combined parameter automation, not in the average level metric. Detailed old-baseline values are in analysis-baseline020/REPORT.md, results.json, and cases.csv. This is not an assessment of a later evolving candidate.

## Evaluate an evolving candidate

From the project root, with the existing Python environment and JUCE offline host:

```sh
python tools/research_sample_holdout.py render \
  --plugin /absolute/path/FATSTACK.vst3 --label candidateXYZ
python tools/research_sample_holdout.py analyze \
  --candidate-label candidateXYZ \
  --output measurements/sample-accuracy-2026-12-14/holdout/analysis-candidateXYZ
```

Reference and preserved-baseline files are already rendered. Choose a fresh label for every new candidate; the renderer never overwrites prior output. To regenerate in a fresh root, run generate, then render with --reference-parameters for the reference and ordinary parameter mapping for candidate/baseline.

This suite was not used to fit the initial improved candidate. If its failures are used for further fitting, it becomes regression data and another unseen suite must be generated. A finite suite can falsify sample equality but cannot prove universal identity or perceptual equivalence.
