# Color activation scheduling

Measured with 28 independently initialized tiny impulses at F0/C100 and matching F0/C0 baselines. Onsets occupy the second half of the first active64-frame chunk so the high-pass initialization ramp is complete. The first output sample divided by the C0 output isolates the Color filter's current b0 coefficient.

Key observation: the reference smooths the **requested peaking frequency and peaking gain separately**, rather than smoothing normalized Color and then evaluating its nonlinear frequency mapping. Frequency begins near40Hz; gain begins at0dB; both approach values computed from the requested Color with approximately10ms one-poles.

For the first active64-frame chunk beginning at j:

1. Its first32samples hold the coefficients computed from the smoothed frequency/gain at j.
2. The latter32samples linearly interpolate from those coefficients to the coefficients computed at j+32.

Examples at C100:

| Onset | Measured b0 |
|---:|---:|
|32|1.00001144|
|40|1.00083542|
|48|1.00165951|
|56|1.00248325|
|63|1.00320435|
|96|1.01111245|
|104|1.01385903|
|127|1.02175546|

The first five values lie on a coefficient-linear ramp. A32-sample interpolation on coefficients remains appropriate after activation, but the first active chunk must initialize its starting coefficients from its current smoothed parameters. Interpolating from identity on that chunk creates an extra startup ramp absent from the reference.

Using known static endpoint frequency6720.0507Hz and bandwidth1.893octaves, a fitted common smoother9.99493ms and initial frequency38.5123Hz give maximum b0 error4.62e-6 across all28onsets. The simpler10ms/40Hz values capture the same structure and avoid treating a weakly identified initial frequency as exact. Unconstrained endpoint/BW fitting is ill-conditioned; `fit.json` is diagnostic and not recommended for production. `fit-fixed-static.json` is the more constrained estimate.

Recommended implementation: smooth frequency and dB gain separately every sample, recompute target coefficients every32samples and interpolate as before; on first activation, set both interpolation endpoints to the coefficients of the current smoothed frequency/gain. The existing independently identified high-pass activation ramp is separate.
