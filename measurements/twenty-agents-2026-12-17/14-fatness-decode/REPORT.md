# Direct normalized Fatness decode: rejected

One frozen candidate replaces only the final Fatness decode with finite/clamped `getNormalised(1)`. The existing makeup/threshold equations, expression types, control timing, coefficients, audio and ranges are unchanged. No wholesale research H2 substitution or Gain changes were used.

Actual strict native compilation and complete raw stereo evaluation finished on all 141 known records. All 114 H0 outputs reproduce the current-main H1 goldens byte for byte. All outputs are finite. RMS improves on 7 records and regresses on 23; peak regresses on 1. Both models pass 49/141 complete records at 1e-6 FS. This fails the frozen every-record peak/RMS nonregression gate. No promotion or audible-similarity claim follows. These retained measurements are selection data, not independent validation.

111/141 candidate outputs are byte identical to H0; largest full candidate/H0 sample difference is 2.7716159820556641e-05 FS.

The reference inputs retain their public normalized requests and histories. Reference internal normalization is unknown. Our unchanged desktop bridge rounds JSON requests to float32, computes float FMA percent `100*n`, then SDK `set` divides by 100 in float. Consequently `getNormalised` means the stored normalized value, which can differ from the original host float: host .089000001549720764 stores .089000009000301361. Candidate decoding removes only the final SDK float percent reconstruction and double `*.01`. It does not remove incoming SDK normalization.

The exact native target ledger spans all 18 distinct float Fatness requests from initial controls and automation. Decoded double F changes at 15; maximum change is 2.8610229518832853e-8. Makeup target is unchanged at all 18; rounded threshold changes at 4. The table below lists those 4; TARGETS.csv retains every request, incoming percent, stored normalized value, old/new F, makeup, threshold and exact decimal differences. No target ledger is used as a correction table.

| Host float | Old F | New F | Old threshold | New threshold | Delta threshold |
|---|---|---|---|---|---|
| 0.45699998736381531 | 0.45699996948242189 | 0.45699995756149292 | 0.16714756190776825 | 0.16714757680892944 | 1.4901161193847656e-08 |
| 0.73100000619888306 | 0.73099998474121097 | 0.73100000619888306 | 0.057187356054782867 | 0.057187352329492569 | -3.7252902984619141e-09 |
| 0.7929999828338623 | 0.79299995422363279 | 0.7929999828338623 | 0.044864214956760406 | 0.044864211231470108 | -3.7252902984619141e-09 |
| 0.88300001621246338 | 0.88300003051757814 | 0.88300001621246338 | 0.031542778015136719 | 0.031542781740427017 | 3.7252902984619141e-09 |

Every regression is listed below; RESULTS.json retains all 141 full stereo peak/RMS scores, pass/exact flags, raw hashes and nonregression verdicts. No primary normalization, fitting, alignment or trimming was used.

| Index / record | H0 RMS FS | H1 RMS FS | H0 peak FS | H1 peak FS | Pass H0/H1 |
|---|---:|---:|---:|---:|---|
| 17: v7/v7ref84/0876 | 6.7013726982137299e-06 | 6.7119226121530982e-06 | 6.0681253671646118e-05 | 6.0681253671646118e-05 | False/False |
| 18: v7/v7ref84/0877 | 5.0051360258872673e-06 | 5.0166703093325912e-06 | 0.00038069486618041992 | 0.00038069486618041992 | False/False |
| 19: v7/v7ref84/0878 | 6.3674247407182066e-06 | 6.3764512675369217e-06 | 4.1186809539794922e-05 | 4.1186809539794922e-05 | False/False |
| 21: v7/v7ref84/0880 | 0.00017935374279854567 | 0.00017935394689175296 | 0.0024008750915527344 | 0.0024008750915527344 | False/False |
| 22: v7/v7ref84/0881 | 0.0041207054407919564 | 0.0041207058464214838 | 0.039278978481888771 | 0.039278978481888771 | False/False |
| 23: v7/v7ref84/0882 | 0.0026906028511135245 | 0.0026906029111549265 | 0.035592123866081238 | 0.035592123866081238 | False/False |
| 24: v7/v7ref84/0883 | 5.0068329303557486e-06 | 5.0164342396289823e-06 | 0.00038069486618041992 | 0.00038069486618041992 | False/False |
| 26: v7/v7ref84/0885 | 5.0037917123957743e-06 | 5.0159217910836425e-06 | 0.00038069486618041992 | 0.00038069486618041992 | False/False |
| 45: v7/v7ref84/0907 | 6.5907125439531337e-06 | 6.6029114122540186e-06 | 7.9214572906494141e-05 | 7.9214572906494141e-05 | False/False |
| 46: v7/v7ref84/0908 | 3.5727892518909228e-06 | 3.5890750856011149e-06 | 7.6174736022949219e-05 | 7.6174736022949219e-05 | False/False |
| 47: v7/v7ref84/0909 | 6.5579606324334946e-06 | 6.565924802554943e-06 | 0.00011149048805236816 | 0.00011149048805236816 | False/False |
| 49: v7/v7ref84/0911 | 0.00035434400371358617 | 0.00035434422764249359 | 0.0036564767360687256 | 0.0036564767360687256 | False/False |
| 50: v7/v7ref84/0912 | 0.0023814640766887181 | 0.0023814633785801628 | 0.027549266815185547 | 0.027552247047424316 | False/False |
| 52: v7/v7ref84/0914 | 3.5657790375536863e-06 | 3.5827119077725153e-06 | 7.6174736022949219e-05 | 7.6174736022949219e-05 | False/False |
| 53: v7/v7ref84/0915 | 0.0022194573199010061 | 0.0022194591841493963 | 0.026277542114257812 | 0.026277542114257812 | False/False |
| 54: v7/v7ref84/0916 | 3.571139464654668e-06 | 3.5882921623798225e-06 | 7.6174736022949219e-05 | 7.6174736022949219e-05 | False/False |
| 73: v7/v7ref84/0938 | 1.2622265317884274e-05 | 1.2624286728754327e-05 | 0.00014221668243408203 | 0.00014221668243408203 | False/False |
| 75: v7/v7ref84/0940 | 3.8440838072981176e-05 | 3.844481055763223e-05 | 0.0013960450887680054 | 0.0013960450887680054 | False/False |
| 77: v7/v7ref84/0942 | 0.00059726989749850595 | 0.00059727132410923936 | 0.010347127914428711 | 0.010347127914428711 | False/False |
| 78: v7/v7ref84/0943 | 0.020000571115743247 | 0.02000057207463133 | 0.19447031617164612 | 0.19447031617164612 | False/False |
| 79: v7/v7ref84/0944 | 0.023486724196957111 | 0.023486724322626992 | 0.20719856023788452 | 0.20719856023788452 | False/False |
| 81: v7/v7ref84/0946 | 0.019966884278932083 | 0.019966885469842054 | 0.19515019655227661 | 0.19515019655227661 | False/False |
| 82: v7/v7ref84/0947 | 0.00016569867196910266 | 0.00016569880791864961 | 0.0024227499961853027 | 0.0024227499961853027 | False/False |
| 83: v7/v7ref84/0948 | 0.021016532355301279 | 0.02101653483187035 | 0.20731866359710693 | 0.20731866359710693 | False/False |

`H0.cpp`, `H1.cpp`, and `H1.patch` preserve the exact sources and patch. `PROTOCOL.json`, `RECORDS.json`, and `FROZEN-BEFORE.json` were frozen before compilation/audio; `BUILD.json` contains actual compiler commands and library hashes. `audio/H0` and `audio/H1` contain all 282 lossless complete float32 stereo arrays; `ARRAY-INDEX.json` maps each to RECORDS and hashes it. `run.py` reproduces one trial in a fresh owned folder using the shared runner. The runner verifies frozen hashes after all renders.

The first execution was interrupted by an overly short command timeout during pre-build hashing, before a freeze or audio existed. Its copied build skeleton is retained in `initial-interrupted-build`. The identical candidate then completed once. `run2.log` is the sole changed frozen path: initially empty when the pre-build inventory was taken, it received the final summary after the runner completed its post-render hash check. FINAL-FREEZE-AUDIT.json reports this explicitly; all frozen source, protocol, input, reference and golden hashes remain intact.

`targets.py` performs a supplemental native SDK/formula ledger after audio results were known; TARGETS-FROZEN-BEFORE.json freezes its source and exact compile command before target outputs. It neither modifies the tested candidate nor rerenders audio. Prior Gain mapping/FMA/inverse and v9 Gain audit work plus the current reference matching policy were reviewed; their range correction and normalization assumptions are distinct from this final Fatness decode test. No product, Git, device, installation or shared-source state was changed.
