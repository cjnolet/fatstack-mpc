# Fresh Gain inverse confirmation — prepared, no audio yet

This separate causal intervention uses a new full/half input pair in fresh plugin
instances, with controls fixed before an eight-second silent prefix. It does not
change the closed64 cohort, its failed mapping guards, or any retained failure.

There are42conditions per role:44.1/48/96kHz ×seven fixed Gain positions ×full/half.
Actual roles are H1 ARM, H2 ARM, H2 Intel and reference (168outputs). Native H1/H2
predictions contribute84outputs, all published before actual audio. The frozen
host constructs a new plugin inside each case/input loop; the paired files do
not share an instance or an in-place amplitude transition.

Gain positions0,.25,.5,.75,1 cover the anchors. A fresh lower word0x3de89c29
distinguishes direct and centered float arithmetic. A seeded, parameter-only
search selected upper word0x3f6ac3b1, normalized0.9170485138893127: direct-FMA and
H1 round-trip dB words differ, and their public fast-decibel outputs differ
(31.722900390625 versus31.72314453125). The source, rules, candidate order,
unsuccessful candidates and all public node words precede input generation in
`PARAMETER-SELECTION.json`. No reference or processor audio selected these words.

Each full input has ceil(8×rate/256)×256 positive-zero frames,2.5seconds of a new
literal quarter-second multitone/quadrature period at.0035FS peak, then.25seconds
of zero tail. Half is exactly full×.5 from frame0. Every raw prefix, first wake,
live sample and tail remains in primary scores. The known reference silence floor
may prevent whole-record bitwise equality; its error is retained.

Mapping diagnostics compare fresh instances with identical histories and phases.
The held full-versus2×half waveform guard remains2e−7FS. Headroom, activity,
fixed2×level and center-anchor guards are explicit. The old within-record
periodicity diagnostic is still reported at2e−7FS, as an observation. The new
intervention does not require a float IIR trajectory to repeat itself.

`promotion.py describe` lists the pre-output criteria approved by root. They require
both complete and held RMS improvement on the observable upper probe, unchanged
anchor/lower controls, no RMS regression/maximum increase/lost pass, architecture
parity, and matched-history/fixed72 mapping guards. All42 whole-record1e−6FS
counts and failures remain prominently reported; known unrelated44.1kHz HP-wake/F0
errors are included in raw scores. Those counts do not gate this parameter-encoding
correction. This decision precedes all fresh outputs. `freeze.py` requires the
criteria approval receipt, then stops for final root audio review.
Native ABI and exact metadata/raw metrics retain the reviewed prior instrument.
The approved NumPy-scalar JSON serializer keeps `allow_nan=False` and writes only
after successful encoding.

H2 is preselected source math: Gain-only exact inverse and desktop syncing, with
unchanged raw DSP. The separate `gain-inverse-known64` native check is reused
selection evidence; its5/5 passed gates do not replace fresh actual validation.
This instrument does not promote a product or establish whole-plugin identity.
