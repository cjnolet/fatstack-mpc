# V19 automation localization: design review before inputs

Status: source-only proposal. No input was copied, opened or hashed; no executor, freeze, synthetic test, configure/build, native/host/reference invocation, Git operation or device operation was performed. Only existing JSON/owned source metadata was inspected. The input hash in the proposal is inherited from two existing metadata pin maps.

## Resolved by Root

- Use the original 44.1 kHz delayed `automation_jumps/probe.wav`: 639674 stereo frames, original prefix353024, block128, warmup0, all eleven events and complete EOF.
- Four arms in fixed order: original; Color held0; Gain held normalized0.5 (0 dB); Fatness held0. Override initial and every event value only. Keep all eleven cuts and all original setters, including no-op calls.
- Preserve original API schema and object insertion order: reference Fatness/Color/Gain via IDs0/1/2; H0 Output/Fatness/Color/Gain with constant Output normalized0.800000011920929; native ordered four-value vectors. Shared setter count/order are identical across arms within a role, not identical between different plugin APIs.
- Use accepted native209, actual accepted H0 VST3, the existing frozen host and installed reference. No new host configure/build; this reuses the previously exercised nonempty-events API and makes no empty-events semantics claim.
- Two independent process repeats, fresh instance per arm, same four-arm order. Eight outputs per role. Native baseline must match accepted cachedH0 word-exact; all eight actual/native pairs must be word-exact before reference.
- Four reference repeat pairs must be word-exact. New original reference versus cached original has a prospective full-record max-error gate <=1e-9 FS, retaining all raw metrics. This permits only the known floor scale and is not a word-exact old-cache claim.
- Preserve full records, exact metadata and finite outputs; no alignment, latency compensation, trim, gain/floor correction, fit, model build, production/Git/device change or sealed holdout access.
- Colorheld0 also fixes the modeled knee0.9; Fatness0 need not bypass compression. These are public-control interventions, not unique private-stage bypasses or candidate fixes.

## Design approval points

1. Approve the explicit lifecycle: two new processes for each role; each process runs all four arms with fresh per-arm instances in fixed order. Execute both native repeats, then both actual-H0 repeats and all eight parity gates, then both reference repeats. This deliberately does not substitute one process per arm.
2. Approve the fixed diagnostic partitions in `PROPOSAL.json`: prefix; first20ms; 20–100ms; after100ms; full, using the declared prefix boundary rather than a newly fitted onset. Additional event intervals are `[0,event1)` and each original event to next event/EOF; these retain every frame and are secondary to full-record metrics.
3. Approve the metrics/witness definition: per-channel and pooled-stereo raw errors/levels, original Float32 word mismatch and signed-zero counts, deterministic first/worst peak coordinates, public parameter/event context and public input/output drive levels. Any chunk schedule derived from reviewed source must be labelled source-derived; no frozen-host runtime trace or per-event readback is invented.
4. Confirm staged authorization: design GO permits preparing the single copied/verified input, exact role plans and bounded executor/analysis sources for separate source/freeze review. It does not itself authorize rendering unless Root explicitly says so.

## Confounds that remain even if all controls pass

The held value changes startup state throughout the long prefix, not only the subsequent jumps. Each arm changes gain/EQ/compression/knee interactions and downstream drive. Fresh instances do not prove no module globals, and fixed arm order is one bounded process sequence. Cached baseline context may differ; cache gates check whether that matters at the declared tolerances. Cross-arm prefixes need not match. Error peaks may move, so retain full-record and fixed-partition witnesses for every arm. A smaller error in a held-control arm is diagnostic evidence only; it is not a product change or a unique private-stage attribution.

Stop here for Root design GO.
