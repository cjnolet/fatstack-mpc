# V19 prepared runner contract

Preparation only: the original single input was copied byte-for-byte and SHA-256 verified; cache WAVs were hash-verified as opaque files. No WAV/sample decoder, prepared module, synthetic numerical control, native library or host was invoked. The four original proposal documents describe the earlier proposal stage and are retained unchanged.

`SOURCE-INPUT-PLAN-LOCK.json` binds every prepared source, role plan, input, original metadata declaration, accepted artifact/dependency lock and Python runtime pin map. It deliberately binds source/runtime identities rather than Git HEAD, allowing unrelated approved documentation checkpoints. The accepted bundles retain all19 original files (7Fatstack,12reference); native209 plus its existing source/framework/helper/license dependency pins and all57 protected product runtime files are preserved. Python/NumPy/SciPy files are pinned by opaque file hash and version metadata without scientific imports.

## Independent review and freeze

Independent review is source-only until Root issues a numerical-stage GO. The review JSON consumed by the runner must contain `all_required_source_controls_pass: true` and `source_input_plan_lock_sha256` equal to this packet's exact lock SHA. Root then writes a new `FROZEN-BEFORE.json` containing the exact `source_input_plan_lock_sha256`, `records_per_role: 8`, `shared_inputs: 1`, and `independent_source_review: {"path": "/absolute/review.json", "sha256": "..."}`. No freeze is created by this preparation.

## Separate stage authorization

The sole entry point is the pinned zigenv Python with `-B run.py STAGE`. Stage names are `synthetic`, `native`, `actual`, `reference`, `analyze`. Each requires a new `ROOT-GO-STAGE.json` containing exactly matching `stage`, `authorized: true`, `source_freeze_sha256`, `source_input_plan_lock_sha256`, `independent_source_review` (the same object as the freeze), and ordered `dependency_receipt_sha256` object. Dependencies in order are:

- synthetic: no dependencies (`{}`).
- native: synthetic.
- actual: synthetic, native.
- reference: synthetic, native, actual.
- analyze: synthetic, native, actual, reference.

Each dependency value is the exact SHA-256 of `RECEIPT-STAGE.json`. The runner snapshots each Root GO before numerical execution. All preceding controls must pass, except an explicit analyze GO may retain descriptive results after failed reference repeat/cache controls. Native/cache or actual/native-parity failures always block reference. Raw role receipts and failure artifacts are written and preserved; there are no retries, replacements, relaxed gates or correction paths. Run Python without `-O`; all assertions are required.

## Bounded lifecycle and outputs

Native launches two fresh worker processes, A then B. Each loads accepted native209 once and makes four ordered `render_schedule` calls, each constructing a fresh DSP. Actual then reference each launch the frozen host twice, A then B; each host uses the same four-case plan and exactly one input, creating a fresh plugin instance per arm. The fixed arm order is original, Colorheld0, Gainheld0dB, Fatnessheld0. Every role has eight639674x2 Float32 outputs. Child timeout is1200seconds, with logs and attempt receipts retained even on timeout. Warmup0 uses the existing host default because that CLI rejects an explicit0.

The existing frozen host is reused for its previously exercised nonempty-event API. Its exact source-at-original-compile provenance is unresolved. The runner does not configure/build/modify it and does not claim new empty-event semantics or an instrumented runtime callback trace. The deterministic callback schedule uses original block128 and all11cuts; held values never remove a setter or event. Metadata readback is initial-state only; per-event values remain declared requests, not invented readbacks.

`synthetic_controls.py` is SOURCE ONLY until its separate GO. It defines analysis fixtures for signed zero, raw RMS/peak, zero dB/ratio flags, witnesses/event context, exact gate boundary, NaN rejection, setter order, role plans and complete event/window partitions. It reads no audio input/cache and loads no DSP/plugin.

All eight actual/native full-word parity pairs must pass before reference. Native original/cache is full-word exact, reference A/B is full-word exact per arm, and original reference/cache has prospectively frozen raw max absolute error <=1e-9FS with all raw word/sign-zero metrics retained. Cross-arm prefixes are never required to match.

Analysis retains full primary and both per-channel metrics, four fixed nonoverlapping prefix/live windows plus full, and all12 fixed event intervals. It promotes original Float32 samples to Float64 only for subtraction/reductions, compares original uint32 words independently, preserves first/peak coordinates in original frames and outputs public input/output drive levels. Error witnesses include original event context and full normalized vector/words. Zero dB values are JSONnull with explicit reasons; no NaN/Infinity or arbitrary dB floor.

Raw `analysis/RESULTS.json` is written before any chart could be requested. This runner contains no chart stage, fit, phase/epoch search, coefficient/model prediction, alignment, latency compensation, normalization, floor subtraction, trim, arm-selection or production edit. A held-control improvement is diagnostic only: startup, drive, EQ/knee/compression and process-state confounds in the approved proposal remain.

## Prefreeze returned-buffer retention correction

The initial unfrozen packet is preserved completely under `superseded-before-failure-buffer-fix/`, with all18 originally locked source/input files byte-identical and the original lock9f471bc5 retained. The narrow correction changes only `run.py` behavior when native status is nonzero or a returned buffer has nonfinite values. Before raising that same failing guard, it writes a failure-only `.npy` containing the returned Float32 words and JSON metadata for status, dtype/shape/order, raw-word SHA-256, saved-file SHA-256 and nonfinite count. NaN payloads, signed zeros and any initial NaN filler remain evidence; failed buffers never substitute for successful render WAVs, pass a finite gate, trigger a retry or alter analysis. The successful render path and all scientific gates remain unchanged. This is source-reviewed behavior, not an executed or numerically tested diagnostic.
