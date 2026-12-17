"""Independent two-screen raw-six known-data audit; no producer/model/plugin code imported."""
from pathlib import Path
import argparse
import hashlib
import io
import importlib.metadata
import json
import platform
import struct
import sys

OUT = Path(__file__).resolve().parent
BASE = OUT.parent
META, FILES, ISSUES = {}, {}, []
np = wav = None

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""): h.update(b)
    return h.hexdigest()
def read(path):
    path = Path(path); b = path.read_bytes(); META[str(path)] = hashlib.sha256(b).hexdigest()
    return json.loads(b)
def require(value, label):
    if not value: ISSUES.append(label)
def verify(files):
    for p, h in files.items():
        require(sha(p) == h, "hash " + p)
        require(p not in FILES or FILES[p] == h, "conflicting pin " + p)
        FILES[p] = h
def save(path, value):
    with Path(path).open("x") as f: f.write(json.dumps(value, indent=2, allow_nan=False) + "\n")
def load(path, frames):
    path = str(path); b = Path(path).read_bytes()
    if path not in FILES or hashlib.sha256(b).hexdigest() != FILES[path]: raise RuntimeError("Unpinned WAV " + path)
    rate, x = wav.read(io.BytesIO(b))
    if rate != 96000 or x.dtype != np.float32 or x.shape != (frames, 2) or not np.isfinite(x).all(): raise RuntimeError("WAV format " + path)
    return x
def metric(a, b, begin=0, channel=None):
    if not a.size: return {"words": 0}
    x = np.array(a, dtype=np.float64); y = np.array(b, dtype=np.float64); d = x - y
    kind = np.uint32 if a.dtype.itemsize == 4 else np.uint64
    aw = np.ascontiguousarray(a).view(kind).ravel(); bw = np.ascontiguousarray(b).view(kind).ravel()
    diff = np.flatnonzero(aw != bw); channels = 2 if a.ndim == 2 else 1
    return {"peak_FS": float(np.max(np.abs(d))), "rms_FS": float(np.sqrt(np.sum(d*d, dtype=np.float64)/d.size)),
        "reference_rms_FS": float(np.sqrt(np.sum(y*y, dtype=np.float64)/y.size)),
        "words": int(a.size), "equal_words": int(a.size-len(diff)), "word_exact": not bool(len(diff)),
        "numeric_nonzero_count": int(np.count_nonzero(d)),
        "small_word_differences": None if len(diff) > 16 else [{"frame": begin+int(k)//channels,
            "channel": int(k)%channels if channel is None else channel, "a_word": hex(int(aw[k])), "b_word": hex(int(bw[k]))} for k in diff]}
def group(a, b, begin=0):
    return {"stereo": metric(a,b,begin), "per_channel": [metric(a[:,k],b[:,k],begin,k) for k in (0,1)]}
def score(a,b,windows):
    return {"full": group(a,b), "windows": {k:group(a[lo:hi],b[lo:hi],lo) for k,(lo,hi) in windows.items()}}
def same(a,b,label):
    for k in ("peak_FS","rms_FS","reference_rms_FS","words","equal_words","word_exact","numeric_nonzero_count"):
        if k in b: require(a.get(k) == b[k], label+"/"+k)
    if "bitwise_exact" in b: require(a["word_exact"] == b["bitwise_exact"], label+"/bitwise_exact")
def samegroup(a,b,label):
    same(a["stereo"],b["stereo"],label+"/stereo")
    for k in (0,1): same(a["per_channel"][k],b["per_channel"][k],label+"/channel"+str(k))
def samescore(a,b,label):
    samegroup(a["full"],b["full"],label+"/full")
    require(set(a["windows"])==set(b["windows"]),label+"/windows")
    for k in b["windows"]: samegroup(a["windows"][k],b["windows"][k],label+"/"+k)

def receipts(p, prefix):
    freeze=read(p/"FROZEN-BEFORE.json"); lock=read(p/"SOURCE-LOCK.json")
    for key,name in (("source_lock_sha256","SOURCE-LOCK.json"),("protocol_sha256","PROTOCOL.json"),("adoption_sha256","ADOPTION.json")):
        require(sha(p/name)==freeze[key],str(p)+"/"+key)
    review=freeze["independent_review"]; require(sha(review["path"])==review["sha256"],str(p)+"/review")
    require(read(review["path"])["all_required_source_controls_pass"] is True,str(p)+"/review pass")
    verify({str(p/n):lock["files"][str(p/n)] for n in ("common.py","acquire.py","analyze.py","CASES.json","REFERENCES.json","PROTOCOL.json","ADOPTION.json")})
    complete=read(p/"COMPLETE-analysis.json")
    for key,name in (("results_sha256","analysis/RESULTS.json"),("interpretation_sha256","analysis/INTERPRETATION.json"),("runtime_sha256","RUNTIME-analysis.json")):
        require(sha(p/name)==complete[key],str(p)+"/"+key)
    require(complete["all_required_observational_controls_pass"] is True,str(p)+"/analysis controls")
    for stage in (("inputs","native","reference","analysis") if prefix else ("reference","analysis")):
        r=read(p/("RUNTIME-"+stage+".json")); g=read(p/("ROOT-GO-"+stage+".json"))
        require(r["all_pass"] and r["call_error"] is None and r["post_error"] is None,str(p)+"/runtime "+stage)
        require(g["authorized"] and g["source_freeze_sha256"]==sha(p/"FROZEN-BEFORE.json")==r["source_freeze_sha256"],str(p)+"/GO "+stage)
        if stage!="analysis":
            receipt=read(p/("RECEIPT-"+stage+".json")); require(receipt["all_pass"],str(p)+"/receipt "+stage); verify(receipt["files"])
    a=read(p/"ADOPTION.json"); verify(a["files"])
    return a
def manifest(p,c,rep,inp):
    plan=read(p/"plans/reference"/(c["name"]+".json"))["cases"][0]
    m=read(p/"renders/reference"/rep/c["name"]/"manifest.json")
    require(m["sample_rate"]==96000 and m["buffer_size"]==128 and m["warmup_cycles"]==0 and m["latency_compensation"] is False,c["name"]+rep+"/timing")
    require(m["plugin_name"]=="SausageFattener" and m["plugin_version"]=="1.4.1.0",c["name"]+rep+"/plugin")
    require(list(m["normalized_parameters"])==list(plan["parameters"]) and all(struct.pack("<f",m["normalized_parameters"][k])==struct.pack("<f",v) for k,v in plan["parameters"].items()),c["name"]+rep+"/initial")
    require(m["automation_events"]==plan["events"],c["name"]+rep+"/events")
    require(m["host"]=="JUCE 8.0.12" and [str(x["id"]) for x in m["actual_parameters"]]==["0","1","2"],c["name"]+rep+"/host parameter IDs")
    for k,v in plan["parameters"].items():
        hit=[x for x in m["actual_parameters"] if str(x["id"])==k]
        require(len(hit)==1 and struct.pack("<f",hit[0]["normalized"])==struct.pack("<f",v),c["name"]+rep+"/actual initial "+k)
    require(len(m["files"])==1,c["name"]+rep+"/files"); f=m["files"][0]
    require(f["file"]=="probe.wav" and f["frames"]==c["frames"] and f["latency_samples"]==0 and Path(f["input"]).resolve()==inp.resolve(),c["name"]+rep+"/input EOF latency")

def observation(p,prefix):
    adoption=receipts(p,prefix); cases=read(p/"CASES.json")["cases"]; r=read(p/"analysis/RESULTS.json"); read(p/"analysis/INTERPRETATION.json");refs=read(p/"REFERENCES.json")
    old=BASE/"color-terminal-path-study"; data={}; by={c["name"]:c for c in cases}
    for role in ("native","reference"):
        for c in cases:
            for rep in ("A","B"):
                home=p if prefix or role=="reference" else old
                path=home/"renders"/role/rep/c["name"]/"probe.wav"; data[role,c["name"],rep]=load(path,c["frames"])
                if role=="reference":
                    ihome=p if c.get("prefix_kind")=="silent" else old
                    manifest(p,c,rep,ihome/"inputs"/c["input_group"]/"probe.wav")
    out={"primary":[],"AB":[],"path":[],"prefix":[],"interaction":[],"construction":[],"cache":[],"activity":[],"input_word_contracts":[]}
    for role in ("native","reference"):
        for c in cases:
            for rep in ("A","B"):
                pin=adoption["cached_outputs"][role][c["name"]][rep] if prefix and c.get("cache_case_name") is not None else None
                if not prefix and c["name"]=="original_cache_control":pin=refs["original_native_cache" if role=="native" else "original_reference_cache"]
                if pin is not None:
                    verify({pin["path"]:pin["sha256"]});s=metric(data[role,c["name"],rep],load(pin["path"],c["frames"]))
                    require(s["word_exact"],str(p)+role+c["name"]+rep+"/complete cache");out["cache"].append({"role":role,"case":c["name"],"repeat":rep,"metric":s})
                if c["name"] in ("initial25_conditioned","descend100_to25_conditioned"):
                    for lo,hi in ((0,96000),(672000,864000)):
                        peaks=np.max(np.abs(data[role,c["name"],rep][lo:hi].reshape(-1,128,2)),axis=(1,2))
                        ok=bool(np.all(peaks>1e-5));require(ok,str(p)+role+c["name"]+rep+"/active output contract")
                        out["activity"].append({"role":role,"case":c["name"],"repeat":rep,"window":[lo,hi],"all_pass":ok,"minimum_block_peak_FS":float(np.min(peaks))})
    for c in cases:
        if c["name"] not in ("initial25_conditioned","initial25_silent_prefix"):continue
        home=p if c.get("prefix_kind")=="silent" else old;ip=home/"inputs"/c["input_group"]/"probe.wav";x=load(ip,c["frames"])
        original_input=refs["original_input"];verify({original_input["path"]:original_input["sha256"]});original_x=load(original_input["path"],624000)
        suffix=bool(np.array_equal(x[864000:].view(np.uint32),original_x.view(np.uint32)));require(suffix,c["name"]+"/input suffix")
        prefix_ok=True
        if c.get("prefix_kind")=="silent":prefix_ok=bool(np.all(x[:864000].view(np.uint32)==0));require(prefix_ok,c["name"]+"/positive zero prefix")
        out["input_word_contracts"].append({"case":c["name"],"complete_suffix_exact":suffix,"silent_positive_zero_exact_if_applicable":prefix_ok})
    for c in cases:
        for rep in ("A","B"):
            s=score(data["native",c["name"],rep],data["reference",c["name"],rep],c["fixed_analysis_intervals"])
            e=next(x for x in r["primary_native_reference"] if x["case"]==c["name"] and x["repeat"]==rep)
            samescore(s,e["scores"],c["name"]+rep+"/primary");out["primary"].append({"case":c["name"],"repeat":rep,"scores":s})
        for role in ("native","reference"):
            s=score(data[role,c["name"],"A"],data[role,c["name"],"B"],c["fixed_analysis_intervals"])
            require(s["full"]["stereo"]["word_exact"],c["name"]+role+"/AB");out["AB"].append({"case":c["name"],"role":role,"scores":s})
    pairs=[("active","initial25_conditioned","descend100_to25_conditioned")]
    if prefix:pairs.append(("silent","initial25_silent_prefix","descend100_to25_silent_prefix"))
    paths=r["same_prefix_Color_path_contrasts"] if prefix else r["conditioned_cross_path"]
    for kind,initial,desc in pairs:
        for role in ("native","reference"):
            for rep in ("A","B"):
                s=score(data[role,desc,rep],data[role,initial,rep],by[initial]["fixed_analysis_intervals"])
                e=next(x for x in paths if x["role"]==role and x["repeat"]==rep and (not prefix or x["prefix_kind"]==kind))
                samescore(s,e["scores"],kind+role+rep+"/path");out["path"].append({"prefix":kind,"role":role,"repeat":rep,"scores":s})
    if prefix:
        for role in ("native","reference"):
            for rep in ("A","B"):
                for active,silent in zip(pairs[0][1:],pairs[1][1:]):
                    s=score(data[role,active,rep],data[role,silent,rep],by[active]["fixed_analysis_intervals"])
                    e=next(x for x in r["same_Color_path_prefix_audio_contrasts"] if x["role"]==role and x["repeat"]==rep and x["active_case"]==active)
                    samescore(s,e["scores"],active+role+rep+"/prefix");out["prefix"].append({"active":active,"role":role,"repeat":rep,"scores":s})
                da=data[role,pairs[0][2],rep].astype(np.float64)-data[role,pairs[0][1],rep].astype(np.float64)
                ds=data[role,pairs[1][2],rep].astype(np.float64)-data[role,pairs[1][1],rep].astype(np.float64)
                s=score(da,ds,by[pairs[0][1]]["fixed_analysis_intervals"])
                e=next(x for x in r["prefix_audio_by_Color_path_interactions_Float64_diagnostic"] if x["role"]==role and x["repeat"]==rep)
                samescore(s,e["scores"],role+rep+"/derived interaction");out["interaction"].append({"role":role,"repeat":rep,"scores":s})
    else:
        for e in r["construction_suffix_control_correspondence"]:
            role,rep,name=e["role"],e["repeat"],e["conditioned_case"]
            a=data[role,name,rep][864000:1488000]; b=data[role,"original_cache_control",rep]
            g=group(a,b);samegroup(g,e["full_corresponding_suffix"],name+role+rep+"/construction")
            windows={}
            for k,(lo,hi) in by["original_cache_control"]["fixed_analysis_intervals"].items():
                windows[k]=group(a[lo:hi],b[lo:hi],lo)
                samegroup(windows[k],e["original_control_declared_windows"][k]["scores"],name+role+rep+"/construction "+k)
            out["construction"].append({"case":name,"role":role,"repeat":rep,"full":g,"windows":windows})
    require(r["prior_exact_isolation_gate_remains_FAILED"] is True,str(p)+"/old failed gate")
    return out

def screen(p):
    freeze=read(p/"SOURCE-FROZEN.json"); base=read(p/"BASELINE-PARITY.json"); result=read(p/"SCREEN-RESULTS.json"); failure=read(p/"candidate-FAILURE.json")
    verify(freeze["files"]);verify(freeze["external_source_files"])
    require(sha(p/"SOURCE-FROZEN.json")==base["source_freeze_sha256"]==result["source_freeze_sha256"],str(p)+"/freeze")
    commands=read(p/"BUILD-COMMANDS.json")["commands"]
    candidate=next(k for k in commands if k!="baseline")
    for model in ("baseline",candidate):
        receipt=read(p/("COMPILE-"+model+".json"));stage="build-baseline" if model=="baseline" else "build-candidate"
        require(receipt["returncode"]==0 and receipt["source_freeze_sha256"]==sha(p/"SOURCE-FROZEN.json"),str(p)+"/compile status "+model)
        require(receipt["command"]==commands[model] and receipt["root_GO_sha256"]==sha(p/("ROOT-GO-"+stage+".json")),str(p)+"/compile command GO "+model)
        verify({str(p/"models"/model/"model.cpp"):receipt["model_sha256"],str(p/"models"/model/"bridge.cpp"):receipt["bridge_sha256"],receipt["library"]:receipt["library_sha256"],receipt["log"]:receipt["log_sha256"]})
        require((base if model=="baseline" else result)["compile_receipt_sha256"]==sha(p/("COMPILE-"+model+".json")),str(p)+"/result compile "+model)
    require(result["baseline_parity_sha256"]==sha(p/"BASELINE-PARITY.json"),str(p)+"/result baseline link")
    rows=read(p/"RECORDS.json")["records"];verify(read(p/"DATA-PINS.json")["files"]);verify(base["outputs"]);verify(result["outputs"])
    require(len(rows)==base["records"]==result["records"]==6,str(p)+"/count")
    require(base["all_six_full_words_exact_H2_cache"] and not result["all_fixed_screen_gates_pass"] and not result["promotion_authorized"],str(p)+"/statuses")
    require(failure["completed_rows"]==result["rows"] and failure["completed_output_files"]==result["outputs"] and "Screen failure ends" in failure["error"],str(p)+"/failure retained")
    for stage in ("build-baseline","baseline","build-candidate","candidate"):
        a=read(p/("STAGE-AUDIT-"+stage+".json"));g=read(p/("ROOT-GO-"+stage+".json"))
        require(a["final_source_runtime_audit_passed"] and a["final_audit_error"] is None,str(p)+"/post audit "+stage)
        require(a["source_freeze_sha256"]==g["source_freeze_sha256"]==sha(p/"SOURCE-FROZEN.json"),str(p)+"/stage freeze "+stage)
    out=[]
    for item in rows:
        r=item["record"];key=r["key"];n=r["frames"];br=next(x for x in base["rows"] if x["key"]==key);cr=next(x for x in result["rows"] if x["key"]==key)
        b=load(br["output"],n);c=load(cr["output"],n);ref=load(r["reference"],n);cache=load(item["accepted_H2_cache"]["path"],n)
        parity=metric(b,cache);require(parity["word_exact"],key+"/baseline parity")
        windows={"prefix":[0,r["prefix"]],"first100ms":[r["prefix"],r["prefix"]+9600],"post100ms":[r["prefix"]+9600,n]};row={"key":key,"baseline_cache":parity}
        for name,x,e,er in (("baseline",b,cr["before"],br),("candidate",c,cr["after"],cr)):
            s=score(x,ref,windows);row[name]=s;same(s["full"]["stereo"],e["all"],key+name+"/full")
            for k in (0,1):same(s["full"]["per_channel"][k],e["per_channel"][k],key+name+"/channel"+str(k))
            for w in windows:same(s["windows"][w]["stereo"],e["windows"][w],key+name+"/"+w)
            require(hashlib.sha256(x.tobytes()).hexdigest()==er["raw_audio_sha256"],key+name+"/raw hash")
        a=row["baseline"]["full"]["stereo"];b=row["candidate"]["full"]["stereo"]
        numeric=lambda m:m["peak_FS"]<=1e-6 and (m["rms_FS"]==0 or m["reference_rms_FS"]>0 and m["rms_FS"]/m["reference_rms_FS"]<=1e-5)
        gates={"no_strict_full_peak_regression":b["peak_FS"]<=a["peak_FS"],"no_strict_full_RMS_regression":b["rms_FS"]<=a["rms_FS"],"no_old_exact_loss":not a["word_exact"] or b["word_exact"],"no_old_numeric_pass_loss":not numeric(a) or numeric(b),"no_old_peak_pass_loss":a["peak_FS"]>1e-6 or b["peak_FS"]<=1e-6}
        if item["C25_target"]:gates.update(C25_full_peak_at_least_one_percent_improved=b["peak_FS"]<=.99*a["peak_FS"],C25_full_RMS_at_least_one_percent_improved=b["rms_FS"]<=.99*a["rms_FS"])
        require(gates==cr["gates"],key+"/independent gates");row["gates"]=gates;out.append(row)
    require(any(not all(r["gates"].values()) for r in out),str(p)+"/aggregate failed screen")
    return out

def main():
    global np,wav
    if sys.flags.optimize:raise RuntimeError("Audit requires assertions")
    pin=read(OUT/"AUDIT-v2-SOURCE-PIN.json")
    if sha(OUT/"audit-v2.py")!=pin["audit_source_sha256"] or sha(OUT/"PLAN-v2.json")!=pin["plan_sha256"]:raise RuntimeError("Own source pin changed")
    runtimepin=read(OUT/"PLAN-v2.json")["python_runtime"];verify({runtimepin["path"]:runtimepin["sha256"]});runtime=read(runtimepin["path"])
    identity={"executable":str(Path(sys.executable).resolve()),"version":sys.version,"machine":platform.machine(),"pointer_bits":struct.calcsize("P")*8,
        "numpy_version":importlib.metadata.version("numpy"),"scipy_version":importlib.metadata.version("scipy")}
    if identity!=runtime["identity"]:raise RuntimeError("Audit Python/package identity mismatch")
    verify(runtime["files"])
    for folder,expected in runtime["package_file_sets"].items():
        require(sorted(str(p.resolve()) for p in Path(folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix!=".pyc")==expected,"runtime package set "+folder)
    import numpy as numpy
    from scipy.io import wavfile
    np,wav=numpy,wavfile
    p=argparse.ArgumentParser();p.add_argument("stage",choices=("screens",));stage=p.parse_args().stage
    assert not (OUT/("RESULTS-v2-"+stage+".json")).exists()
    if stage=="screens":result={n:screen(BASE/n) for n in ("color-raw-six-current","color-raw-six-double-normalization")}
    else:result=observation(BASE/("color-terminal-prefix-audio" if stage=="prefix" else "color-terminal-path-observation"),stage=="prefix")
    for path,h in {**FILES,**META}.items():require(sha(path)==h,"post "+path)
    require(sha(OUT/"audit-v2.py")==pin["audit_source_sha256"],"post own source")
    for folder,expected in runtime["package_file_sets"].items():
        require(sorted(str(p.resolve()) for p in Path(folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix!=".pyc")==expected,"post runtime package set "+folder)
    save(OUT/("RESULTS-v2-"+stage+".json"),{"all_pass":not ISSUES,"issues":ISSUES,"stage":stage,"audit_source_pin_sha256":sha(OUT/"AUDIT-v2-SOURCE-PIN.json"),"source_metadata_snapshot":META,"verified_file_pins":FILES,"results":result,"runtime":identity,"independent_known_data_not_blind_validation":True,"complete_stereo_perchannel_windows_and_tails_retained":True,"no_producer_code_models_plugins_or_DSP_loaded":True})
    print(json.dumps({"stage":stage,"all_pass":not ISSUES,"issues":ISSUES,"files":len(FILES),"metadata":len(META)}),flush=True)

if __name__=="__main__":main()
