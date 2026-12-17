# Root review/freeze/stage binding

Independent review JSON must expose `all_required_source_controls_pass:true`, exact `source_lock_sha256`, and `zero_state_source_argument_accepted:true` under the declared future input/environment premises. Root then creates NEW `FROZEN-BEFORE.json` with `source_lock_sha256`, `canonical_head:3eb5d09601d5eebfab872996935c2fed640585ee`, and `independent_source_review:{path,sha256}`. None is created by preparation.

Separate `ROOT-GO-build.json`, `ROOT-GO-render.json`, `ROOT-GO-compare.json` each require matching `stage`, `authorized:true`, `source_freeze_sha256` (SHA of FROZEN-BEFORE), `source_lock_sha256`, exact `independent_source_review`. Use pinnedSDKPython-B `run.py STAGE`, without-O. Build compiles exactly the two header-range bindings; same core/bridge/source maps, strictflags and source controls. No build authorizes load/audio.

Render/compare additionally require `compile_receipt_sha256:{cold:...,silent-first:...}` and `build_runtime_receipt_sha256` (RUNTIME-build.json). Compare also requires `render_receipt_sha256` and `render_runtime_receipt_sha256`. All compile/fidelity/runtime/source bindings must pass under the same freeze. Worker subprocesses inherit the explicit renderGO, execute one freshcase/mode each and retain their own RUNTIME/WORKERreceipts and fullbuffers before guards. Parent retains every command/log/error/partialtree. Missing/failednative/timeout stops collection; ordinary fidelity failures remain visible and block compare.

Only compare imports/traverses trace values for carrier interpretation after ALL20ON+20OFF fullcacheparities,20ON/OFFaudioequalities and instrumentation controls pass. Input/proof predicates remain explicit; an unestablished premise is not fabricated into a zero-memory result. No reference measurements or candidate-model/source edits are authorized.

The zero-state argument is limited to the owned ColorLEFT output. It neither measures memories nor proves RIGHT/downstream equality; those remain possible whole-plugin history carriers. Independent review must accept that limited argument under its explicit premises, rather than a whole-plugin exclusion.
