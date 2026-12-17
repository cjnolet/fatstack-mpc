Source-only additive analysis of all36 main clock/guard recordings. PLAN.md
predeclares global phase256 and six fixed self-comparison lags; the separate
FIRST-DIFFERENCE-PLAN.md predeclares full LEFT B−A/C−B/C−A first word/numeric
differences including nulls and signed zeros. Neither plan nor the main packet
is changed. No best lag, shift, fitted delay, model or raw score correction.

The supplemental SOURCE-LOCK pins both plans, this script and the main source
lock/prepare/records before any new clock numerical output is read. Execution
imports only the pinned main prepare, calls its source_check/environment_check
before/after, and requires passed() for ALL five completed main stages before
reading any output values. All36 raw files come from those verified receipts.
It never calls the already-consumed main authorization or reuses its GO.

Root must separately write ROOT-GO-analysis.json with authorized:true,
stage:analysis, source_lock_sha256, plan_sha256,
first_difference_plan_sha256, main_source_lock_sha256,
main_source_freeze_sha256, and main_completed_stages. The latter maps each of
inputs/native/actual/reference/analysis to its exact receipt_sha256 and
runtime_sha256. One authorized attempt is allowed; per-record partial JSON,
phase CSV, failures and full post-audit are preserved. This preparation creates
no GO or freeze, imports no prepared source and reads no numeric output.
