# Optional reference continuation after an external timeout

This is a source-only operational proposal. It has not imported or executed the
frozen modules, inspected partial audio, or moved anything. Root may use it only
if the original reference stage actually times out and its Python/host processes
have stopped. It is unnecessary if the original stage completes. The frozen
study, all original attempts/logs, and scientific gates remain byte-for-byte
unchanged. Root must review the helper and pin its final SHA before execution.

The frozen external host starts one fresh process per complete block/repeat job,
then uses fresh plugin instances in its original lexical file order. The helper
uses exactly the original host/architecture/plugin/input/output/plan/rate/block
argument values and order. A partially rendered job is never resumed by case or
file. Its complete directory, including temporary files, is manifested before a
whole-directory rename into a unique failed-attempt evidence path. The canonical
job path must then be absent before a fresh full job can start.

The original stage's per-job `ATTEMPT.json` does not contain an output SHA
inventory. Its command, returncode0, exact original log SHA, and unchanged frozen
metadata checks provide completion evidence. The helper adds and rechecks a
complete byte/mode/directory/link manifest **after the timeout** before skipping
that job. This is a new post-timeout output anchor, not proof of hashes recorded
before the timeout. Root's operational GO must explicitly acknowledge the limit.
No scientific preflight pass is required merely to preserve a completed job.
An original successful ATTEMPT with invalid metadata stops preparation; it is
not automatically relabeled partial and rerendered.

## Root-only stages

Root creates `ROOT-OPERATIONAL-GO.json` from the incomplete example after recording
the external timeout and confirming both old processes stopped. It binds the
frozen source hash, final helper SHA, existing `AUTHORIZATION-reference.json` SHA,
a unique attempt ID, exact interrupted job name if any, and optional interrupted
preflight state. At most one original job can be interrupted because the frozen
executor is sequential. Root also pins one or more original timeout evidence
files within iteration17, including byte counts and SHA256. Existing
`ROOT-GO.json` must still equal the original authorization snapshot; neither is
rewritten by this helper.

1. `prepare --go-sha SHA` verifies authorization and frozen import sources before
   importing the unchanged executor. It verifies prior native/actual receipts,
   validates completed jobs, manifests and moves only the declared interrupted
   directories, and writes `attempts/ID/PREPARED.json`. Every original stage log,
   ATTEMPT, authorization and existing failure receipt stays at its original path
   and gets an unchanged-artifact pin. No host is executed in this stage.
2. `run-job --go-sha SHA --prepared-sha SHA --job NAME` executes exactly one pending
   full job. Its canonical output directory must be absent. New logs and attempts
   go under `attempts/ID/new-job-attempts/NAME/`; original stage artifacts are never
   overwritten. Successful metadata and complete-tree verification produce
   `JOB-COMPLETE.json`. Pending jobs must run in frozen order; all earlier pending
   completion receipts, logs and exact output trees are rechecked before the next
   job can start. Run each job in a separate tool call with enough timeout.
3. `finalize --go-sha SHA --prepared-sha SHA` rechecks every original and new
   completion anchor, runs unchanged frozen metadata checks and the complete
   `ck.preflight('reference')`, then creates `RENDER-reference.json` only if absent.
   Its original scientific fields/semantics are retained, plus one operational
   provenance object. A failed reference causal gate remains false; it is neither
   waived nor converted to success. The final receipt remains compatible with
   frozen `verify_role` and downstream analysis authorization.

All commands use the same helper with `-B`. The new attempt is append-only. No
command automatically retries its own failed operation. A second interruption,
invalid completion metadata, changed original artifact, existing unexpected
canonical directory, or partial continuation attempt stops for Root review.
Root must not reuse the attempt ID or overwrite a failed continuation.

If the original timeout occurs during preflight, Root declares that separately.
The complete interrupted preflight directory is likewise manifested and moved
before one fresh complete preflight is permitted. Finalization may itself need
a long nonblocking tool timeout because the unchanged preflight checks all1776
full stereo records and cell tables. It is not split or weakened here.

## Limits of this proposal

The helper relies on Root's observed external-timeout/process-stopped facts; it
does not discover or kill processes. The old tool timeout transcript must be
preserved independently because a killed Python process may never write a final
ATTEMPT or failure receipt. Root's evidence file records that absence rather
than fabricating a completed original attempt. New real-world process start
times differ, even though the frozen process/instance lifecycle is preserved;
repeatability and causal gates still decide the scientific eligibility.

Only storage/operational continuation is authorized. No partial output is used
to choose settings, no mixed/subset output set is assembled, and no buffer,
parameter, guard, lag, gain, output sample, model or science gate changes. No
optional H1 branch is executed or repaired. Original failed/partial files stay
locally recoverable in their complete preserved directories with SHA manifests.
No production, UI, Git or device action is included.
