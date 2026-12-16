# Fixed cold/warm causal-onset and reported-latency check

This prepares 12 shared public stimulus WAVs and one fixed 54-condition study.
There are three rates (44.1/48/96 kHz), three host blocks (64/127/128), three
Color settings (0/.25/1), and two startup modes. Fatness is zero, normalized Gain
is .5, and raw FATSTACK normalized Output is .8. The reference has no Output
parameter. Eighteen rate/block/mode jobs contain three Color cases and two
WAVs each: 108 output WAVs per role.

Warm inputs have a right-channel 1 kHz sine at amplitude1/32 from frame0 through
EOF, with the left impulse at2*Fs+17. Cold inputs have no right guard and a left
impulse at frame17. The pulse is exactly1/16; each matched control omits only
that pulse. Each file retains exactly2*Fs+31 samples after the impulse sample.
There is no warmup cycle, automation event, input normalization or random source.

Input construction is authorized source/input preparation. The final freeze
pins source, stimulus bytes, existing V14 host/native/H2/reference artifacts,
public parameter IDs and current canonical raw209. No model, plugin, native
library, latency calculation or DSP prediction runs before Root review and a
hash-bound explicit stage GO.

The runner reuses the V14 public host metadata contract and native
`render_schedule` API. It never builds. The native baseline is pinned first;
actual H2 must match all108 native outputs exactly before reference rendering.
The optional already-built one-line Color candidate requires a Root GO binding
its exact path and SHA. No actual candidate VST or MPC hardware is measured
unless separately added by Root; the raw native API does not report latency.

Primary sonic comparisons use every original H2/reference sample at its
original file position. No shift, padding, trimming, fitted gain, alignment or
latency compensation is applied. The optional candidate receives the same full
raw scoring. Metadata-reported `latency_samples` is retained without assuming it
equals causal onset.

The matched probe/control difference is a separate timing diagnostic. It
retains the first exact word difference, all prefix difference counts/peak/RMS,
the first difference at the fixed threshold max(1e-12,(1/16)*1e-7), and the peak
offset separately. Cold block-level wake can change a tiny floor before the
pulse; that exact pre-response is retained and is not called audio transport.
Any absent, late or early significant onset is flagged; no model correction
or lag fit follows.

The left diagnostic response is extracted only at the known input impulse
frame and divided by the known pulse amplitude. Its full finite tail gives
frequency-dependent phase/group delay diagnostics, with magnitude≤1e-12
crossings explicitly undefined and phase unwrapping confined to each valid
segment. No frequency rows are discarded. Peak position, EQ phase and group
delay are not transport-delay measurements or proof of a global LTI model.

Use the existing SDK Python:

```
SDK_PYTHON -B prepare.py prepare
SDK_PYTHON -B prepare.py freeze
SDK_PYTHON -B run.py native-h2
SDK_PYTHON -B run.py h2-arm64
SDK_PYTHON -B run.py reference
SDK_PYTHON -B run.py native-candidate
SDK_PYTHON -B run.py analyze
```

Only the first two commands are source/input preparation. Later stages require
`ROOT-GO.json` with the final freeze SHA and explicit stage names. Actual stages
also pin `NATIVE-h2.json`; reference pins `RENDER-h2-arm64.json`. Optional native
candidate GO pins its library path/SHA, and `analysis_roles` explicitly includes
`native-candidate` if desired. Every partial output/failure is retained; no
retry, source retuning, device operation, Git mutation or deployment is included.
Analysis GO also pins both actual role receipts in
`analysis_render_receipts_sha256` and, when selected, the candidate receipt in
`candidate_native_receipt_sha256`.
