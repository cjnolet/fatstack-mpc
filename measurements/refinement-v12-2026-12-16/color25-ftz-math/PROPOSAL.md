# Separate exact underflow-model feasibility extension

The original Color25 study remains failed and immutable; no actual H2 or reference rendering occurred there. This extension changes a mathematical scalar inverse hypothesis, not those data or their gate result. Known native outputs are selection/feasibility evidence, never newly blind validation. No plugin/DSP/native audio renderer or reference is invoked here.

Let `M=2^-126` and `h=2^-150`. The SDK scope sets ARM/AArch64 FZ bit24 and x86 FTZ|DAZ; that source evidence alone does not determine tiny-result rounding order. Retain three named real maps with positive normal scalars2^-k,0<=k<=126:

- `gradual`: `RN32(x*2^-k)`.
- `fz_after_rne`: compute RN32, then replace a subnormal result by signed zero.
- `fz_before_rne`: replace an exact product with magnitude below M by signed zero; otherwise RN32.

Their positive-zero output cells are respectively `[0,h]`, `[0,M-h)`, and `[0,M)`. Negative-zero cells mirror these and retain the zero sign. Nonzero subnormal observations are impossible for either FZ output map. The min-normal output cell under `fz_before_rne` begins at M; under the other two it begins at `M-h`, with the ordinary ties-even endpoint rule. All other normal cells are unchanged. Observed outputs are finite and bounded by1, away from overflow.

For each pair, intersect the two exact scalar-lifted real cells. Intersect that result with the complete finite binary32 domain using monotone ordered-rank searches. Signed-zero membership is explicit. Store inclusive rank interval endpoints and exact counts, not a bounded list of candidates; a zero preimage can contain over a billion words under the generic nonamplifying scalar API. No cap or neighboring-word search is allowed.

Optional Float32 input DAZ is explicit for the FZ models. It does not change their Float preimage sets for positive normal multipliers≤1: every subnormal Float input already maps to signed zero under either output-FZ map; every nonzero normal output requires an input outside the DAZ domain. This is a Float-family set identity, not evidence that the real pre-Gain node is Float or that a reference uses the SDK's mode. The real cells remain scalar-map alternatives, with non-Float/binary64 witnesses retained.

The API is `ftz_math.compatibility_pair(q_bits,e_bits,quarter_shift=2,eighth_shift=3)`. It returns strict interior-normal word compatibility, exact real cells, full Float rank interval sets, model names and boundary/precision ambiguity. Interior-normal requires both magnitudes strictly above the minimum-normal word0x00800000. The minimum-normal output can round up from a tiny product: Float input0x01ffffff produces valid gradual quarter/eighth words0x00ffffff/0x00800000 whose simple lifts differ. All such boundary words therefore use exact cells, without a tolerance. Interior-normal word criteria stay strict. A successor must intersect `surviving_models` across **all** main samples, channels, probes, histories and Gain pairs. Selecting a different model for each sample is forbidden.

Before any new native classification, freeze this code and a synthetic declaration. Test signed zeros, min-normal ties/neighbors and both signs; prove forward/inverse membership around every declared boundary; test broad symbolic zero sets and optional DAZ; show all models retain ordinary normal criteria; and construct a dataset whose points are individually compatible but have no common global model. Compare models without selecting an architecture from the old failed native tail pattern.

Only after these pure-math tests and root review, classify every pair in all retained main native probe windows. Preserve every old incompatible index, new model set, unresolved domain and all raw data. Report the global surviving model set and every contradiction. Independent owned arithmetic-helper measurements are contextual mode evidence; their known outcomes are not a new reference-plugin validation. No tolerance is fitted, no amplitude or floor trace is added/subtracted, and no preimage member or coefficient is selected.

Any successor physical study must transparently adopt the exact old native WAVs by hash and label their original failed provenance before actual/reference output. It must retain normal checks, causal gates and all24 raw records, await independent audit/root GO, and never retcon the original gradual-only failure. No coefficient extraction is authorized by this extension.
