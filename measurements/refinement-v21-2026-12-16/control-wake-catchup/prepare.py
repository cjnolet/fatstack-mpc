"""Source-only ONE H3 construction from pinned H2; never compile or render."""
from pathlib import Path
import difflib
import hashlib
import json

OUT = Path(__file__).resolve().parent
V20 = OUT.parent.parent/"refinement-v20-2026-12-16"
BASE = V20/"control-wake-recovery/control-wake-recovery/model.cpp"
EXPECTED = "677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6"


def sha_bytes(value): return hashlib.sha256(value).hexdigest()
def sha(path): return sha_bytes(Path(path).read_bytes())
def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream: stream.write(value)


original = BASE.read_bytes()
assert sha_bytes(original) == EXPECTED
text = original.decode()
anchor = """float smoothFloat(float state, float target, float decay) {
    const float next = std::fma(decay, state - target, target);
    return next == state ? target : next; // Intentional stagnation detection.
}
"""
helper = """float smoothFloatSteps(float seed, float target, float decay, uint64_t steps) {
    static_assert(sizeof(float)==4, "Exact control replay requires 32-bit float words.");
    float state=seed;
    for(uint64_t n=0;n<steps;++n) {
        state=smoothFloat(state,target,decay);
        // The exact target word is absorbing; do not skip the first step.
        if(std::memcmp(&state,&target,4)==0) break;
    }
    return state;
}
"""
gain_before = """            const bool gainExpired=!idleGates[3].awake && idleGates[3].quiet>=static_cast<uint64_t>(sampleRate);
            const bool gainAwake=idleGates[3].begin(a[0],a[1],count);
            if(gainExpired && gainAwake) inputGainState=static_cast<float>(targetInputGain);
"""
gain_after = """            const bool gainWasAsleep=!idleGates[3].awake;
            const uint64_t gainQuiet=idleGates[3].quiet;
            const bool gainAwake=idleGates[3].begin(a[0],a[1],count);
            if(gainWasAsleep && gainAwake) {
                if(gainQuiet>=static_cast<uint64_t>(sampleRate)) inputGainState=static_cast<float>(targetInputGain);
                else inputGainState=smoothFloatSteps(0.f,static_cast<float>(targetInputGain),controlDecay,gainQuiet);
            }
"""
comp_before = """            const bool compExpired=!idleGates[4].awake && idleGates[4].quiet>=static_cast<uint64_t>(sampleRate);
            const bool compAwake=idleGates[4].begin(a[0],a[1],count);
            if(compExpired && compAwake) { makeupDbState=targetMakeupDb;thresholdState=targetThreshold; }
"""
comp_after = """            const bool compWasAsleep=!idleGates[4].awake;
            const uint64_t compQuiet=idleGates[4].quiet;
            const bool compAwake=idleGates[4].begin(a[0],a[1],count);
            if(compWasAsleep && compAwake) {
                if(compQuiet>=static_cast<uint64_t>(sampleRate)) { makeupDbState=targetMakeupDb;thresholdState=targetThreshold; }
                else {
                    makeupDbState=smoothFloatSteps(1.f,targetMakeupDb,controlDecay,compQuiet);
                    thresholdState=smoothFloatSteps(1.f,targetThreshold,controlDecay,compQuiet);
                }
            }
"""
for before, after in ((anchor, anchor+helper), (gain_before,gain_after), (comp_before,comp_after)):
    assert text.count(before) == 1
    text = text.replace(before, after)
write(OUT/"h2/model.cpp", original.decode())
write(OUT/"h3/model.cpp", text)
write(OUT/"HELPER.cpp.txt", helper)
write(OUT/"PHYSICAL-DIFF.patch", "".join(difflib.unified_diff(original.decode().splitlines(True),text.splitlines(True),
      fromfile="h2/model.cpp",tofile="h3/model.cpp")))
reversed_text = text
for before, after in ((comp_before,comp_after), (gain_before,gain_after), (anchor,anchor+helper)):
    assert reversed_text.count(after)==1
    reversed_text=reversed_text.replace(after,before)
assert reversed_text.encode()==original
checks = {"baseline_sha256": EXPECTED, "candidate_sha256": sha(OUT/"h3/model.cpp"),
          "exact_three_source_replacements": True,
          "reverse_replacements_reproduce_complete_H2_bytes": True,
          "inherited_smoothFloat_source_unmodified": text.count(anchor)==1,
          "independent_gain_and_comp_pre_begin_snapshots": True,
          "long_branch_original_H2_assignments_retained": True,
          "short_branch_N_steps_from_original_seeds_then_ordinary_loop_unchanged": True,
          "early_exit_only_after_step_on_exact_4_byte_target_word": True,
          "N0_returns_seed_without_target_test": True,
          "no_compile_native_reference_audio_or_numerical_recurrence_execution": True,
          "new_canonical_HEAD_binding_pending_Root_H2_checkpoint": True}
write(OUT/"SOURCE-CHECKS.json",json.dumps(checks,indent=2)+"\n")
print("H3 source-only candidate",checks["candidate_sha256"])
print("minimal diff",sha(OUT/"PHYSICAL-DIFF.patch"))
