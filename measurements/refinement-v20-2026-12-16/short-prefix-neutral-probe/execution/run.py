"""Root-delegated fixed acquisition/control chain; no interpretation stage."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
STUDY = OUT.parent
PYTHON = "/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python"
STAGES = ("adoption", "native-neutral", "predictions-lock", "actual", "reference")
DEPS = {"adoption": (), "native-neutral": ("adoption",), "predictions-lock": ("adoption", "native-neutral"),
        "actual": ("predictions-lock",), "reference": ("predictions-lock", "actual")}
H = None


def read(path): return json.loads(Path(path).read_text())
def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for part in iter(lambda: stream.read(1 << 20), b""): h.update(part)
    return h.hexdigest()
def dump(path, value):
    with Path(path).open("x") as stream: stream.write(json.dumps(value, indent=2, allow_nan=False)+"\n")
def verify(files):
    for path, digest in files.items(): assert sha(path) == digest, path
def records(): return read(STUDY / "RECORDS.json")["records"]
def commands(): return read(STUDY / "COMMANDS.json")
def receipt(stage): return OUT / ("RECEIPT-"+stage+".json")


def source_check():
    f = read(OUT / "SOURCE-FROZEN.json"); verify(f["files"])
    assert f["study_source_lock_sha256"] == sha(STUDY / "SOURCE-LOCK.json")
    verify(read(STUDY / "SOURCE-LOCK.json")["files"])
    r = read(STUDY / "REFERENCES.json"); verify(r["source_metadata_files"])
    assert f["Root_delegated_exact_stage_chain_authorized"] is True
    assert str(Path(sys.executable).resolve()) == str(Path(PYTHON).resolve()) and not sys.flags.optimize
    for item in r["native_libraries_declared_not_opened"].values(): assert sha(item["path"]) == item["sha256"]
    assert sha(r["current_host"]["path"]) == r["current_host"]["sha256"]
    verify(read(r["actual_H2_binding"]["path"])["bundle_files"])
    return f


def helpers():
    global H
    if H is None:
        pin = read(OUT / "SOURCE-FROZEN.json")["unchanged_live_check_helpers"]
        assert sha(pin["path"]) == pin["sha256"]
        spec = importlib.util.spec_from_file_location("short_neutral_live_helpers", pin["path"])
        H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)
    return H


def live(full=True):
    f = source_check(); h = helpers()
    if full:
        identity = h.runtime_check(); host, admission = h.host_check(f)
        return {"runtime": identity, "approved_host_admission": admission, "host_binary": host["binary"]}
    return {"source_freeze_sha256": sha(OUT / "SOURCE-FROZEN.json")}


def require_receipt(stage):
    r = read(receipt(stage)); assert r["all_pass"] is True
    assert r["source_freeze_sha256"] == sha(OUT / "SOURCE-FROZEN.json"); verify(r["files"])
    rt = read(OUT / ("RUNTIME-"+stage+".json"))
    assert rt["all_pass"] is True and rt["call_error"] is None and rt["post_error"] is None
    return r


def authorize(stage):
    source_check(); a = read(OUT / ("ROOT-GO-"+stage+".json"))
    assert a["stage"] == stage and a["authorized"] is True and a["Root_delegated_authority"] is True
    assert a["source_freeze_sha256"] == sha(OUT / "SOURCE-FROZEN.json")
    assert a["study_source_lock_sha256"] == sha(STUDY / "SOURCE-LOCK.json")
    assert set(a["dependency_receipt_sha256"]) == set(DEPS[stage])
    for dep in DEPS[stage]:
        assert a["dependency_receipt_sha256"][dep] == sha(receipt(dep)); require_receipt(dep)
    return a


def load(path, row, digest=None):
    import numpy as np
    from scipy.io import wavfile
    if digest is not None: assert sha(path) == digest
    rate, x = wavfile.read(path)
    assert rate == 44100 and x.dtype == np.float32 and x.shape == (row["frames"], 2) and np.isfinite(x).all()
    return np.ascontiguousarray(x)


def inventory_row(row, path):
    x = load(path, row)
    return {"key": row["key"], "prefix": row["prefix"], "repeat": row["repeat"], "arm": row["arm"],
            "path": str(path), "sha256": sha(path), "raw_sha256": hashlib.sha256(x.tobytes()).hexdigest(), "frames": row["frames"]}


def pairs(rows):
    import numpy as np
    assert len(rows) == 48
    by = {(r["prefix"], r["repeat"], r["arm"]): r for r in rows}
    result = []
    for p in read(STUDY/"RECORDS.json")["prefix_order"]:
        for arm in read(STUDY/"RECORDS.json")["case_order"]:
            a,b=by[p,"A",arm],by[p,"B",arm]
            av,bv=load(a["path"],a,a["sha256"]),load(b["path"],b,b["sha256"])
            result.append({"prefix":p,"arm":arm,"complete_words_exact":bool(np.array_equal(av.view(np.uint32),bv.view(np.uint32)))})
    assert len(result) == 24
    return result


def save_receipt(stage, passed, files, **extra):
    dump(receipt(stage), {"stage": stage, "source_freeze_sha256": sha(OUT/"SOURCE-FROZEN.json"),
                         "all_pass": bool(passed), "files": files, **extra})


def adoption():
    result = {}; files = {}
    for role, old in commands()["adopt_existing_native_predictions_unmodified"].items():
        rows = []
        for item in old:
            row = next(r for r in records() if r["key"] == item["key"])
            assert sha(item["path"]) == item["sha256"]
            rows.append(inventory_row(row, item["path"])); files[item["path"]] = item["sha256"]
        assert len(rows) == 32; result[role] = rows
    save_receipt("adoption", True, files, roles=result, all64_existing_full_predictions_adopted_without_copy_or_render=True)


def neutral_worker(role, prefix, repeat):
    authorize("native-neutral"); live(full=False)
    import ctypes
    import numpy as np
    from scipy.io import wavfile
    call = next(c for c in commands()["native_neutral_API_calls_only_after_Root_GO"]
                if (c["role"],c["prefix"],c["repeat"]) == (role,prefix,repeat))
    row = next(r for r in records() if (r["prefix"],r["repeat"],r["arm"]) == (prefix,repeat,"all_neutral"))
    x = load(call["input"]["path"], row, call["input"]["sha256"])
    assert np.all(x[:prefix].view(np.uint32) == 0)
    output = Path(call["output"]); output.parent.mkdir(parents=True, exist_ok=False)
    buf = np.lib.format.open_memmap(output.parent/"returned-buffer.npy", mode="w+", dtype=np.float32, shape=x.shape)
    buf[:] = np.nan; buf.flush(); before = hashlib.sha256(x.tobytes()).hexdigest()
    library = ctypes.CDLL(call["library"]["path"]); fn = library.render_schedule
    floats = np.ctypeslib.ndpointer(dtype=np.float32, flags="C_CONTIGUOUS"); ints = np.ctypeslib.ndpointer(dtype=np.int32, flags="C_CONTIGUOUS")
    fn.argtypes = [ctypes.c_int,floats,floats,floats,ctypes.c_int,ints,floats,ctypes.c_int,ctypes.c_double]; fn.restype=ctypes.c_int
    initial=np.ascontiguousarray(call["initial_normalized_Output_Fatness_Color_Gain"],np.float32)
    frames=np.ascontiguousarray(call["event_frames"],np.int32); values=np.ascontiguousarray(call["event_values"],np.float32)
    status=error=None; parameter_bytes=(initial.tobytes(),frames.tobytes(),values.tobytes())
    try: status=fn(call["count"],x,buf,initial,11,frames,values,128,44100.)
    except BaseException as caught: error=repr(caught)
    finally: buf.flush()
    finite=bool(np.isfinite(buf).all()); unchanged=before==hashlib.sha256(x.tobytes()).hexdigest()
    params=parameter_bytes==(initial.tobytes(),frames.tobytes(),values.tobytes())
    dump(output.parent/"RETURN.json", {"role":role,"prefix":prefix,"repeat":repeat,"status":status,"error":error,
        "finite":finite,"input_unchanged":unchanged,"parameter_event_words_unchanged":params,
        "buffer_sha256":sha(output.parent/"returned-buffer.npy"),"buffer_retained_before_guards":True})
    assert status==0 and error is None and finite and unchanged and params
    wavfile.write(output,44100,np.asarray(buf)); assert load(output,row).tobytes()==buf.tobytes()
    live(full=False); assert sha(call["input"]["path"])==call["input"]["sha256"]
    dump(output.parent/"WORKER.json", {"all_pass":True,"source_freeze_sha256":sha(OUT/"SOURCE-FROZEN.json"),**inventory_row(row,output)})


def child(command, log):
    code=error=None
    try:
        with log.open("x") as stream: code=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT,timeout=1200).returncode
    except BaseException as caught: error=repr(caught)
    finally:
        dump(log.with_suffix(".json"),{"command":command,"returncode":code,"error":error,"log_sha256":sha(log),"no_retry_partial_files_preserved":True})
    assert code==0 and error is None,(command,code,error)


def native_neutral():
    files={}; rows=[]; folder=OUT/"attempts-native-neutral"; folder.mkdir(exist_ok=False)
    for call in commands()["native_neutral_API_calls_only_after_Root_GO"]:
        role,prefix,repeat=call["role"],call["prefix"],call["repeat"]
        command=[PYTHON,"-B",str(Path(__file__).resolve()),"worker","--role",role,"--prefix",str(prefix),"--repeat",repeat]
        child(command,folder/(role+"-p"+str(prefix)+"-"+repeat+".log"))
        path=Path(call["output"]); result=read(path.parent/"WORKER.json"); assert result["all_pass"] is True
        assert result["source_freeze_sha256"]==sha(OUT/"SOURCE-FROZEN.json"); rows.append({"role":role,**result})
        files.update({str(p):sha(p) for p in path.parent.iterdir() if p.is_file()})
    files.update({str(p):sha(p) for p in folder.iterdir() if p.is_file()})
    assert len(rows)==32
    save_receipt("native-neutral",True,files,rows=rows,neutral_outputs_per_role=16,no_reference_started=True)


def prediction_locks():
    assert not (STUDY/"renders/reference").exists()
    old=require_receipt("adoption")["roles"]; files={}; controls={}
    for role in ("native-h0","native-h2"):
        rows=list(old[role])
        for row in records():
            if row["arm"]=="all_neutral":
                call=next(c for c in commands()["native_neutral_API_calls_only_after_Root_GO"] if (c["role"],c["prefix"],c["repeat"])==(role,row["prefix"],row["repeat"]))
                rows.append(inventory_row(row,call["output"]))
        rows=sorted(rows,key=lambda r:next(i for i,v in enumerate(records()) if v["key"]==r["key"]))
        checks=pairs(rows); passed=all(r["complete_words_exact"] for r in checks)
        path=OUT/("PREDICTIONS-"+role+".json")
        dump(path,{"role":role,"rows":rows,"outputs":48,"A_B_pairs":checks,"all_pass":passed,
            "source_freeze_sha256":sha(OUT/"SOURCE-FROZEN.json"),"locked_before_any_new_reference_process":True})
        files[str(path)]=sha(path); controls[role]=passed
        files.update({r["path"]:r["sha256"] for r in rows})
    save_receipt("predictions-lock",all(controls.values()),files,roles=controls,complete48_predictions_each_role_before_reference=True)


def host_role(role):
    name="actual-h2" if role=="actual" else "reference"; folder=OUT/("attempts-"+role); folder.mkdir(exist_ok=False)
    ref=read(STUDY/"REFERENCES.json"); artifact=read(next(p for p in ref["source_metadata_files"] if p.endswith("automation-localization/ARTIFACT-LOCK.json")))
    if role=="reference": verify(artifact["bundle_inventories"][artifact["bindings"]["reference_bundle"]])
    for row in commands()["public_host_commands_only_after_Root_GO"]:
        if row["role"]!=name: continue
        live(full=False)
        child(row["command"],folder/("p"+str(row["prefix"])+"-"+row["repeat"]+".log"))
        live(full=False)
    import numpy as np
    plan_role="actual" if role=="actual" else "reference"; results=[]; files={}; inventory=[]
    target={r["key"]:r for r in read(OUT/"PREDICTIONS-native-h2.json")["rows"]} if role=="actual" else {r["key"]:r for r in commands()["reference_first32_word_exact_cache_controls"]}
    binding=read(ref["actual_H2_binding"]["path"])["bundle"] if role=="actual" else artifact["bindings"]["reference_bundle"]
    word=lambda v:struct.pack("<f",v)
    for row in records():
        output=STUDY/"renders"/name/("p"+str(row["prefix"]))/row["repeat"]/row["arm"]/"probe.wav"
        x=load(output,row); manifest=read(output.parent/"manifest.json")
        case=next(c for c in read(row["plans"][plan_role]["path"])["cases"] if c["name"]==row["arm"])
        assert Path(manifest["plugin"]).resolve()==Path(binding).resolve()
        assert manifest["plugin_name"]==("Fatstack" if role=="actual" else "SausageFattener")
        assert manifest["plugin_version"]==("0.2.9" if role=="actual" else "1.4.1.0")
        assert manifest["sample_rate"]==44100 and manifest["buffer_size"]==128 and manifest["warmup_cycles"]==0
        assert manifest["host"]=="JUCE 8.0.12" and manifest["latency_compensation"] is False
        assert list(manifest["normalized_parameters"])==list(case["parameters"])
        assert all(word(manifest["normalized_parameters"][k])==word(v) for k,v in case["parameters"].items())
        assert len(manifest["automation_events"])==len(case["events"])==11
        for a,e in zip(manifest["automation_events"],case["events"]):
            assert a["frame"]==e["frame"] and list(a["parameters"])==list(e["parameters"])
            assert all(word(a["parameters"][k])==word(v) for k,v in e["parameters"].items())
        expected_ids=artifact["public_parameter_ids"]["actual" if role=="actual" else "reference"]
        assert [str(p["id"]) for p in manifest["actual_parameters"]]==expected_ids
        for k,v in case["parameters"].items():
            hits=[p for p in manifest["actual_parameters"] if p["name"]==k or str(p["id"])==k]
            assert len(hits)==1 and word(hits[0]["normalized"])==word(v)
        assert len(manifest["files"])==1; entry=manifest["files"][0]
        assert entry["file"]=="probe.wav" and entry["frames"]==row["frames"] and entry["latency_samples"]==0
        assert Path(entry["input"]).resolve()==Path(row["input"]["path"]).resolve()
        exact=None
        if row["key"] in target:
            cache=target[row["key"]]; other=load(cache["path"],row,cache["sha256"])
            exact=bool(np.array_equal(x.view(np.uint32),other.view(np.uint32)))
        results.append({"key":row["key"],"all_metadata_pass":True,"complete_control_words_exact":exact})
        inventory.append(inventory_row(row,output)); files[str(output)]=sha(output); files[str(output.parent/"manifest.json")]=sha(output.parent/"manifest.json")
    checks=pairs(inventory)
    count=48 if role=="actual" else 32
    tested=[r for r in results if r["complete_control_words_exact"] is not None]
    assert len(tested)==count
    passed=all(r["complete_control_words_exact"] is True for r in tested) and all(r["complete_words_exact"] for r in checks)
    files.update({str(p):sha(p) for p in folder.iterdir() if p.is_file()})
    if role=="reference": verify(artifact["bundle_inventories"][artifact["bindings"]["reference_bundle"]])
    save_receipt(role,passed,files,rows=results,output_inventory=inventory,A_B_pairs=checks,complete_cache_or_native_controls=count,
        no_gain_latency_alignment_fit_interpretation_or_control_fallback=True)


def stage(stage):
    authorize(stage); before=live(); error=None
    try:
        assert not receipt(stage).exists(); verify(read(STUDY/"DECLARED-DATA-PINS.json")["files"])
        {"adoption":adoption,"native-neutral":native_neutral,"predictions-lock":prediction_locks,
         "actual":lambda:host_role("actual"),"reference":lambda:host_role("reference")}[stage]()
    except BaseException as caught:
        error=repr(caught)
        dump(OUT/("FAILURE-"+stage+".json"),{"stage":stage,"error":error,"all_partial_outputs_retained_no_retry_no_interpretation":True})
        raise
    finally:
        after=post_error=None
        try:
            verify(read(STUDY/"DECLARED-DATA-PINS.json")["files"]); after=live(); assert before==after
        except BaseException as caught: post_error=repr(caught)
        dump(OUT/("RUNTIME-"+stage+".json"),{"stage":stage,"source_freeze_sha256":sha(OUT/"SOURCE-FROZEN.json"),
             "before":before,"after":after,"call_error":error,"post_error":post_error,"all_pass":post_error is None})
        assert post_error is None,post_error


def driver():
    source_check()
    for name in STAGES:
        deps={dep:sha(receipt(dep)) for dep in DEPS[name]}
        for dep in DEPS[name]: require_receipt(dep)
        dump(OUT/("ROOT-GO-"+name+".json"),{"stage":name,"authorized":True,"Root_delegated_authority":True,
            "source_freeze_sha256":sha(OUT/"SOURCE-FROZEN.json"),"study_source_lock_sha256":sha(STUDY/"SOURCE-LOCK.json"),
            "dependency_receipt_sha256":deps,"scope":"Exact neutral acquisition/control chain only; STOP before interpretation."})
        child([PYTHON,"-B",str(Path(__file__).resolve()),"stage","--stage",name],OUT/("EXECUTION-"+name+".log"))
        require_receipt(name); print(name,"controls PASS",flush=True)
    assert not (OUT/"ROOT-GO-analyze.json").exists() and not (STUDY/"analysis").exists()
    dump(OUT/"COMPLETE-CONTROLS.json",{"source_freeze_sha256":sha(OUT/"SOURCE-FROZEN.json"),
        "receipts":{s:sha(receipt(s)) for s in STAGES},"all_controls_pass":True,"STOPPED_BEFORE_INTERPRETATION":True})


if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("action",choices=("driver","stage","worker"))
    parser.add_argument("--stage",choices=STAGES); parser.add_argument("--role",choices=("native-h0","native-h2"))
    parser.add_argument("--prefix",type=int); parser.add_argument("--repeat",choices=("A","B")); args=parser.parse_args()
    if args.action=="driver": driver()
    elif args.action=="stage": stage(args.stage)
    else: neutral_worker(args.role,args.prefix,args.repeat)
