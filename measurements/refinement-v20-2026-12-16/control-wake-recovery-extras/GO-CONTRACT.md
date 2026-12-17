# Root-owned freeze and independent stage authorization

This is a schema document, not a GO. The prepared module has no CLI freeze. Root must independently review the exact source lock and create a new `SOURCE-FROZEN.json` with:

```json
{
  "source_lock_sha256": "SHA(SOURCE-LOCK.json)",
  "source_preparation_sha256": "SHA(SOURCE-PREPARATION.json)",
  "canonical_head": "Root's exact current 40-character HEAD with the accepted 57 runtime files",
  "independent_source_review": {"path": "/absolute/review.json", "sha256": "SHA(review.json)"},
  "known930_result": {"path": ".../control-wake-recovery/RAW-RESULTS.json", "sha256": "exact SHA"},
  "fresh32_result": {"path": ".../control-wake-recovery/PREFIX-COMPARISONS.json", "sha256": "exact SHA"}
}
```

The independent review JSON must contain `all_required_source_controls_pass:true` and the exact `source_lock_sha256`. No source, eligibility receipt, model, runtime or compiled-library byte may change after binding. Both result receipts must refer to the same candidate source freeze/compile graph and expose every required passing gate; 930 known and 32 fresh rows are required. Root may checkpoint research beforehand if all accepted runtime bytes, committed blobs, modes and the 57-file set remain exact; the new freeze binds that actual HEAD.

Each distinct `ROOT-GO-STAGE.json` requires:

```json
{
  "stage": "STAGE",
  "authorized": true,
  "source_freeze_sha256": "SHA(SOURCE-FROZEN.json)",
  "source_lock_sha256": "SHA(SOURCE-LOCK.json)",
  "independent_source_review": {"path": "exact freeze object path", "sha256": "exact freeze object SHA"},
  "dependency_receipt_sha256": {"DEPENDENCY_STAGE": "SHA(RECEIPT-DEPENDENCY_STAGE.json)"}
}
```

Dependencies are fixed: `native-h0` has none; `native-h2` requires `native-h0`; `build-stage-guards` has none; `run-stage-guards` requires `build-stage-guards`; `analyze` requires `native-h0`, `native-h2` and `run-stage-guards`. An empty dependency map is required when there are no dependencies. Every dependency must have matching full file hashes, `all_pass:true`, unchanged source freeze and a successful post-attempt runtime receipt. In particular all 152 H0 cache comparisons must be word-exact before H2.

The two stage-guard GOs additionally require `stage_adapter_source_lock_sha256` from `STAGE-ADAPTER.json` and exact ordered `stage_adapter_allowed` lists: action `build` or `run`, followed by `h0:baseline`, `h0:edge-and-own-wake`, `h2:baseline`, `h2:edge-and-own-wake`. The executor forwards that exact GO to the unchanged adapter runner and requires exit 0 plus its complete success evidence, including `REPORT.json` for runs. No native-only successful exit can override a later sanitizer/report/assertion failure.

Each stage is an independent argv, cwd this packet:

```
/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python -B /absolute/control-wake-recovery-extras/run.py STAGE
```

Valid stages are `native-h0`, `native-h2`, `build-stage-guards`, `run-stage-guards`, `analyze`. Never use Python `-O`. Root must give outer commands sufficient duration and yield/wait without killing them; native batches and adapter children have their own 1,200-second bounds. Exclusive output creation prevents retries/overwrites. Source, protected runtime and pinned Python packages are checked before and after every stage and native batch; failed attempts and unsanitized output buffers remain. A failed scientific gate is retained and blocks any later use as a passing receipt. No promotion or installation is authorized.
