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

The other chat owns MPC UI, catalog publication and device feedback. Do not
install or restart the MPC from this work stream. Preserve and reconcile its
committed UI changes before a later common-core package; no DSP package may
overwrite its device work implicitly. Commit and push completed work to the
existing codex branch without force-pushing. Task-only unsigned commits remain
authorized; global Git signing configuration must remain unchanged.
