# Frozen validation protocol for 0.2.4

This suite was prepared before rendering any outputs, with deterministic seed
2026121512. The locked DSP source SHA256 is
8de1be7ed587027b1a3bdaaaf58b375cc8b8641b9a28ba2f8c24ce0529b8c056.
The old frozen plugin is version 0.2.3; the new frozen plugin is version 0.2.4.
No parameters or source models will be fitted or changed from these observations.

There are 48 reference comparisons per candidate: 36 audio and 12 named-zero
cases, at 44.1, 48, and 96 kHz. All recordings are shorter than 2.651 seconds.
Three fresh procedural signals use tilted random phases, sparse pulse bands,
and offset alternating stereo keys. Dense coverage includes 257 frequencies
from 20 Hz through .49 Fs. New static Colors are .17, .58, and .87; combined
Fatness/Color/Gain automation uses odd sample positions and Gain ±11 dB.

Comparisons use complete raw recordings with no alignment, normalization, level
fit, or latency compensation. The absolute sample tolerance is 1e-6. Silence is
reported separately because relative RMS error is not useful at its tiny floor.
All failures, regressions, samples above tolerance, and worst positions will be
retained. Reports include per-rate summaries and counts of improved RMS and
maximum error. A better summary metric does not turn a failing case into a pass.

`prepared-source-inputs-plans.json` freezes source, the validation script, inputs,
and parameter plans before candidate binaries are ready. At render time,
`frozen-before.json` also freezes the host, reference and candidate plugin trees,
and frozen release source manifests. The same hashes are checked after rendering.
Output WAVs and host manifests receive separate hashes. Existing frozen renders
will never be overwritten by the validator.

Reproduction script: `tools/validate_unseen_v024.py`; `--prepare` runs only the
preparation stage. The default mode renders and analyzes after artifact readiness.
No hardware action, installation, or deployment belongs to this validation.
