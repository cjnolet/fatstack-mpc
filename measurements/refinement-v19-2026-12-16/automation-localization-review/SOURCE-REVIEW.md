# V19 automation localization: independent source review PASS

The corrected source/input/plan packet passes independent source review. This
permits Root to consider a new freeze and separate stage GOs; no numerical,
synthetic, audio, native, host or build execution is authorized by this review.

The final lock is `60277f566185037fd66a355fe46eceeb5a9c31f18fe6c7f44f866bb66e45c464`.
All 41 bound files match their hashes. The earlier 18-file packet and original
lock remain byte-exact under `superseded-before-failure-buffer-fix/`.

R1 is resolved in source: a nonzero-status or nonfinite returned native buffer
is saved losslessly as NPY before raising, with status, dtype/shape/order,
raw-word/file hashes, nonfinite count and initial-NaN marker. It is explicitly
failed evidence. All other runner functions and the successful native path,
render call, plans, metrics, artifacts and gates remain unchanged.

The four arms preserve the original input, all eleven cuts, reference IDs0/1/2
in order and H0 Output/Fatness/Color/Gain in order, with constant Output0.8;
native vectors retain all four values. Two fresh processes per role each run
four fresh instances/calls in the same fixed arm order. Source-derived callback
scheduling remains labelled as such; frozen-host compile provenance is unresolved
and its reuse is limited to the Root-approved prior nonempty-event API.

The gate chain is source-consistent: native original/cache word equality;
all eight actual/native word comparisons before reference; four exact reference
repeat pairs and both original-reference cache maxima <=1e-9FS. Explicit later
analysis can retain descriptive results after failed reference controls, while
native/cache or actual/parity failure blocks reference. No retry or correction.

Full Float32 stereo records remain primary. Metrics promote to Float64 before
subtraction/reductions, preserve word/sign-zero distinctions, fixed partitions,
public drive levels and deterministic absolute-frame/channel/event witnesses.
Zero dB/ratio cases carry null and explicit reasons. Bounded synthetic controls
are reviewed as source only and still require their own Root GO.

Opaque verification passed for 103 accepted artifact/dependency/cache pins,
all19 bundle files, all57 protected product source hashes, 2343 Python/NumPy/SciPy
files, exact package sets/runtime identity and byte-identical original/copied
input. No proprietary binary content was inspected and no sample was decoded.

Every stage uses the pinned SDK Python with `-B run.py STAGE` from the study
folder. Ordered dependency receipt keys are: synthetic none; native synthetic;
actual synthetic/native; reference synthetic/native/actual; analyze all four.
Root must write each matching freeze/GO and exact receipt hashes separately.

Holding a control changes startup and drive throughout the long prefix; Color0
also changes EQ/knee, Fatness0 need not bypass compression, and process/module
context can persist between arms. These are public-control diagnostics, not
private-stage bypasses, a candidate fix or proof of sonic/sample identity.
No model, clock/phase fit, source variant, alignment, trim, gain normalization,
floor subtraction, sealed-data access, V18 edits, Git or device action occurred.
