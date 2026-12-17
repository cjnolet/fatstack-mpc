# 10: off-anchor public fastapprox control decay

Strict gate **REJECTED**; prospective engineering screen **PASS**. This is known-data selection evidence only, not independent validation or release approval.

One frozen source replacement changes only nominal controlDecay:

```cpp
controlDecay = fatstackMath::exp2(static_cast<float>((-1.0 / (.010 * sampleRate)) * 1.44269504088896340736));
```

The public BSD fastapprox header already exports `exp2(float)`. Exponent arithmetic remains binary64, using the nearest double literal for log2(e), followed by a single explicit Float conversion. Existing exact 44100/48000/96000 +/-0.5Hz anchor overrides remain unchanged. No fitting or rate-specific new tables. All scalar/audio math and startup/idle helpers remain unchanged. Round1 offrate-public-scalar changed the reduction linearGain scalar; that distinct prior mechanism did not test controlDecay. Prior HP warp and precision variants also differ.

175 full native stereo records: shared159 plus known16 rate records. All159 current c655 H0 golden outputs reproduced exactly. The16 extras use freshly compiled current H0 native outputs within this trial, never old H2 goldens. All outputs finite;167 anchor rows H0/H1 bitwise identical;171/175 total rows identical.61 H0 and61 H1 peak<=1e-6FS passes; none lost. RMS improved3, regressed1; peak improved2, regressed0.

The sole strict failure is sample-rates/14/192000/F50_C0_G0/quiet_multisine: RMS error1.1800624126169392e-5 to1.1830390667582894e-5FS, increase2.9766541413501772e-8FS. Peak improves5.750870332121849e-5 to5.5546872317790985e-5FS. Every other record meets RMS/peak nonregression. Full failure detail is preserved in ALL-REGRESSIONS.json.

The engineering screen passes: maximum RMS increase2.9766541413501772e-8FS and maximum peak increase0 meet the1e-6FS limits, finite/exact/anchor/no-lost-pass requirements pass, and nonsilent sample-rates/15/192000/F50_C0_G0/signed_steps has H0 RMS2.3546891486328295e-5FS with RMS improving to2.254597832906305e-5FS (4.25%) and peak improving3.506164066493511e-4 to3.1861872412264347e-4FS (9.13%). This engineering result does not retroactively pass the strict gate.

Evidence: run.py constructs the sole candidate, candidate.cpp is its complete source, PROTOCOL.json specifies expression and both gates, PRE-OUTPUT-FREEZE.json hashes script/source/protocol before execution. trial/FROZEN-BEFORE.json freezes all inputs, references, native sources/headers/runner and goldens before build/output; trial/H1.patch is the complete source diff. trial/BUILD.json contains exact strict compiler commands and native library hashes; build/{H0,H1}/compile.log preserves logs. trial/RECORDS.json indexes all records; trial/RESULTS.json holds every metric; trial/audio/{H0,H1}/000.npy.gz through174.npy.gz retain complete lossless arrays through shared/runner_store.py content-addressed hard links. SCREENS.json, CHANGED-RECORDS.json, MEANINGFUL.json and ALL-REGRESSIONS.json expose both screens and all changed/failed records. analyze.py derives those summaries without changing candidate or trial.

No new reference acquisition, alignment, normalization, output gain fit, trimming, proprietary inspection, full wrapper/MPC/CPU test, or independent validation was performed. Product sources unchanged. The rejected strict candidate needs fresh frozen validation and integration checks if considered under the separate engineering screen.

## Subsequent prospective independent validation

The unchanged candidate subsequently failed both screens on20 genuinely fresh fixed-source captures (new seed, four rates, stereo silence/transient/tone/noise probes, static F/C matrix and F/Gain events). Worst192k event-case increases are RMS0.0010446044844444335FS and peak0.018460869789123535FS. All5 fresh96k anchors remain bitwise exact;1/1 passes preserved. See fresh-validation/REPORT.md and complete frozen predictions/captures/results. This fresh failure supersedes any suggestion of promotion from the known-data engineering pass. No fitting/tuning followed.
