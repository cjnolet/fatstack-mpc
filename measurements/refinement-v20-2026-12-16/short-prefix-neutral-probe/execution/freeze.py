"""Root-delegated source freeze only, before any neutral PCM is opened."""
from pathlib import Path
import ast
import hashlib
import json

OUT=Path(__file__).resolve().parent
STUDY=OUT.parent
V20=STUDY.parent


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())


assert sha(STUDY/"SOURCE-LOCK.json")=="c35f227f25ef350b16ada4c335a5298c3a27bf6cbd78c545bc2c1b7f4cedda39"
assert sha(STUDY/"SOURCE-PREPARATION.json")=="9afff229c84a0fba11efa15dc0eaa5f90bd9336c51abfb1e18459418171a77dc"
for p,d in read(STUDY/"SOURCE-LOCK.json")["files"].items(): assert sha(p)==d
refs=read(STUDY/"REFERENCES.json")
for p,d in refs["source_metadata_files"].items(): assert sha(p)==d
admission=V20/"control-wake-recovery-control/COLOR-HOST-ADMISSION.json"
assert sha(admission)=="ca0df86241936f5d170886a7e6f4b357a7b75145b74ee676b056eccfab852099"
assert read(admission)["Root_approved"] is True
helper=V20/"color-notification-control/acquire.py"
assert sha(helper)=="ec1853edc453f6f25ce920abc3c20c0cd1a1a5936c47782858f80ed6d8876775"
files={str(p):sha(p) for p in sorted(OUT.glob("*.py"))}
for p in OUT.glob("*.py"): ast.parse(p.read_text(),filename=str(p))
files[str(helper)]=sha(helper);files[str(admission)]=sha(admission)
files[str(V20/"color-notification-control/DRAFT-HOST-ADMISSION.json")]=sha(V20/"color-notification-control/DRAFT-HOST-ADMISSION.json")
colour_refs=V20/"color-notification-probe/REFERENCES.json"
files[str(colour_refs)]=sha(colour_refs)
for role,source_sha in (("native-h0","094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b"),("native-h2","677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6")):
    model=Path(refs["native_libraries_declared_not_opened"][role]["path"]).parent/"model.cpp"
    assert sha(model)==source_sha;files[str(model)]=source_sha
assert not (STUDY/"renders").exists() and not (OUT/"SOURCE-FROZEN.json").exists()
assert not list(OUT.glob("ROOT-GO*.json")) and not list(OUT.glob("RECEIPT*.json"))
frozen={"files":files,"study_source_lock_sha256":sha(STUDY/"SOURCE-LOCK.json"),
    "study_source_preparation_sha256":sha(STUDY/"SOURCE-PREPARATION.json"),
    "approved_host_admission":{"path":str(admission),"sha256":sha(admission)},
    "unchanged_live_check_helpers":{"path":str(helper),"sha256":sha(helper)},
    "Root_delegated_exact_stage_chain_authorized":True,
    "Root_scope":"adopt32each H0/H2; neutral16each; bothcomplete48predictionlocks; actualH2all48wordparity; reference48first32wordexactcache+all24ABpairs; STOPbeforeinterpretation",
    "research_canonical_head_held_by_Root":"3eb5d09601d5eebfab872996935c2fed640585ee",
    "all_workers_driver_word_control_formulas_frozen_before_any_new_neutral_PCM_read":True,
    "no_model_graph_parameter_input_threshold_fit_alignment_or_source_change":True}
with (OUT/"SOURCE-FROZEN.json").open("x") as stream: stream.write(json.dumps(frozen,indent=2,allow_nan=False)+"\n")
print(json.dumps({"execution_source_freeze_sha256":sha(OUT/"SOURCE-FROZEN.json"),"files":len(files),"no_PCM_binary_load_or_measurement":True},indent=2))
