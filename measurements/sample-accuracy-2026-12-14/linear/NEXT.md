# Next experiments for exact HP and Color matching

The remaining target is raw maximum absolute sample error <= `1e-6`, including
startup, control transitions, and recording boundaries. Do not normalize gain,
shift time, or discard boundary samples for acceptance. Interior metrics remain
useful diagnostics. No new fitting or rendering was performed to write this
plan.

## Strongest constraints

- Root's current implementation retains the original filter order. Compiled
  Color-first and Color-middle experiments reached approximately 1.977 FS
  maximum error, versus approximately .06325 FS with the retained order. Do not
  change order again without a discriminating measurement.
- The public fastapprox Color center candidate is
  `40.f + 6680.f * portable_fastpow(color, 3.219f)`. The isolated steady Color
  comparison has 18 cases: 2 controls x 3 rates x 3 probes. RMS improves in 15
  cases and regresses in the 3 cases at 96 kHz/C50. This is evidence for the
  nominal law, not a complete coefficient realization.
- At 96 kHz/C50, the nominal center is 757.37109375 Hz; rational identification
  gives an effective center about 756.937 Hz. A few float denominator ULPs can
  cause this effective-frequency difference. The identified frequency is not
  evidence that the requested physical center itself is wrong.
- The exact float FMA/snap parameter recurrence reaches the nominal Color
  frequency and gain targets in all 6 measured rate/control groups. Changing
  only that recurrence leaves settled double-coefficient predictions unchanged.
  The steady mismatch therefore survives elimination of parameter-state stall.
- Noise-trained C100 coefficient estimates cluster close to float32 values,
  with b1 approximately equal to a1. Applying those coefficients to separate
  chirps gives interior maximum errors about 1.4e-7, 1.6e-7, and 2.7e-7 at
  44.1/48/96 kHz. Full-recording maxima remain above tolerance at boundaries.
  These estimates are candidates with correlated numerical uncertainty, not
  proven exact coefficient bit patterns.
- HP complex transfer estimates differ by up to 4.06e-4 between .02/.2 peak
  multitones. Impulse-tail effective poles also vary with amplitude/channel.
  A better double LTI fit alone cannot explain these observations.
- Dynamics measured persistent Nyquist-driven DC offsets in F0/C0 at 96 kHz.
  Its `static-input/nyquist_steps.wav` and matching `static-reference` render
  are useful arithmetic discriminators. DC feedback can magnify rounding bias
  by roughly 1/(1+a1+a2), making this probe more discriminating than average
  spectral response. It must be reproduced with its complete preceding input
  history.

## Failed hypotheses and completed counts

| Experiment | Scope | Result |
| --- | --- | --- |
| Double two-HP fit, including free numerator terms | 44.1 kHz, steady F0/C0 | Independent-probe moderate chirp stays near -74 dB RMS, max about 1.6e-4 |
| Quantized HP SOS/realization search | 497 DC coefficient pairs, damping neighbors, then 80 candidates x 6 arithmetic modes x 2 orders x 3 gain positions | Best corrected double-accumulation/float-state candidate is -73.50 dB RMS, max1.60e-4 |
| Conventional float control/coefficient search | 576 variants x 6 rate/control groups = 3456 simulations | No consistent exact coefficient realization |
| Exact FMA/snap Color parameter recurrence | 6 groups, existing double math plus 6 constrained float coefficient variants per group | States snap exactly; 96 kHz/C50 best float variant still RMS3.1428e-5 |
| Public fastsinh/fastersinh with nominal bandwidth1.9 | Low-normalized-frequency calculation | Does not explain effective bandwidth near1.893008 |
| Isolated Color arithmetic ranking | DFI, transposed DFII, canonical DFII, double state; with/without fixed gain reconstruction | Does not decisively identify float state form; double state averages out more error |

The quantized search's true double-accumulation mode has been corrected and
recomputed. Numba `float(float32)` had retained float32; it now uses explicit
`np.float64` conversion. Root's production DSP was unaffected by that research
script correction.

Five questions remain unresolved: exact HP coefficient bits; exact Color
coefficient generation; coefficient interpolation/end-point rules; sample-state
precision and FMA/evaluation order; and numerical state at activation/boundaries.
These are not five independently measured causes.

## Minimal next discriminating experiments

1. **Test whether settled coefficients depend on approach direction.** Use one
   new deterministic full-band probe and 3 control histories ending at C50:
   static50, 0->50, and100->50. Start with 44.1 and96 kHz: 6 renders, plus a
   repeated baseline at each rate to establish deterministic repeatability.
   Keep Fatness0 and Gain0. After the final change, provide several seconds of
   identical periodic input before comparing identical final cycles. Verify
   cycle-to-cycle repeatability and preserve all preceding samples. A stable
   history-dependent residual supports coefficient interpolation or retained
   filter-state effects. A common bitwise endpoint narrows the search to target
   coefficient generation for those controls. Do not infer coefficient history
   dependence from transient filter-state differences alone.

2. **Constrain target arithmetic on the float lattice before changing DSP.**
   Use C100 at44.1/96 kHz as the numerically stable anchors and C50 at96 kHz as
   the discriminator. First test a bounded set of plausible coefficient
   operations: per-coefficient division versus common reciprocal; float trig
   versus double trig followed by float conversion; float versus double omega;
   normalized versus unnormalized coefficient interpolation; explicit endpoint
   snap versus repeated additions. Compare candidate coefficient intervals with
   time-domain equations across a new noise seed and a separately generated
   chirp/multisine. A candidate must explain all three groups and the approach
   test, without another per-control physical-frequency correction. Stop after
   the declared candidate set if none survives. Current bandwidth1.893 is a
   measured approximation; do not assume it is an exact original constant.

3. **Select state arithmetic only after coefficient candidates narrow.** Keep
   the original stage order. Test explicit DFI/TDFII operation orders, FMA
   placement, and float/double state against both new broadband audio and the
   complete Nyquist-step history. Include same-valued stereo channels and
   power-of-two amplitude scaling to expose channel/order differences. Fixed
   F0 makeup is `fast_db(1) = 1.1219635009765625`, but dividing rounded C0 audio
   by it does not uniquely recover every internal input sample. If needed,
   enumerate valid float multiplication preimages rather than treating a
   rounded quotient as exact. Account for whether Color0 itself is bitwise
   transparent under the candidate arithmetic. Validate startup separately
   after settled samples agree.

For a surviving candidate, rebuild and run the existing complete suite before
adding a broader regression matrix. Record all failures and full-sample maxima.
A new sample-accurate claim requires new cases not used to choose the candidate,
including control automation, additional amplitudes, blocks, and source audio.

## Probe independence and evidence limits

The periodic multitone and the existing spectrum noise/chirps are distinct
signals. Chirps were excluded from the particular quiet-noise rational fits,
and the rational fits validate on those chirps. However, the spectrum suite has
been reused repeatedly while developing the overall model. It is not a
globally unseen benchmark. The Color0 reference output is also a separately
rounded measurement, not access to an exact internal node. Proposed fresh
probes should be assigned training/selection versus final validation roles
before running them. No finite set establishes universal identity for arbitrary
audio, controls, rates, or host processing schedules.
