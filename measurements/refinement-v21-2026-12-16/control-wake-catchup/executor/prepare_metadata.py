"""Source/JSON preparation only. Never imports numerics or opens PCM/binaries."""
from pathlib import Path
import copy
import hashlib
import json

OUT=Path(__file__).resolve().parent
STUDY=OUT.parent
V20=STUDY.parent.parent/"refinement-v20-2026-12-16"
PREFIXES=(0,127,128,257,4096,22016,44160,88320)
ARMS=("original","fatness_color_held","all_neutral")
metadata_pins={}


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):
    path=Path(path);metadata_pins[str(path)]=sha(path)
    return json.loads(path.read_text())
def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x") as f:f.write(json.dumps(value,indent=2,allow_nan=False)+"\n")
def asset(path,digest,format="wav"):return {"path":str(path),"sha256":digest,"format":format}


records=[];refs=read(V20/"control-wake-recovery/REFERENCES.json")
oldrows=read(refs["tables"]["RECORDS.json"]["path"])["records"]
pins=read(refs["tables"]["DATA-PINS.json"]["path"])["files"]
results=read(V20/"control-wake-recovery/RAW-RESULTS.json")
oldresults={r["key"]:r for r in results["rows"]}
assert len(oldrows)==len(oldresults)==930
for row in oldrows:
    r=copy.deepcopy(row);before=oldresults[r["key"]]
    static=not r["events"]
    negative_guard=r["suite"]=="color24"and"negative-silent-first/"in r["key"]
    longmacro=r["family"]=="automation" and r["prefix"]>=int(r["rate"])
    records.append({"key":"known930/"+r["key"],"panel":"known930","metric_kind":"v20",
        "row":r,"input":asset(r["input"],pins[r["input"]]),
        "reference":asset(r["reference"],r["reference_sha256"]),
        "h2":asset(before["output"],before["sha256"]),"h2_full_metric":before["after"]["all"],
        "require_H3_H2_complete_words":static or longmacro or negative_guard,"minimum_full_improvement":None,
        "preservation_reason":"fixed negative Gain fixture"if negative_guard else"fixed targets since reset" if static else "long original automation" if longmacro else None})
qrecords=read(V20/"short-prefix-neutral-probe/RECORDS.json")["records"]
qbefore={r["key"]:r for r in read(V20/"short-prefix-neutral-probe/analysis/PRIMARY-RESULTS.json")["primary_pairs"] if r["role"]=="native-h2"}
qh2={r["key"]:r for r in read(V20/"short-prefix-neutral-probe/execution/PREDICTIONS-native-h2.json")["rows"]}
qref={r["key"]:r for r in read(V20/"short-prefix-neutral-probe/execution/RECEIPT-reference.json")["output_inventory"]}
for q in qrecords:
    case=next(c for c in read(q["plans"]["native"]["path"])["cases"] if c["name"]==q["arm"])
    row={"key":q["key"],"rate":44100,"frames":q["frames"],"block":128,"prefix":q["prefix"],
         "initial":case["initial"],"events":[{"frame":f,"values":v}for f,v in zip(case["event_frames"],case["event_values"])],
         "suite":"prefix48","family":"automation","kind":q["arm"],"history":str(q["prefix"]),"scalar":"","repeat":q["repeat"]}
    required=q["arm"]=="all_neutral" or q["prefix"]>=44288
    target=(q["arm"]=="fatness_color_held" and q["prefix"] in (0,256,8192,32768,44032)) or (q["arm"]=="original" and q["prefix"] in (256,8192,32768,44032))
    records.append({"key":"prefix48/"+q["key"],"panel":"prefix48","metric_kind":"Q","row":row,
        "input":asset(q["input"]["path"],q["input"]["sha256"]),
        "reference":asset(qref[q["key"]]["path"],qref[q["key"]]["sha256"]),
        "h2":asset(qh2[q["key"]]["path"],qh2[q["key"]]["sha256"]),
        "h2_full_metric":qbefore[q["key"]]["raw"]["full"]["pooled_stereo"],
        "require_H3_H2_complete_words":required,"minimum_full_improvement":.01 if target else None,
        "preservation_reason":"neutral" if q["arm"]=="all_neutral" else "long prefix" if required else None})
factor=V20/"control-wake-factorial-guard"
fprotocol=read(factor/"PROTOCOL.json");fresults=read(factor/"NATIVE-RESULTS.json")
ffiles=read(factor/"FINAL-RECEIPT.json")["files"]
fcases=read(factor/"native-plan.json")["cases"]
for f in fresults["rows"]:
    case=next(c for c in fcases if c["name"]==f["arm"])
    row={"key":f["key"],"rate":44100,"frames":639674,"block":128,"prefix":353024,
         "initial":case["initial"],"events":[{"frame":a,"values":b}for a,b in zip(case["event_frames"],case["event_values"])],
         "suite":"factorial16","family":"automation","kind":f["arm"],"history":"long","scalar":"","repeat":f["repeat"]}
    h2=factor/"renders/native"/f["repeat"]/(f["arm"]+".npy")
    records.append({"key":"factorial16/"+f["key"],"panel":"factorial16","metric_kind":"factorial","row":row,
        "input":asset(fprotocol["input"]["path"],fprotocol["input"]["sha256"]),
        "reference":asset(f["files"]["reference"]["path"],f["files"]["reference"]["sha256"]),
        "h2":asset(h2,ffiles[str(h2)],"npy"),"h2_full_metric":f["after"],
        "require_H3_H2_complete_words":True,"minimum_full_improvement":None,"preservation_reason":"factorial guard"})
assert len(records)==994 and len({r["key"]for r in records})==994
assert sum(r["minimum_full_improvement"] is not None for r in records)==18
dump(OUT/"KNOWN-994-v2.json",{"records":records,"entries":994,"not_994_unique_settings":True})
fresh=[]
for prefix in PREFIXES:
    planfiles={}
    for role in ("native","actual","reference"):
        oldpath=V20/"short-prefix-neutral-probe/plans"/(role+"-p353024.json")
        original=read(oldpath);plan=copy.deepcopy(original)
        assert [c["name"]for c in plan["cases"]]==list(ARMS)
        for c in plan["cases"]:
            if role=="native":c["event_frames"]=[x-353024+prefix for x in c["event_frames"]]
            else:
                for event in c["events"]:event["frame"]+=prefix-353024
        path=OUT/"plans"/(role+"-p"+str(prefix)+".json");dump(path,plan)
        planfiles[role]={"path":str(path),"sha256":sha(path)}
    native=json.loads(Path(planfiles["native"]["path"]).read_text())["cases"]
    for repeat in ("A","B"):
        for arm in ARMS:
            case=next(c for c in native if c["name"]==arm)
            row={"key":"p"+str(prefix)+"/"+repeat+"/"+arm+"/probe.wav","rate":44100,"frames":prefix+286650,
                 "block":128,"prefix":prefix,"initial":case["initial"],
                 "events":[{"frame":f,"values":v}for f,v in zip(case["event_frames"],case["event_values"])],
                 "suite":"fresh48","family":"automation","kind":arm,"history":str(prefix),"scalar":"","repeat":repeat}
            fresh.append({"key":row["key"],"panel":"fresh48","metric_kind":"Q","row":row,"plans":planfiles,
                "input_path":str(OUT/"inputs"/("p"+str(prefix))/"probe.wav"),
                "require_H3_H2_complete_words":arm=="all_neutral" or prefix>=44160,
                "minimum_full_improvement":None,"known_prefix0_anchor":prefix==0})
assert len(fresh)==48
dump(OUT/"FRESH-48.json",{"records":fresh,"prefixes":PREFIXES,"arms":ARMS,"repeats":["A","B"],
    "48_new_recordings_not_all_unseen_conditions":True,"prefix0_known_overlap_anchor":True,
    "same_known_suffix_only_prefix_histories_are_new":True})
qrefs=read(V20/"gain-wake-probe/REFERENCES.json")
dump(OUT/"INPUT-SEMANTICS.json",{"source":qrefs["input_file"],"source_frames":639674,"source_prefix":353024,
     "construction":"positive Float32 zero stereo prefix + literal source[353024:] words",
     "live_suffix_frames":286650,"rate":44100,"channels":2,"prefixes":PREFIXES,
     "original_37frame_tail_preserved_inside_literal_suffix":True,"warmup_cycles":0,
     "cuts":"original11 event frames shifted only by prefix-353024; all case/vector/setter orders unchanged",
     "callbacks":"unchanged native bridge; host block128 split exactly at those11 cuts",
     "no_PCM_read_or_input_created_by_preparation":True})
dump(OUT/"DECLARED-DATA-PINS.json",{"files":{a["path"]:a["sha256"]for r in records for a in(r["input"],r["reference"],r["h2"])},
     "source_input":qrefs["input_file"],"hashes_adopted_from_closed_metadata_no_asset_open":True})
dump(OUT/"METADATA-ORIGIN.json",{"files":metadata_pins,"source_preparation_only_no_PCM_binary_native_or_numeric_execution":True})
print("prepared known994 and future48 plans; no PCM/input/execution")
