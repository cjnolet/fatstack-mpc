"""Root-gated descriptive real-biquad family diagnostic; no work on import."""
from pathlib import Path
import csv
import hashlib
import importlib.metadata
import json
import math
import platform
import struct
import subprocess
import sys

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
RATES = (44100, 48000, 96000)
HISTORIES = ("immediate", "silent-first")
COLORS = (0., .125, .25, .5, .75, 1.)
LEVELS = ("full", "half")
HEADER = ["role","rate","history","level","color","period","channel","frequency_hz",
          "real","imag","magnitude_db","phase_degrees","defined"]

def read(path): return json.loads(Path(path).read_text())
def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""): h.update(b)
    return h.hexdigest()
def dump(path, value):
    with Path(path).open("x") as f: f.write(json.dumps(value, indent=2, allow_nan=False) + "\n")
def verify(files):
    for path, expected in files.items(): assert sha(path) == expected, path
def pincheck(pin):
    assert sha(pin["path"]) == pin["sha256"], pin["path"]
    return pin["path"]

def authorize():
    if sys.flags.optimize: raise RuntimeError("Python -O/-OO is forbidden")
    lock = read(OUT/"SOURCE-LOCK.json"); verify(lock["files"])
    frozen = read(OUT/"FROZEN-BEFORE.json"); go = read(OUT/"ROOT-GO-analysis.json")
    for key,name in (("source_lock_sha256","SOURCE-LOCK.json"),("protocol_sha256","PROTOCOL.json"),
                     ("head_binding_sha256","HEAD-BINDING.json")):
        assert frozen[key] == sha(OUT/name) and go[key] == sha(OUT/name)
    assert go["stage"] == "analysis" and go["authorized"] is True
    assert go["source_freeze_sha256"] == sha(OUT/"FROZEN-BEFORE.json")
    review = frozen["independent_source_review"]; pincheck(review)
    reviewed = read(review["path"])
    assert reviewed["all_required_source_controls_pass"] is True
    assert reviewed["source_lock_sha256"] == sha(OUT/"SOURCE-LOCK.json")
    for name in ("analysis","RUNTIME-BEFORE.json","RUNTIME.json","FAILURE.json","COMPLETE.json"):
        assert not (OUT/name).exists(), "No automatic retry: " + name
    return read(OUT/"REFERENCES.json")

def environment(refs):
    verify(read(OUT/"SOURCE-LOCK.json")["files"])
    head = read(OUT/"HEAD-BINDING.json")
    assert head["canonical_head"] and head["canonical_raw_sha256"] == refs["canonical_raw_sha256"]
    actual = subprocess.check_output(["/usr/bin/git","-C",head["canonical"],"rev-parse","HEAD"],text=True).strip()
    assert actual == head["canonical_head"]
    verify(head["canonical_files"])
    for path,mode in head["canonical_modes"].items(): assert Path(path).stat().st_mode == mode
    verify(refs["metadata_files"])
    for key in ("transfer","stationarity_table","common_level_table"): pincheck(refs[key])
    runtime = read(pincheck(refs["python_runtime"])); verify(runtime["files"])
    identity = dict(executable=str(Path(sys.executable).resolve()), version=sys.version,
        machine=platform.machine(), pointer_bits=struct.calcsize("P")*8,
        numpy_version=importlib.metadata.version("numpy"), scipy_version=importlib.metadata.version("scipy"))
    assert identity == runtime["identity"]
    for folder,expected in runtime["package_file_sets"].items():
        actual_files = sorted(str(p.resolve()) for p in Path(folder).rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
        assert actual_files == expected
    prior = read(pincheck(refs["prior_completion"]))
    assert prior["acquisition_analysis_and_runtime_complete"] is True
    assert prior["all84_fresh_baseline_fullcache_words_and_scores_exact"] is True
    return {"canonical_head":actual,"runtime":identity,"runtime_manifest_sha256":refs["python_runtime"]["sha256"],
            "input_hashes":{k:refs[k]["sha256"] for k in ("transfer","stationarity_table","common_level_table")}}

def curves(refs):
    """Only called after GO/runtime checks; never reads PCM or producer code."""
    frequencies = read(pincheck(refs["frequencies"]))["frequencies_hz"]
    assert len(frequencies) == len(set(frequencies)) == 96
    result = {}; reference_rows = 0
    with Path(pincheck(refs["transfer"])).open(newline="") as f:
        reader = csv.DictReader(f); assert reader.fieldnames == HEADER
        for row in reader:
            if row["role"] != "reference": continue
            rate, history, color = int(row["rate"]), row["history"], float(row["color"])
            period, level, channel = int(row["period"]), row["level"], int(row["channel"])
            assert rate in RATES and history in HISTORIES and color in COLORS
            assert period in (0,1) and level in LEVELS and channel in (0,1)
            frequency = float(row["frequency_hz"]); assert frequency in frequencies and 0 < frequency < rate/2
            assert row["defined"].lower() in ("true","false","1","0")
            defined = row["defined"].lower() in ("true","1")
            real = float(row["real"]) if row["real"] else None
            imag = float(row["imag"]) if row["imag"] else None
            finite = real is not None and imag is not None and math.isfinite(real) and math.isfinite(imag)
            item = dict(frequency_hz=frequency, source_defined=defined, finite=finite,
                real=real if finite else None, imag=imag if finite else None,
                original_real_token=row["real"], original_imag_token=row["imag"])
            bucket = result.setdefault((rate,history,color,period,level,channel), {})
            assert frequency not in bucket
            bucket[frequency] = item; reference_rows += 1
    expected = {(r,h,c,p,l,k) for r in RATES for h in HISTORIES for c in COLORS
                for p in (0,1) for l in LEVELS for k in (0,1)}
    assert reference_rows == 27648 and set(result) == expected and len(result) == 288
    ordered = {}
    for key,items in result.items():
        assert set(items) == set(frequencies) and len(items) == 96
        ordered[key] = [items[f] for f in frequencies]
    return ordered

def finite_float(value): return float(value) if math.isfinite(float(value)) else None
def finite_complex(value):
    return value is not None and math.isfinite(value.real) and math.isfinite(value.imag)
def complex_magnitude(value):
    try:return abs(value)
    except OverflowError:return math.inf
def complex_component(value, name):
    return None if value is None else finite_float(getattr(value,name))
def undefined_token(value):
    return None if value is None or finite_complex(value) else str(value)

def evaluate(np, coefficients, measured, rate):
    f = np.asarray([r["frequency_hz"] for r in measured],dtype=np.float64)
    z = np.exp(-1j*2*np.pi*f/rate)
    b0,b1,b2,a1,a2 = coefficients
    numerator = b0+b1*z+b2*z*z; denominator = 1+a1*z+a2*z*z
    rows=[]; absolute=[]; db_errors=[]; phase_errors=[]; algebraic=[]
    for i,row in enumerate(measured):
        out=dict(row); n,d=complex(numerator[i]),complex(denominator[i])
        prediction_defined = d != 0 and finite_complex(n) and finite_complex(d)
        prediction = None
        if prediction_defined:
            try: prediction=n/d
            except (ZeroDivisionError,OverflowError): prediction_defined=False
        prediction_defined = prediction_defined and finite_complex(prediction)
        measured_defined = row["source_defined"] and row["finite"]
        error = algebraic_error = ratio = None
        if measured_defined and finite_complex(n) and finite_complex(d):
            observed=complex(row["real"],row["imag"])
            algebraic_error=n-observed*d
            algebraic.append(complex_magnitude(algebraic_error))
            if prediction_defined:
                error=prediction-observed; absolute.append(complex_magnitude(error))
                if observed != 0 and prediction != 0:
                    try:ratio=prediction/observed
                    except (ZeroDivisionError,OverflowError):ratio=None
        ratio_magnitude = complex_magnitude(ratio) if finite_complex(ratio) else None
        relative_defined = ratio_magnitude is not None and math.isfinite(ratio_magnitude) and ratio_magnitude>0
        magnitude_error = 20*math.log10(ratio_magnitude) if relative_defined else None
        phase_error = math.degrees(math.atan2(ratio.imag,ratio.real)) if relative_defined else None
        if relative_defined: db_errors.append(magnitude_error);phase_errors.append(phase_error)
        out.update(prediction_defined=bool(prediction_defined),
            predicted_real=complex_component(prediction,"real"), predicted_imag=complex_component(prediction,"imag"),
            prediction_nonfinite_token=undefined_token(prediction),
            denominator_real=finite_float(d.real),denominator_imag=finite_float(d.imag),
            transfer_error_defined=finite_complex(error),
            transfer_error_real=complex_component(error,"real"),transfer_error_imag=complex_component(error,"imag"),
            transfer_error_nonfinite_token=undefined_token(error),
            algebraic_error_defined=finite_complex(algebraic_error),
            algebraic_error_real=complex_component(algebraic_error,"real"),algebraic_error_imag=complex_component(algebraic_error,"imag"),
            algebraic_error_nonfinite_token=undefined_token(algebraic_error),
            relative_error_defined=bool(relative_defined), magnitude_error_db=magnitude_error, circular_phase_error_degrees=phase_error)
        rows.append(out)
    def summary(values):
        if len(values)!=96 or not all(math.isfinite(x) for x in values): return {"all96_defined":False,"summary_defined":False,"peak_abs":None,"RMS":None}
        a=np.asarray(values,dtype=np.float64)
        peak=finite_float(np.max(np.abs(a)));rms=finite_float(np.sqrt(np.mean(a*a)))
        return {"all96_defined":True,"summary_defined":peak is not None and rms is not None,"peak_abs":peak,"RMS":rms}
    return {"all96_rows":rows,"complex_transfer_error":summary(absolute),
            "complex_equation_error":summary(algebraic),"magnitude_db_error":summary(db_errors),
            "circular_phase_degrees_error":summary(phase_errors),"no_undefined_bin_dropped":True}

def fit_group(np, data, rate, history, color):
    measured=data[rate,history,color,0,"full",0]
    group={"rate":rate,"history":history,"color":color,"training":{"period":0,"level":"full","channel":0},
           "C0_ideal_self_ratio_structurally_nonunique":color==0,"curves":[]}
    valid=all(r["source_defined"] and r["finite"] for r in measured)
    if not valid:
        group.update(status="FIT_NOT_ATTEMPTED_TRAINING_UNDEFINED", reason="All96 training bins required; no subset or imputation.")
        for p in (0,1):
            for l in LEVELS:
                for k in (0,1):group["curves"].append({"period":p,"level":l,"channel":k,"all96_measured_rows":data[rate,history,color,p,l,k]})
        return group
    f=np.asarray([r["frequency_hz"] for r in measured],dtype=np.float64)
    H=np.asarray([complex(r["real"],r["imag"]) for r in measured],dtype=np.complex128)
    z=np.exp(-1j*2*np.pi*f/rate)
    complex_A=np.column_stack((np.ones(96),z,z*z,-H*z,-H*z*z))
    A=np.concatenate((complex_A.real,complex_A.imag),axis=0)
    rhs=np.concatenate((H.real,H.imag))
    c,residuals,rank,singular=np.linalg.lstsq(A,rhs,rcond=None)
    assert A.shape==(192,5) and np.isfinite(c).all() and np.isfinite(singular).all()
    U,svd_s,Vh=np.linalg.svd(A,full_matrices=False)  # Description/nullspace only; not an alternate fit.
    algebraic=A@c-rhs; poles=np.roots(np.asarray([1.,c[3],c[4]],dtype=np.float64))
    radius=float(np.max(np.abs(poles)))
    condition=float(singular[0]/singular[-1]) if singular[-1] else math.inf
    margins={"1+a1+a2":float(1+c[3]+c[4]),"1-a1+a2":float(1-c[3]+c[4]),
             "1-a2":float(1-c[4]),"1+a2":float(1+c[4])}
    group.update(status="DESCRIPTIVE_UNCONSTRAINED_REAL_LS_REPRESENTATIVE", representative=dict(
        order=["b0","b1","b2","a1","a2"],binary64_values=c.tolist(),binary64_hex=[float(v).hex() for v in c],
        no_rounding_projection_coupling_or_product_export=True),
        identifiability=dict(rank=int(rank),nullity=5-int(rank),singular_values=singular.tolist(),
            default_cutoff=float(np.finfo(np.float64).eps*max(A.shape)*singular[0]),
            condition_number=finite_float(condition),condition_is_infinite=not math.isfinite(condition),
            minimum_norm_representative_nonunique=int(rank)<5,
            descriptive_SVD_singular_values=svd_s.tolist(),right_singular_vectors=Vh.tolist(),
            numerical_nullspace_right_vectors=Vh[int(rank):].tolist(),
            C0_note="Ideal unity self-ratio has common-factor freedom. Actual numeric rank is reported unchanged; no rank/coupling is imposed."),
        training_equation_error=dict(all192_rows=algebraic.tolist(),L2_norm=float(np.linalg.norm(algebraic)),
            RMS=float(np.sqrt(np.mean(algebraic*algebraic))),lstsq_returned_residuals=residuals.tolist()),
        representative_stability=dict(poles=[{"real":float(v.real),"imag":float(v.imag)} for v in poles],
            maximum_pole_radius=radius,unit_circle_margin=1-radius,strictly_inside_unit_circle=radius<1,
            real_Jury_margins=margins,strict_Jury_pass=all(v>0 for v in margins.values()),
            not_a_statement_about_all_nonunique_solutions=True))
    for period in (0,1):
        for level in LEVELS:
            for channel in (0,1):
                group["curves"].append({"period":period,"level":level,"channel":channel,
                    "diagnostics":evaluate(np,c,data[rate,history,color,period,level,channel],rate)})
    assert len(group["curves"])==8
    return group

def main():
    refs=authorize(); before=environment(refs); partial=[]; error=None
    dump(OUT/"RUNTIME-BEFORE.json",before)
    try:
        import numpy as np
        data=curves(refs); (OUT/"analysis").mkdir()
        for rate in RATES:
            for history in HISTORIES:
                for color in COLORS:
                    partial.append(fit_group(np,data,rate,history,color))
        v14=read(pincheck(refs["original_v14_analysis"]));v22=read(pincheck(refs["v22_analysis"]))
        assert "failed_stationarity_bin_tests" in v14 and "failed_stationarity_bin_tests" in v22
        dump(OUT/"analysis/RESULTS.json",dict(groups=partial,group_count=36,curves_per_group=8,all96_bins_retained=True,
            original_V14_failure_lists={k:v for k,v in v14.items() if k.startswith("failed_")},
            completed_V22_failure_lists={k:v for k,v in v22.items() if k.startswith("failed_")},
            no_previous_failure_reclassified=True,known_data_class_diagnostic_not_private_coefficients_or_product_table=True,
            no_raw_score_waveform_gain_delay_or_alignment_change=True,no_model_acceptance_threshold=True))
    except BaseException as exc:
        error=repr(exc);dump(OUT/"FAILURE.json",dict(error=error,partial_groups=partial,no_retry_subset_or_alternate_fit=True))
        raise
    finally:
        after=None;post_error=None
        try:after=environment(refs);assert before==after
        except BaseException as exc:post_error=repr(exc)
        dump(OUT/"RUNTIME.json",dict(before=before,after=after,call_error=error,post_error=post_error,all_pass=error is None and post_error is None))
        assert post_error is None,"Post-analysis source/HEAD/runtime/input check failed"
    dump(OUT/"COMPLETE.json",dict(all_source_runtime_and_data_controls_pass=True,
        source_lock_sha256=sha(OUT/"SOURCE-LOCK.json"),source_freeze_sha256=sha(OUT/"FROZEN-BEFORE.json"),
        Root_GO_sha256=sha(OUT/"ROOT-GO-analysis.json"),results_sha256=sha(OUT/"analysis/RESULTS.json"),
        runtime_sha256=sha(OUT/"RUNTIME.json"),no_private_implementation_or_product_acceptance_claim=True))

if __name__=="__main__":main()
