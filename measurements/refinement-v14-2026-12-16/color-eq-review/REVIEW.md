# Color EQ measurement review — approved paired and swapped design

This is a source and methodology review only. No input was generated, model arithmetic evaluated, audio or WAV decoded, plugin loaded, compiler or renderer invoked, or V13 evidence changed. The artifact is an unexecuted measurement recommendation, not a new reference result.

## What prior evidence supports

There is strong black-box evidence that Color has a frequency-selective EQ component. V6 Color isolation found the high-frequency Color1 guard remained boosted while Color0/high-frequency and Color1/low-frequency controls became near-raw input. Quiet direct-response models substantially beat identity on fresh waveforms, but none reproduced all bits and several direct-instrument assumptions failed. The V8 dense and high-Color studies found approximately second-order effective relative transfers and exact held full/half scaling on their tested windows. Positive Color also retained cold/silent startup differences. These are conditional effective transfers, not proof of a private static RBJ implementation.

The V6 spectrum runner is useful coverage evidence:81 existing warmed noise/chirp cases at44.1/48/96k,20Hz through.49Fs. It uses overlapping32768-sample Hann Welch power estimates and one full warmup cycle. That measures broad energy agreement; it cannot by itself establish coherent phase, exact transfer, level independence or current209 accuracy, since it compared older025/026 artifacts. The V12 stationary unforced Float model failure does not negate an EQ-like frequency response; it prevents stronger exact-kernel claims. Current FATSTACK source or an old static-control contract is not independent evidence of reference internals.

## Approved bounded matrix

Use the pinned current H2 and installed reference, with separate hashes and manifests. The root-approved matrix has48 input/parameter conditions:36 low-level conditions =3rates(44100/48000/96000) ×2declared startup histories ×6Color settings(0,.125,.25,.5,.75,1);12 high-level1k interaction conditions =the same3rates ×2histories ×Color0/1. Each condition is rendered by H2 and reference:96 actual recordings total. All48 H2 native predictions lock before any actual H2 render; all48 actual H2 results must be exactly native before reference output. No new source variant is chosen from these data.

For every low-level file, one quantized coherent2s multisine period repeats byte-for-byte. SegmentA has(L,R)=(A,A/2); segmentB swaps those channels; segmentC has(A/2,A/4), a global half ofA. Each segment has a fixed8s settling interval and two further2s measurement periods. The exact remaining guard/tail, complete duration and all epoch boundaries belong in the root protocol before generation. No parameter event or hidden warmup changes the callback clock. The full file, including all transitions, remains the primary comparison.

The third epoch is necessary. A paired(A,A/2) input followed only by a swap leaves the shared stereo maximum drive unchanged. A linked compressor or shared level-dependent gain could preserve exact2:1 outputs and pass the swap. Globally halving both channels changes that shared drive and adds same-channel level comparisons. It still provides finite conditional tests, not proof of linearity for every input or arbitrary stereo combination.

The silent-first prefix is root-declared ceil(8*Fs/256)*256 positive-zero frames. It is353024frames at44.1k and exactly8s at48/96k. This keeps first nonzero onset at an even128-call boundary, with matched64-chunk and global32 phase versus immediate onset. Record the actual duration and call count; do not label the44.1k prefix exactly8s. C0 must use identical input bytes, history, rate and analysis epochs to its positive-Color counterpart.

## Coherent spectral estimation

Generate and quantize a single period once, then repeat its exact Float bytes. Derive all half levels by exact power-of-two copies. Choose one fixed sparse frequency grid spanning20Hz–20k before output, with extra low-frequency density if desired and fixed holes for distortion diagnostics. Every excitation frequency must be an integer period bin; report its actual frequency after snapping. Use the same frequency grid for all Colors at a rate. Preserve the full output spectrum to Nyquist as well as the audible plots.

Compute each predeclared complete period separately with a rectangular FFT or equivalent coherent complex projection. No Hann window is needed on an exact whole input period. ComputeX from the actual quantized input bytes and H=Y/X only at the fixed driven lines. Quantization gives small input energy at nominally unexcited lines, so do not assume those bins contain mathematical zero or call their entire output nonlinear distortion. Retain actual input/output line energies and the matchedC0 background. Reserved lines and high-tone harmonics can show excess/level-dependent generation above that floor.

At44.1k the2s period is88200frames, which is not a multiple of32 or128. Its FFT is coherent with the input, but not with every host/control clock. Do not demand bitwise output periodicity or interpret all period differences as nonlinearity. Record callback/control phase for each period; output modulation, floor sidebands and state drift remain measured results. Do not window them away. Report both late periods individually before any averaging; averaging may be a separate descriptor only when its instability is visible.

No output alignment, latency fit, gain fit or normalization is allowed in the primary score. Absolute phase includes the actual fixed latency. A within-product Color/C0 complex quotient is an explicitly separate descriptive estimate of the incremental Color effect. It is not an isolated private kernel or a correction waveform, and it must not replace complete raw audio comparison. Keep both absoluteH and Color/C0 so a shared HP, scalar or C0 error remains visible.

## Required guards and comparisons

Lock headroom and activity checks before reference output. Fatness0 and the fixed attenuated low-level Gain reduce nonlinear drive but do not prove every reference stage is linear or awake. Confirm the generated input has persistent excitation in every64-frame region and report the longest output quiet runs using the inherited exact boundary, separately for each product/channel/epoch. Retain any failed wake, headroom, drift, level or metadata guard rather than selecting a different period, level, frequency or history afterward.

Compare the same channel inA versusC after accounting only for the known input factor2; compare the swappedA/B channels to expose channel/linked-drive effects. Report full-versus-half raw residuals including zero signs and any floor contribution. Do not subtract a measured zero trace. For every driven bin retain complex gain, magnitude, phase, phase-wrap status, relative-complex level difference, late-period drift, channel-swap difference, and reference/H2 difference. Keep the early and transition audio in raw primary max/RMS/exact-word/error-count metrics.

If an approximate low-level EQ classification needs numeric acceptance limits, root must predeclare those limits as descriptive operational thresholds before outputs. A smooth frequency-dependent Color/C0 curve with little level dependence and little excess unexcited-line energy supports EQ behavior under these conditions. It does not prove sample identity. If drift or scaling checks fail, report time/level-dependent effective response instead of forcing a stationary transfer fit. Do not add an RBJ fit, bandwidth retune, endpoint lookup or private coefficient claim to answer the basic EQ question.

## High-level interaction controls

Use exactly the root-declared1k tone, matched level/parameter history and Color0/1 endpoints. Record fundamental gain/phase, all observable harmonic and folded-alias lines, and complete clipping/transition behavior at every rate. These are nonlinear interaction controls. If Color changes the EQ before a fixed limiter, it can change harmonics simply by changing limiter drive; endpoint differences alone do not prove that Color changes the limiter knee itself. Conversely, matching low-level transfer does not imply the complete plugin is a pure EQ at high levels. Any same-record lower-drive reference epoch is useful only if fixed before generation; it must not be selected after seeing the high-level result.

## Review outcome

The corrected48-condition paired/swapped/global-half design is a defensible bounded test of audible-band frequency behavior, level/channel dependence and high-level interaction. It directly improves on Welch-only coverage and retains the known startup/precision caveats. Source/input preparation may proceed under root ownership, with exact artifact/input/metadata locks before any model execution. No execution, promotion or source change is authorized by this review alone.
