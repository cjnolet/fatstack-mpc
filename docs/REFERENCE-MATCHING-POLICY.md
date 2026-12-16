# Reference matching policy

The current objective is to reproduce all measured Sausage Fattener behavior,
including persistent startup and control-history effects when supported by public
audio measurements. The user explicitly chose this on December 15, 2026 after
being shown that the reference's settled Color response changes with startup
timing despite identical knob settings. This supersedes the earlier requirement
that all settled responses be independent of control history.

The earlier static-control documents and frozen experiment reports describe the
requirements and outcomes at their respective checkpoints. Keep them intact.
New acceptance tests compare FATSTACK with the reference under the same input,
initialization, control events, timing and history. Comparisons between FATSTACK's
own histories are descriptive rather than a requirement that they all coincide.

The evidence supports a behavioral model, not arbitrary corrections. Use one
general target calculation and runtime state-transition mechanism when justified;
do not add per-recording, per-setting or history-indexed output/coefficient tables.
Do not insert fitted gains, alignment or trimming into primary accuracy scores.
Primary scoring retains complete raw stereo recordings, including startup,
automation, idle boundaries and tails. Identification parameters and conditional
fits must remain explicitly distinguished from independent validation.

Use only black-box audio/parameter interaction with the installed reference and
properly licensed public DSP/math sources. Do not inspect proprietary source,
disassembly or machine code. Preserve failed hypotheses, all regressions and
limitations. Freeze a general source hypothesis and genuine validation inputs and
artifacts before validation outputs; new data used for fitting becomes selection
data rather than an unseen validation set.

The raw 0.2.8 checkpoint passed its declared checks and fresh actual-plugin
validation as a partial numerical improvement; see the unity validation report. Measured signal-word agreement in
one path does not establish whole-plugin sonic identity. The remaining Color and
dynamics mismatches must continue to be reported honestly.

The raw 0.2.9 Gain correction passes its fresh encoding gates; 42/42 held windows are bitwise exact, while only 41/42 complete recordings pass 1e−6 FS and none is wholly bitwise identical. The remaining startup case and broad Color/dynamics errors remain open. These finite Gain results do not establish whole-plugin identity.

The other chat owns MPC UI, catalog publication and device feedback. Device
installation/restart requires an explicit instruction for that action and build.
The user subsequently requested the exact0.2.21 installation here and approved
restart after saving; see mpc-skin/integration-v0221/deployment.json. That completed
authorization does not cover a new candidate or automatic future updates. Preserve and reconcile its
committed UI changes before a later common-core package; no DSP package may
overwrite its device work implicitly. Commit and push completed work to the
existing codex branch without force-pushing. Task-only unsigned commits remain
authorized; global Git signing configuration must remain unchanged.

Iteration10 rejects detector-input rounding and the standard-log compressor
candidate under their original complete-record gates. The latter improves a
startup case and isolated reduction constraints but regresses hot automation,
Color and temporal conditions. Keep raw209/MPC0.2.21; do not promote from a
diagnostic improvement alone. The new all-float reduction constraints remain
conditional on their documented reference graph, not observations of private
reference state. Complete raw scoring, all failed gates and lossless evidence
storage remain mandatory. See measurements/refinement-v10-2026-12-15/README.md.

Iteration11 reconciles the independently recorded three-knob benchmark and
rejects an isolated first-Color-wake change under its original 822-record gates.
All 822 baseline/refactor recordings first reproduce the current actual VST3
exactly. Preserve the broad joint-control failures alongside isolated-path
successes. A silent-first Color instrument fails its declared matched-zero
sign predicate; its small floor explanation does not retroactively pass that
gate or authorize coefficient extraction. A new current209 trace replay also
preserves the conditional same-rounded-ratio/different-reference-reduction
conflict, so a helper-only retune cannot solve that fixed graph. No new DSP is
accepted. See measurements/refinement-v11-2026-12-15/README.md.
