# Equal-position Gain audit

This bounded study compares the committed raw208 implementation with the public
reference plugin at identical requested normalized Gain positions. Earlier fresh
v7/v8 suites deliberately selected different knob positions to match physical dB;
they do not establish equal-position behavior. The raw208 source declares
−24…+24dB; prior black-box evidence suggests the reference spans −36…+36dB.

The plan has64actual recordings: raw208ARM, raw209ARM/Intel, and reference,
×48/96kHz ×eight conditions. Five quiet
static anchors cover Gain0,.25,.5,.75,1; one quiet13event staircase includes
off-grid float32 values and immediate neighbors; two hot Gain sequences cover
F0/C0 and F.71/C0. Six new input files are prepared deterministically. Full raw
scores retain startup, level transitions, automation, and release tails.

`CONTROL-WORDS.json` freezes requested control words and parameter-only48/72span
float arithmetic hypotheses. The72span arithmetic is a hypothesis, not reference
parameter introspection. Root preselected a range-only raw209 candidate from
source and prior measurements before any fresh output. No extra arithmetic
candidate, audio fit, aligned output, fitted gain correction or
static/history-independent acceptance gate is included.

`prepare.py` creates inputs and plans only. `freeze.py` hashes the instrument,
analysis, controls, inputs, prior native model/framework, wrapper, actual bundles,
host, and environment. After root reviews the freeze and authorizes audio, the
explicit stages are:

```sh
python driver.py native
python driver.py render --role fatstack
python driver.py render --role candidate-arm64
python driver.py render --role candidate-x86_64
python driver.py render --role reference
python analysis.py
```

All32native predictions (16each raw208/209) must be published and hashed before
actual audio. Each ARM role's16actual outputs must equal its native predictions
bit for bit; Intel must be within1e−6FS of native209 before reference rendering.
Exact Intel words are separately reported. Native ABI is the prior reviewed nine-argument function with integer
status; outputs begin as NaNs and must be finite. Public metadata checks compare
initial requested/publichostcache normalized float32 words, requested event words,
and saved output peak words. Eventmetadata reports requested words; the frozen
host's eventreadback check uses1e−5tolerance and is not claimed exact.

Mapping ratios and fixed2x input-linearity checks are diagnostics. Their declared
headroom, activity, periodic-steadiness and linearity guards can limit a mapping
interpretation; every result remains in the raw primary comparison. A1e−6FS
engineering threshold is reported separately from exact sample-word equality.

The pre-freeze revision0 input-generation check caught a2.33e−10FS error in the
nominal periodic full/half relation. Its failed preflight and old input hashes are
retained. The corrected generator tiles one literal quarter-second float32 block
and halves the second3s exactly.

Current state before final review: inputs/plans prepared; no native or plugin
outputs generated. This finite study cannot establish exact identity for every
input, control setting or sample rate. Legacy plain-state recall belongs to the
separate source/state regression suite.
