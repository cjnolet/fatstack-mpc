# Root-owned audit freeze and stage GO contract

Root independently reviews SOURCE-LOCK.json and creates one JSON source freeze
per authorized stage: AUDITOR-FROZEN-controls.json, AUDITOR-FROZEN-known.json,
AUDITOR-FROZEN-fresh.json. Each has stage, source_lock_sha256 and
independent_source_review:{path,sha256}. The review JSON must expose
all_required_source_controls_pass:true and the exact source_lock_sha256.
No freeze is created during preparation.

Each separate ROOT-GO-STAGE.json requires stage, authorized:true,
auditor_freeze_sha256, source_lock_sha256 and the same independent_source_review.
Known/fresh GOs also bind controls_sha256, controls_runtime_receipt_sha256 and
exact data_artifacts:{label:{path,sha256}} from DATA-GO-SCHEMA.json. Both controls
and its post-attempt runtime receipt must pass with no call error. All scientific
imports/data access occur after these checks. The executable is the original
pinned SDK Python; invoke python -B audit.py controls|known|fresh, without -O.

Known mode authorizes all fixed 930 candidate/bookkeeping/known-cache/reference
files, their declared input hashes, immutable closed baseline proof, and opaque
hashes for the separately fixed prefix predictions/native/actual provenance.
It does not decode fresh-prefix/reference recordings. No producer execution,
proprietary binary traversal or audio rendering occurs.

Fresh mode additionally authorizes the complete fixed 32 input/native/actual/
reference/H2 recordings, retained native buffers, old source input construction,
all fixed manifests and exact receipt/authorization files. It depends on the
passing known DATA audit, COMPLETE.json and RUNTIME-known.json; a scientific
known930 failure requires rejected_model_observations_only:true in the fresh GO.
The exact same common artifact hashes must remain bound. The public reference
GO and executed authorization must include h2_prefix_predictions_frozen_sha256
matching the preexisting fixed prediction lock. This requirement cannot be waived
by a reported metric improvement.

Every attempt retains the authorization snapshot, source/runtime rechecks in a
finally receipt, all full/partial recomputations and discrepancies, without
retry/overwrite. Scientific gate failure is recorded permanently; a field or
control audit failure raises after retaining evidence. Root may authorize the
fixed public panel after a known H2 scientific failure, but no fresh result can
reverse rejection. Extra checks need separate future source/GO and remain pending.
