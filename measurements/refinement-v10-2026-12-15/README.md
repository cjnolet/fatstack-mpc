# Compressor matching investigation — iteration 10

**No DSP change is accepted.** Production remains raw/Desktop 0.2.9 and MPC 0.2.21, source checkpoint `30ac3e959d77d0dabc5dd3a1bf74b753a89833ea`. The detector-input and standard-log candidates both fail their complete-record selection gates. Their isolated improvements do not justify replacing the current processor. The installed MPC 0.2.21 remains unchanged by this investigation.

This work uses the licensed installed reference through public audio/parameter interaction, retained synthetic recordings and owned/public source only. Complete raw stereo recordings remain the primary score: no normalization, fitted output gain, alignment, trimming, omitted failures or sample corrections. Reference identification, candidate selection and independent validation remain distinct. No new candidate reached independent validation or release.

## What the new measurements establish

A separately frozen pulse/quiet-witness experiment produced twelve actual FATSTACK and twelve actual reference recordings at 44.1, 48 and 96 kHz, with Gain fixed at 0 or +36 dB, Fatness/Color zero. Every FATSTACK output matches the pinned raw209/H2 native predictor bit for bit over 15,425,992 sample values. All reference metadata and fixed control readbacks verify.

The original instrument failed before any actual-plugin render: both 44.1 kHz low companions clipped during cold startup. That complete-record guard remains failed. A separate, explicitly narrower study examines release only in the fixed live 0.3–2 second interval; its complete raw scores still include the clipped startup, prefixes and tails. All six paired late-window checks pass for native, actual FATSTACK and reference. These guards support conditional inference, not a direct observation of private state.

Full raw accuracy in that new identification cohort is 4/12 within 1e−6 FS, with zero whole-record bitwise matches and a worst error of 6.473064422607422e−5 FS. All four passes are low-level companions at 48/96 kHz. The 44.1 kHz startup failures remain in every primary score.

An all-float inverse accounts for each existing compressor/limiter float boundary, enumerating every possible hidden input and reduction word rather than assuming only final rounding. An owned-source visibility/trace instrument reproduces all twelve complete audio outputs exactly. All 9,996 own-source constraints pass; every one of 4,998 reference constraints is nonempty. At all 642 active-compression query points, the current reduction lies above every allowed reference word: FATSTACK compresses less. All 4,356 inactive query points match. This is finite, conditional evidence under the documented common-path/uncompressed-companion graph; it is not proof of a proprietary implementation.

## Tested changes and preserved rejections

| Study | Outcome |
| --- | --- |
| [Detector input boundary](detector-input-boundary/REPORT.md) | Rounding only the detector input on current raw209 fails 3/9 gates. Startup is unchanged; two hot RMS scores improve and two regress. Accuracy stays 58/67 within 1e−6 FS. Rejected. |
| [Startup bounds](startup-planning/BOUNDS-REPORT.md) | Current and two exact 2.69 ms attack interpretations, each with double/float Gain boundaries, fail 1,631 reference points. Own-source controls pass. |
| [Reciprocal power](startup-planning/RECIPROCAL-REPORT.md) | Positive-power reciprocal formulations retain 1,593–1,596 failures. No full-model candidate follows. |
| [Release and clock](startup-planning/RELEASE-CLOCK-REPORT.md) | A constant detector-coordinate factor, a free initial attack state, standard float-envelope alternatives and a one-sample delay do not close the constraints. |
| [Power operation order](power-operation-order/REPORT.md) | Twelve general float/FMA order variants close none of the 1,631 reference failures; alternatives break own-source constraints. |
| [Standard-log scalar check](power-standard-log/REPORT.md) | Four standard-log/public-exp hybrids close 74 failures but leave 1,557; the near-full-closure gate remains failed. |
| [New exact-R scalar screen](f0-power-hybrid-screen/REPORT.md) | H1 lowers active reduction-distance RMS by 63.8%, with 636 improvements, six ties and no regressions, but zero exact active closures. This dimensionless gain diagnostic is not an audio score. |
| [Complete standard-log trial](standard-log-whole-model/REPORT.md) | The 88-condition full-processor trial fails 3/9 partial-selection gates. Startup improves, while hot automation and Color/temporal groups regress. Rejected. |

The standard-log full trial preserves all twelve quiet/static Gain-audit controls and all 42 held Gain-confirmation windows. Its targeted startup maximum improves from 6.192922592e−5 to 5.078315735e−5 FS, and RMS from 1.477993589e−6 to 9.08396e−7 FS. However, hot mean RMS worsens from 9.44857e−6 to 1.34111e−5 FS at 48 kHz and from 9.48010e−6 to 1.18902e−5 FS at 96 kHz. The complete 88-condition mean RMS worsens from 1.76998e−6 to 3.01274e−6 FS; the 65/88 tolerance passes and seventeen whole-record exact matches are unchanged. Every individual regression is retained. No threshold was changed after output to accept it.

The 522-condition [Color/history metadata corpus](power-reciprocal-planning/README.md) reconciles current Gain-center plans to original reference manifests. It is prepared for future safety checks; it was **not rendered** for these rejected candidates and establishes no new accuracy result.

## Source and evidence

Canonical raw209 SHA256 remains `094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b`. The accepted Gain mapping, H2 desktop adapter, approved Gain–Fatness–Color layout, all plugin identities/parameters and wrapper behavior remain unchanged. Provisional version210 source under research directories is explicitly rejected experiment material, not raw0.2.10 or a plugin release.

Each study retains its original freezes, all failures, sources, public licenses, artifacts/recording hashes, metadata and complete result records. Large textual JSON is stored as deterministic gzip with exact-byte roundtrip verification; see [archive instructions](checkpoint-text-archives/README.md) and the supplemental archive manifest. This is lossless storage, with no removed rows or changed numerical values. Restore original JSON paths before replaying scripts. WAVs, arrays, executables, libraries, binary states and build caches remain local with provenance hashes.

The next useful target is one general compressor state/gain law that explains both the exact reduction constraints and hot control trajectories. A local improvement at static Gain cannot substitute for those broader checks. No new DSP package, device action, Mac plugin installation, public release or catalog change occurs in this iteration.
