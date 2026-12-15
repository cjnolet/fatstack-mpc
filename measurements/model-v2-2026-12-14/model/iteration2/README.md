# Warm transient and gain refinement

This iteration supersedes the first energy-envelope fit. It uses the current independent LTI path, warm reference renders, a 10:1 compressor, and the independently measured soft limiter. Musical probes were held out of detector fitting and checked afterward.

## Chosen detector

Use an **amplitude-domain** envelope, with linked instantaneous level `max(abs(left), abs(right))` after the pre-compressor drive. Update `env += alpha*(level-env)` using attack when the level rises and release when it falls. Gain is unity at or below threshold; otherwise `(env/threshold)**(-0.9)`.

Best empirical parameters:

- Threshold: `1.001946806739549`
- Attack: `2.684101667394663 ms`
- Release: `32.931538995576105 ms`
- Ratio: `10:1`

The coefficients use `alpha=1-exp(-1/(tau_ms*0.001*sample_rate))`.

The preliminary extra RMS integration converged to approximately0.001ms and is unnecessary. A direct amplitude-domain fit produces the same result. Its gain table exponent must be -0.9 for normalized amplitude; the prior energy table exponent -0.45 does not apply to amplitude.

## Warm-reference validation

On27non-silence cases (three control settings × nine probes), mean absolute RMS level error fell from0.26025dB with the preliminary squared-energy detector to **0.004254dB**. Held-out musical mean level error improved from0.00837 to **0.006140dB**. Mean relative waveform residual was approximately **-59.94dB**.

Signed-impulse mean level error improved from1.8868 to approximately0.00057dB; overload-recovery error improved from0.4028 to approximately0.00307dB. Other tested two-stage gain/envelope families reduced transient error but degraded held-out music and were rejected.

A simpler threshold fixed at1.0 gives attack2.691080652ms/release32.810623299ms and0.005262dB mean level error; the empirical free threshold is slightly better on these measurements.

## Gain mapping

The reference's exposed normalized Gain values are consistent with **gain_dB=72*(normalized-0.5)**, applied before compression. Thirty saved gain cases at Fatness0/50, Color50, and normalized Gain0/.25/.5/.75/1 were checked after the first0.5s. Mean absolute level errors by Gain position were0.00035/0.00049/0.00448/0.00709/0.00535dB. Maximum individual error was0.01773dB. This is an empirical mapping validated on rendered audio, not a claim that the reference reports calibrated units in its host parameter text.

For compiled comparisons, FATSTACK Gain -18/0/+18dB corresponds to normalized reference Gain .25/.5/.75. FATSTACK's existing -24..+24dB range maps to reference normalized1/6..5/6.

## Files and limits

- `amplitude-final-fit.json`: final direct amplitude fits, including per-case results.
- `gain-mapping-evaluation.json`: empirical gain validation.
- `fits.json`: five detector/gain-family comparisons.
- `baseline.json`: preliminary energy-envelope baseline.
- `tools/research_model_refine_v2.py`: warm transient fitting harness.

These are Python predictions. Actual compiled-plugin validation, sample-rate generalization, low-level idle behavior, and cold startup behavior remain separate checks. This does not establish exact universal identity.
