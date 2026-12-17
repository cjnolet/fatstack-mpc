# Rejected: float design of interpolated off-anchor HP filters

One frozen candidate changes only the arithmetic precision of the existing RBJ highpass coefficient design outside the existing 44.1/48/96 kHz anchor windows. Physical parameters continue to use the current double interpolation. The candidate casts rate, frequency and Q to float and computes angular frequency, native float sin/cos, alpha, normalization and coefficients in float. HP audio/state realization, calibration, Color, dynamics, idle gates and all anchor branches retain current behavior. No parameters were fitted.

This is distinct from the earlier nominal 20/30Hz Q2/3 hypothesis, measured-96kHz bilinear warp and off-anchor scalar law. It uses the current interpolated frequencies and Q values. All records are known reused selection/regression data, not independent validation.

Actual result: 175/175 finite; all 159 shared current-main H0 goldens exact; 16 additional records received freshly compiled c655 H0 goldens in `fresh-h0/` before the candidate trial and all 16 match exactly again. The first baseline-only pass deliberately uses the baseline on both sides; its no-benefit decision is expected. No older H2 outputs are used. All 159 shared recordings and all eight extra anchor controls have word-identical H0/H1 arrays. All eight off-anchor records regress in RMS; six regress in peak. There are zero RMS improvements. Both models pass 61/175 complete records at maximum error <=1e-6FS; no passes are lost. The prospective strict fullraw RMS/peak nonregression gate rejects the candidate.

## Complete off-anchor results (FS)

|Index|Rate|Record|H0 RMS|H1 RMS|H0 peak|H1 peak|
|---:|---:|---|---:|---:|---:|---:|
|163|88200|F0_C0_G0/quiet_multisine|1.1306698039714857e-06|1.8558560792902569e-06|2.5983899831771851e-06|4.1127204895019531e-06|
|164|88200|F0_C0_G0/signed_steps|5.3120903346793471e-07|7.1606735357199369e-07|5.0511007430031896e-06|6.2349063227884471e-06|
|165|88200|F50_C0_G0/quiet_multisine|1.0678248778971477e-05|1.7507215643965389e-05|2.4531502276659012e-05|3.8828235119581223e-05|
|166|88200|F50_C0_G0/signed_steps|4.8215093676516166e-06|6.3378494894412533e-06|4.7687557525932789e-05|5.8864126913249493e-05|
|171|192000|F0_C0_G0/quiet_multisine|1.236216884083143e-06|5.4059452111796709e-06|3.8392172427847981e-06|1.2432661605998874e-05|
|172|192000|F0_C0_G0/signed_steps|2.8392712344643372e-06|3.3399076983834262e-06|4.0749873733147979e-05|3.816657408606261e-05|
|173|192000|F50_C0_G0/quiet_multisine|1.1800624126169392e-05|5.0956319383727491e-05|5.7508703321218491e-05|0.0001173773780465126|
|174|192000|F50_C0_G0/signed_steps|2.3546891486328295e-05|2.9049587833650611e-05|0.00035061640664935112|0.00033528299536556005|

`candidate.cpp`, `trial/H1.cpp` and `trial/H1.patch` retain the exact source and patch. `run.py` defines candidate and protocol before any render. `PRE-OUTPUT-FREEZE.json` records their hashes before the baseline-only pass; each pass also freezes source, script-hash-bearing protocol, records, input/reference and applicable golden hashes in `FROZEN-BEFORE.json` before build or output. Compiler commands, library hashes and logs are in each pass's `BUILD.json` and `build/{H0,H1}/compile.log`. `trial/RECORDS.json`, `RESULTS.json`, `SUMMARY.json`, `AUDIT.json` and `ARRAY-INDEX.json` retain every record, full metric, failure, array shape/path and changed-word count. Full native stereo float32 arrays are retained for both models in both passes.

Build/run command (already executed; requires new empty output folders to repeat):

```
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' '/Users/cnolet/Documents/New project 2/fatstack-twenty-round2-20261217/10-float-hp/run.py'
```

Audit command uses the same interpreter with `audit.py`. No source tuning followed output. This isolated arithmetic candidate offers no evidence of benefit, and the known records do not establish behavior at other rates or constitute independent validation. All writes remained in this owned experiment folder; no product, shared source, Git, installation or device writes were made.
