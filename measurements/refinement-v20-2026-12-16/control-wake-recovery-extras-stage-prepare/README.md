# Original stage, empty-call and fixture harness adapter — source only

Four generated bindings reuse the exact established CPP baseline and the exact
original composition CPP + EDGE_CPP + HELPERS + WAKE_CPP. Only the core include
literal and original fixture path literals are substituted. Source constants
were extracted with stdlib AST literal parsing, without importing the old
Python modules, compiling, calling DSP, or reading/hash-checking any WAV.

H0 and H2 are included by absolute reference from the accepted control-wake-
recovery packet. Frozen source209 FastApprox/SDK headers are include paths,
without copied or modified core/header code. Baseline uses O1; the complete
edge/own-wake/fixture extension uses O3. Both keep original address/undefined
sanitizers, strict FP flags and recovery disabled. BUILD-COMMANDS.json contains
the complete four future argv arrays; no build ran during preparation.

Original assertions retain all established math/stress/nonfinite/reset/alias
checks, the full 44 rate/I-O matrix, 484 zero-frame null-buffer calls, 9 delayed
own-wake cases/18 first-feedthrough checks, 35 strict idle contracts and all
32 original complete public-audio fixtures at their original blocks/warmups/
tolerances. FIXTURE-CONTRACT.json points to the existing metadata with declared
WAV hashes. Future runs hash all 64 original input/reference files before and
after execution, then retain complete logs and reports. No new reference is
rendered, no tolerance is changed, and no original assertion is removed.

Compatibility is source-only: original finite Gain settings lie in [−24,+24], inside
accepted raw209's [−36,+36]. The original harness has no assertion requiring
the older Gain endpoints. Original Output settings remain within [−24,+6].
This proves the settings are in range, not that the harness will pass H0/H2.

Coverage boundary: the original tests cover zero-frame/null-buffer state no-op,
nonfinite/invalid rates, nonfinite parameters/audio and direct zero-count gate
updates. They do not include explicit numInputs=0/numOutputs=0 or negative-frame
assertions. The adapter preserves that boundary and does not claim new invalid-
I/O empirical coverage. Original core early returns remain source behavior.

The extras orchestrator owns independent known930/fresh32 eligibility and its
source freeze/review. Invoke pinned Python -B runner.py --go <extras GO path>
--operation build:h0:baseline, or any fixed build/run × h0/h2 × baseline/
edge-and-own-wake operation. The GO must be in the sibling extras directory,
have authorized:true, stage build-stage-guards or run-stage-guards,
source_freeze_sha256 equal to extras/SOURCE-FROZEN.json,
stage_adapter_source_lock_sha256 equal to this adapter lock, and the exact
operation in stage_adapter_allowed. No adapter GO/freeze is created here.

Results are fixed at results/CORE/SUITE/. Build retains check, compile.log and
COMPILE.json. Run retains stdout.log, stderr.log, RUN.json and (only after all
original assertions, sanitizer and original coverage-count checks pass)
REPORT.json. The caller must require a zero runner exit and REPORT.json for
run success. Native/report failure remains preserved with no retry or repair.
No production, Git, device, promotion or sonic identity claim follows.
