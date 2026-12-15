# Limiter approximation experiment

The private analytical-tanh variant is **not promoted**. It fails the declared
per-corpus/rate mean-error gate at 44.1 and 48 kHz in the newest existing audio
cohort. The numerical changes are small and do not resolve the Color mismatch.

`H1.cpp` replaces only the current 4,096-interval linear interpolation of tanh
with `std::tanh(argument)`. The independently measured limiter law, ceiling,
knee smoothing, bounds, upstream arithmetic, controls and clocks are unchanged.
No constants were fitted. This differs from earlier studies of the limiter law:
it tests the numerical approximation inside the current complete DSP graph.

`FROZEN-BEFORE.json` pins the one source hypothesis, runner and all 1,056 existing
conditions before new candidate output. `BUILD-FROZEN-BEFORE.json` pins native
builds before rendering. All 1,056 H0 outputs exactly reproduce the existing ARM
goldens. H1 is finite throughout. `RESULTS.json` retains every complete raw
reference comparison, nine mapping guards and 234 matched-time static-control
windows. There is no alignment, trimming, gain fitting or output normalization.

Across the nine corpus/rate groups, the number of complete audio recordings
passing 1e-6 FS remains unchanged. All static-control windows pass. Seven groups
have smaller mean RMS error, while v7 44.1 and 48 kHz have slightly greater mean
RMS error. Worst full-record maximum error is unchanged in every group. These
are selection results on reused recordings, not independent validation or proof
of the reference's internal arithmetic. No additional release, performance test
or device operation is warranted for this rejected variant.

Production remains raw 0.2.7. Local build libraries, audio and caches are excluded
from the source handoff; the report retains their hashes.
