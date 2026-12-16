from pathlib import Path
import hashlib,json,sys,platform
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
STUDY=HERE.parent/'color-transient-feedthrough'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
raw=STUDY/'analysis/RESULTS.json';complete=STUDY/'analysis/ANALYSIS-COMPLETE.json'
assert sha(raw)=='ee33827bc973dd58f79db2c5e365f1a89b5edfc26ab47b4f047fc399a385fcff'
original=sha(complete)
freeze=json.loads((STUDY/'FROZEN-BEFORE.json').read_text())
for name in ('prepare.py','plots.py'):
 f=STUDY/name;assert sha(f)==freeze['files'][str(f)]
# Keep the SDK NumPy/SciPy modules, adding only missing plotting packages last.
import numpy
sys.path.append('/private/tmp/fatstack-v17-plot-deps')
sys.path.insert(0,str(STUDY))
import matplotlib,plots
folder=HERE/'figures';folder.mkdir(exist_ok=False)
figures=plots.render(json.loads(raw.read_text())['curves'],folder)
assert sha(raw)=='ee33827bc973dd58f79db2c5e365f1a89b5edfc26ab47b4f047fc399a385fcff' and sha(complete)==original
receipt=dict(raw_results_sha256=sha(raw),original_analysis_complete_sha256=original,
 original_missing_matplotlib_failure_preserved=True,plots_source_sha256=sha(STUDY/'plots.py'),
 helper_source_sha256=sha(__file__),python=platform.python_version(),matplotlib=matplotlib.__version__,numpy=numpy.__version__,
 missing_plot_dependencies_installed_under='/private/tmp/fatstack-v17-plot-deps',
 SDK_environment_and_numerical_results_unchanged=True,no_render_fit_alignment_or_model_change=True,figures=figures)
with (HERE/'PLOTS-COMPLETE.json').open('x') as o:json.dump(receipt,o,indent=2);o.write('\n')
print(json.dumps(dict(figures=len(figures),receipt_sha256=sha(HERE/'PLOTS-COMPLETE.json'))))
