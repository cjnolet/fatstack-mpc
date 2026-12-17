# Musical baseline diagnostic and blinded ABX kit

Completed 12 genuinely fresh musical reference records: two deterministic synthetic stereo arrangements, 3 seconds, 48/96 kHz, F0C25/F50C25/F50C100, Gain0 dB/Output0 dB/block128. Unchanged c655 H0 and unchanged H1 were independently compiled with strict math flags. All159 current H0 goldens match exactly; H0/H1 match word-for-word on all12 probes. No DSP candidate, improvement or product adoption is claimed.

`run.py` defines the seed202612170101, MIDI notes, amplitudes, timing and envelopes. `FROZEN-BEFORE.json` hashes source/protocol/input/build inputs before native renders. `PREDICTIONS-BEFORE-REFERENCE.json` freezes all24 native arrays plus binaries before any licensed reference capture. `BUILD.json` retains exact commands/logs. `REFERENCE-PROVENANCE.json` hashes public-host outputs; six manifests confirm zero warmup/no latency compensation. Reference logs and fullraw float32 WAVs retained; all native stereo arrays retained as lossless .npy.gz. No lag fit, trimming, normalization or gain fitting entered numerical comparisons.

An initial harness forgot automation when checking existing goldens and failed on v7/v7ref84/0880 BEFORE reference capture. Its complete frozen artifacts are preserved under `attempt1-event-harness-failure/`. The corrected run applies exact event schedules and passed all159; this failure did not produce a reference or select a DSP change.

The root frozen `shared/perceptual.py` hash9a7abb2144d5f3ab79516e82026ac1a8b62b1cf48e4254970e6340240b6f5c08 was verified in `SCORE-PROVENANCE.json` before the final rescore. `PERCEPTUAL.json` retains full features/statistics and declared active masks from that source. Mean heuristic loss0.029956224971507562dB for both H0/H1, no material improvement, no proxy promotion. All12 old raw1e-6 peak gates fail; all raw errors remain. H1 relative to H0: zero improved, zero regressed RMS/peak. These are screening features, not audibility thresholds.

| Record | Raw RMS FS | Raw peak FS | ERB abs p95 dB |10ms envelope abs p95 dB| ILD abs p95 dB | Heuristic loss dB |
|---|---:|---:|---:|---:|---:|---:|
| 48000/bass-percussion/F0C25 | 0.000136023355 | 0.00226706266 | 0.00722821 | 0.00872661 | 0.000984808 | 0.00530623 |
| 48000/bass-percussion/F50C25 | 0.00056942273 | 0.0103703141 | 0.0245569 | 0.00843391 | 0.00997242 | 0.00969488 |
| 48000/bass-percussion/F50C100 | 1.27556072e-06 | 2.87890434e-05 | 9.75463e-05 | 7.35085e-06 | 8.89846e-05 | 4.16785e-05 |
| 48000/chords-transients/F0C25 | 3.18645419e-05 | 0.000614697114 | 0.00349209 | 0.00291015 | 0.00029921 | 0.00207754 |
| 48000/chords-transients/F50C25 | 0.000269218014 | 0.00580199435 | 0.00971498 | 0.00280706 | 0.00497937 | 0.00363163 |
| 48000/chords-transients/F50C100 | 7.87543381e-07 | 2.47955322e-05 | 6.33625e-05 | 5.65691e-06 | 3.70108e-05 | 1.51674e-05 |
| 96000/bass-percussion/F0C25 | 0.00207480859 | 0.0100882947 | 0.138039 | 0.185268 | 0.00400959 | 0.082004 |
| 96000/bass-percussion/F50C25 | 0.013553883 | 0.0440168381 | 0.484146 | 0.178415 | 0.222236 | 0.179756 |
| 96000/bass-percussion/F50C100 | 2.51910897e-06 | 5.2690506e-05 | 0.000224009 | 4.90712e-05 | 0.000118877 | 9.81406e-05 |
| 96000/chords-transients/F0C25 | 0.00043890219 | 0.00205872953 | 0.0297569 | 0.035579 | 0.00107129 | 0.0264876 |
| 96000/chords-transients/F50C25 | 0.00361590396 | 0.0171088576 | 0.144176 | 0.0329313 | 0.0681835 | 0.0502337 |
| 96000/chords-transients/F50C100 | 2.1200682e-06 | 5.32269478e-05 | 0.000320514 | 4.95412e-05 | 0.000187824 | 0.000128095 |

`listening/index.html` is a self-contained local listening UI with36 relative PCM24 WAVs. Open it directly, or serve this folder with `python3 -m http.server 8000` and visit `/listening/`. Each of24 trials randomizes A/B and X and trial order;12 compare baseline/reference and12 compare baseline with an intentionally added +3dB250Hz RBJ low shelf. Comparison identities and positive-control labels appear only after Reveal. Replay/reset/unsure/response download are implemented. Reveal disables further scoring until reset. No human responses have been collected. The control is an intended positive control, not a measured listener detection result.

All listening WAVs receive the same fixed0.5 scale to preserve headroom and PCM24 conversion; maximum original control peak1.4453FS (no converted clipping). No per-file level matching. Numerical metrics use original float arrays. Browser/OS resampling remains a listening limitation; self-test identities are concealed in the UI, not cryptographically secured against source inspection.

Actual checks: independent strict compilation and159 golden exact checks;24 fresh native arrays finite;12 fullraw comparisons;36 WAV headers/frame counts; Node JS syntax; mocked DOM behavior exercising A/B/X playback path selection, concealed answers/export, response recording, next, reveal12 controls and reset. No interactive browser or human listening result is asserted. `test-page.cjs` reproduces the UI logic checks.

Prior three20-worker tables were reviewed. Their numerical failures and round3 fresh-validation failures remain unchanged. Musical source coverage is two synthetic short arrangements, no vocals/recordings/long-term sessions or automation; this kit cannot establish inaudibility, listening equivalence or improvements. These captures are now known selection data for later candidates unless their own predictions predate these references.
