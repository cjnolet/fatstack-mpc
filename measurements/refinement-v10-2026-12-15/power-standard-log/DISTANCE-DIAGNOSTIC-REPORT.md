# Post-primary distance diagnostic

The hybrids reduce the magnitude of many remaining scalar discrepancies despite
closing only74 reference failures. H1 improves1428 points, regresses55 and ties
2589 across all4072 eligible full-level reference points. Among the1631 original
H0 failures, the counts are1428/55/148. H2–H4 have the same counts with slightly
different magnitudes.

Distances below are **dimensionless compressor reduction gain**, not audio FS
error. For each frozen output-word set, distance is the minimum distance from
any permitted output gain to the unchanged observed allowed-R interval. No
gain word, observed interval, ratio, constant or envelope was refitted. Only the
already-frozen word table is read; no new function or audio output is generated.

| Population | Variant | Mean distance | RMS distance | Maximum distance |
| --- | --- | ---: | ---: | ---: |
| All4072 full reference | H0 |1.833334652988756e-5|2.945001299933144e-5|6.866455078125e-5|
| All4072 full reference | H1 |9.360402998146701e-6|1.745947565766655e-5|6.103515625e-5|
| All4072 full reference | H2 |9.362276621558109e-6|1.7462750274178458e-5|6.103515625e-5|
| All4072 full reference | H3 |9.361339809852405e-6|1.7461420035284696e-5|6.103515625e-5|
| All4072 full reference | H4 |9.361339809852405e-6|1.7462238655827007e-5|6.103515625e-5|
| Original1631 H0 failures | H0 |4.5771543267751165e-5|4.6533143833487584e-5|6.866455078125e-5|
| Original1631 H0 failures | H1 |2.3369442678389557e-5|2.7587230336839468e-5|6.103515625e-5|
| Original1631 H0 failures | H2 |2.3374120418752064e-5|2.7592404467022415e-5|6.103515625e-5|
| Original1631 H0 failures | H3 |2.3371781548570812e-5|2.7590302593662368e-5|6.103515625e-5|
| Original1631 H0 failures | H4 |2.3371781548570812e-5|2.7591596073140334e-5|6.103515625e-5|

At live frame903/full, the conditional observed interval is the singleton
`R=0.6876106262207031` (`0x1.600e800000000p-1`). Its eligible-channel mask is
left=true/right=false; this scalar constraint should not be confused with the
channel of the largest raw whole-plugin audio error. The fixed model ratio
bounds are1.5160211026291186 through1.516021134775491 and yield one ratio word,
1069681915.

| Variant | Existing output gain word | Output gain | Distance to allowed interval |
| --- | ---: | ---: | ---: |
| H0 |1060113024|0.6876602172851562|4.9591064453125e-5|
| H1 |1060112832|0.6876487731933594|3.814697265625e-5|
| H2 |1060112832|0.6876487731933594|3.814697265625e-5|
| H3 |1060112832|0.6876487731933594|3.814697265625e-5|
| H4 |1060112832|0.6876487731933594|3.814697265625e-5|

At frame903/half, the observed interval is R=1 and the fixed ratio remains below
one; the original unity branch yields exact1 for every variant and all distances
are0. Both full/half903 traces retain decimal/hex bounds and every output word
in `DISTANCE-DIAGNOSTIC.json`.

This is an explicitly post-primary magnitude diagnostic, not a replacement
closure gate. The original near-full-closure condition remains failed:
only74/1631 failures close and1557 remain. The scalar reduction is evidence of
partial improvement under the fixed conditional graph; raw waveform benefit,
broader regressions and unseen validation remain unmeasured. Any whole-model
partial-improvement trial needs a separate source/gate freeze and root decision.
No candidate is created by this diagnostic.

`DISTANCE-DIAGNOSTIC-DECLARATION.json` pins the metric/populations and fixed
operands before these aggregates. `DISTANCE-DIAGNOSTIC-AUDIT.json` independently
reconstructs all4072 point distances, every aggregate and the903 traces from the
original word table, with the primary source/results/manifest hashes unchanged.
