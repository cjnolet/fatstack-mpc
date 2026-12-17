# Measured96k HP bilinear warp

**Reject as a general replacement.** Six of eight offanchor recordings improve, but both 192kHz quiet multisines regress in fullraw RMS and peak. The strict predeclared nonregression gate fails. No retune follows.

Current main baseline is `bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd`, not prior sonic H2. Both sources were privately compiled with the strict commands retained in `trial/BUILD.json`. All 114 cached main H0 goldens reproduce exactly; all 149 tested 44.1/48/96kHz H0/H1 recordings preserve complete output words. All 314 native arrays are finite.

The fixed law inverse-bilinear maps each measured96kHz section (the existing six coefficient words) to an analog second-order highpass, then forward-bilinear maps to the new rate and rounds to Float. Numerator zeros remain exactly the highpass form. Offanchors use existing measured FloatDFI/FMA arithmetic; established anchor branches remain unchanged. This combines HP coefficient design and HP signal precision, so their contributions cannot be separated by this trial. Main fallback gain calibration, Color, compressor and limiter remain unchanged. No fit, per-rate correction, gain normalization, alignment or trimming occurs.

The 16 reference recordings from the prior round are known selection data. This trial uses them plus shared141. No fresh device/plugin captures or reserved/sealed/offgrid-heldout data were used. The 88.2kHz F0 improvement is numerical evidence on this selection set, not independent validation or a claim of audible identity.

Prior work reviewed: round2 sample-rates nominal20/30Hz Q2/3 Float law was rejected and differs from this measured-transfer law. V5 public arithmetic/prewarp exploration and V6 bilinear-variable real transfer inference precede causal coefficient isolation; the V6 inference failed its coefficient-bit gate. Search of admitted research descriptions found no exact prior measured96kHz inverse/forward-bilinear candidate; no mathematical novelty is claimed.

## Complete offanchor outcomes

All errors below use every stereo sample, including startup and tails; FS units. Full157 case results and every regression are retained in `trial/RESULTS.json`; independent per-channel and pooled metrics are in `CHANNEL-METRICS.json`.

|Rate|Fatness|Probe|H0 RMS|H1 RMS|H0 peak|H1 peak|Nonregression|
|---:|---:|---|---:|---:|---:|---:|---|
|88200|0|quiet_multisine|1.130669804e-06|6.468981306e-10|2.598389983e-06|2.211891115e-09|True|
|88200|0|signed_steps|5.312090335e-07|9.863923418e-11|5.051100743e-06|2.095475793e-09|True|
|88200|50|quiet_multisine|1.067824878e-05|5.410193058e-07|2.453150228e-05|1.509813592e-05|True|
|88200|50|signed_steps|4.821509368e-06|4.190373353e-07|4.768755753e-05|1.535890624e-05|True|
|192000|0|quiet_multisine|1.236216884e-06|4.344631229e-06|3.839217243e-06|1.020581112e-05|False|
|192000|0|signed_steps|2.839271234e-06|1.401798125e-06|4.074987373e-05|1.228274596e-05|True|
|192000|50|quiet_multisine|1.180062413e-05|4.101576337e-05|5.750870332e-05|9.635393508e-05|False|
|192000|50|signed_steps|2.354689149e-05|1.218714483e-05|0.0003506164066|0.000109474815|True|

Pooled157 passes at peak <=1e-6FS: H0 57/157, H1 59/157. Fresh16: H0 8/16, H1 10/16. Offanchor8: H0 0/8, H1 2/8. Six offanchor RMS and peaks improve; two regress, with no lost passes. Unchanged anchors account for the other149 outcomes.

## Frozen evidence and reproduction

`run.py` writes the precise source, complete patch, adapted records, protocol and all source/input/reference/golden hashes before compilation or native output. `trial/FROZEN-BEFORE.json` is the immutable pre-output freeze; `trial/BUILD.json` retains exact commands and binary hashes. `COEFFICIENTS.json` records finite stable poles at 8/44.1/48/88.2/96/192/384kHz diagnostic rates; only offanchor coefficients are used. This finite check does not assert every real-valued host rate is proven stable. `trial/audio/H0` and `H1` contain complete Float32 stereo .npy arrays indexed by zero-based `trial/RECORDS.json` order. `AUDIT.json` checks all frozen hashes, reloads all314 arrays, recomputes raw errors and verifies goldens and anchor parity.

Reproduce in a fresh owned folder using the recorded Python environment and `run.py`; `audit.py` independently verifies saved outputs. The initial 1-second tool invocation was terminated before freeze/build/output; its incomplete preparation directory is retained as `interrupted-before-freeze`. A second invocation encountered that preexisting directory and stopped; the actual frozen trial then ran once to completion. No candidate law or parameter changed.

No shared source/data, product, Git, installed device or plugin was modified.
