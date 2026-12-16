# V17 public Color transition: interpretation rules

This is a source-only review prepared before this reviewer read any V17 audio, native/reference predictions, preflight results, raw scores, proxies, or plots. It does not report an experimental outcome or authorize a new render, analysis, model, or DSP change. The reviewed freeze is `a22a3456126f4b0ab81eb4bc9fe912b2e70e55967116fcee367a75ddefe99865`.

The frozen experiment observes Color .25 to 1 at 96 kHz, Fatness 0, one event phase and one shared RIGHT history. Its public first-LEFT-output observable is sampled across separate fresh instances, each receiving one pulse. This is an ensemble across 147 pulse ages, not a continuous observation of one instance's private state.

## Eligibility comes first

Native H0 controls must pass before actual H0, and actual H0 must pass its controls and complete native word parity before reference execution. Reference causal-control failure makes the entire role's time curves ineligible, including curves which look smooth or plausible. Raw data and proxy diagnostics remain useful records of the failed instrument; descriptive analysis then requires Root's separate authorization. Do not select ages, arithmetic models, guards, or comparisons after a failure to restore causal eligibility. Earlier upward-isolation failures stay failed.

One arithmetic family must survive all required scalar pairs and retention checks globally for the role. Earlier RIGHT activity-support cells are not an additional startup scalar pass domain; incompatible/unknown cells cannot certify hot activity or reset quiet time. Strictly prior certified hot chunks and the inherited conditional retention model support a bounded interpretation, not direct observation of a sleeping/awake private stage. Quiet public outputs alone do not establish private inactivity.

## What the first LEFT sample can establish

The main proxy is the raw first LEFT output, including its background, scaled only by the declared exact power of two. Matched-zero LEFT values and exact excited-minus-zero ticks are separate diagnostics. Neither is a replacement or correction for that raw observable.

Even when causal, scalar and activity controls pass, this public proxy is not established as a literal private `b0`, an internal input sample, a Float coefficient, a zero-state impulse response, or a unique filter kernel. Identical LEFT prefixes establish matched public pre-pulse output histories; they do not identify all private state. A feedthrough change can combine smoothed public-control response, target generation, coefficient interpolation, stage behavior and finite arithmetic. Do not collapse those possibilities into a single endpoint ramp.

The age -1 first word is the pre-step anchor. Its complete record still contains the later Color event. The explicit -1 to 0 contrast is an observable first-word transition; do not estimate a delay, normalize endpoints, or subtract a fitted floor to make it a coefficient trace.

## Sample age versus host segmentation

Use the actual frozen `prepare.calls()` / `prepare.chunks()` definitions and `CALL-TIMELINE.json` when labeling boundaries. Both the same-Gain event at frame 168000 and the Color event at frame 240000 cut callbacks. Parameters are applied before the callback beginning at the event. Chunks are at most 64 frames within each actual callback; block 127 normally uses 64 plus 63, with additional event cuts. It is not a global 64-frame grid.

If all 147 raw first-output proxies agree across 64/127 and 64/128, in both repeats and gains, this supports sample-age invariance for this particular rate, transition direction, event phase, startup and activity history. It does not establish a private global modulo-32 clock, prove a globally buffer-independent algorithm, or settle other Color values/rates/histories.

If reproducible differences remain across those block pairs after all gates pass, this establishes observable dependence on the different host segmentations in this protocol. It does not specifically establish that a ramp length equals the host block size. Callback cuts/chunks, parameter scheduling, retention/wakeup and finite arithmetic remain possible contributors. The shared public input and requests do not make the internal scheduling histories identical.

Breakpoints near ages 32/64/128 alone do not identify an update period. Dense-window word increments require every selected proxy, including the predecessor, in [1,2). Each frozen width includes predecessor-to-first and therefore has exactly that many increments. Constant word increments are descriptive; nonconstant increments do not alone reject a fixed-delta family because rounding ties/parity and Double-add-to-Float boundaries can vary the public word step. No fitted delta or coefficient-precision claim follows.

The prior down-step boundary study was limited to one rate, direction, event phase and sparse neighborhoods; changes at offsets 33/65/97 were compatible with one grouping, not a unique update law. Its failed upward instrument provides no upward clock law. The rejected V12 callback-phase composition likewise rejects that composition, not every callback contribution or every global-clock alternative.

## Timing and rejected-model safeguards

Combined and LEFT significant onsets must be real observations at offset zero under the fixed 1e-12 FS threshold; host-reported zero latency is a separate field. Invariant RIGHT has no onset (`None`). Its all-zero difference `argmax` sentinel is frame 0, so the derived negative peak offset is not negative latency, transport, or an advance. Peak position and first significant onset are distinct quantities.

The archived current-corrector H1 already failed every broad gate, including worsening the mandatory low-Color targets. Its DC-ratio motivation did not establish the direction of the actual response error. Optional V17 H1 observations require separate Root authorization and the pinned archived binary; they remain diagnostic negative controls and cannot rescue its broad rejection, select an inverse correction, or justify a fresh variant.

## Conditional next decisions

An eligible, repeatable sample-age pattern can motivate a separately frozen different-event-phase study before selecting any clock family. Eligible, repeatable block dependence can motivate a separately frozen scheduling study with controlled callback/event cuts. A failed V17 causal instrument motivates recording its bounded failure, not retuning the guard. None of these outcomes alone authorizes production changes, endpoint fitting, trace corrections, or use of the sealed fresh holdouts.
