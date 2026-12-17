# Fresh fixed-source independent validation

**REJECT under both strict and prospective engineering screens.** The earlier known-data engineering pass does not generalize to these fresh probes. No source change or tuning followed this result.

Twenty fresh licensed-reference records use seed20261217101077 and rates88200,176400,192000 plus96000Hz anchor. Each rate tests F0/C0, F50/C0, F0/C25, F50/C25 and one C0 Fatness/Gain automation case. Each new stereo input has37ms initial silence, independently phased six-tone multisine and seeded noise, asymmetric decaying transients, three level regions and39ms middle silence. Length is1.13s+137frames, block128. These inputs were newly generated for fixed-source validation, with no reuse of09fresh probes.

All20 native H0/H1 predictions are finite and all5 anchor pairs are bitwise identical. H0/H1 retain1/1 peak<=1e-6FS passes, none lost. RMS improves6 and regresses6; peak improves2 and regresses5. No record meets the joint>=1% RMS/peak meaningful-improvement predicate. The largest RMS increase is0.0010446044844444335FS and largest peak increase0.018460869789123535FS, both in192000Hz FG_event_C0. These exceed the engineering allowance1e-6FS by substantial margins.

All strict regressions follow (positive values mean worse):

| Record | RMS increase FS | Peak increase FS |
|---|---:|---:|
|88200/F50_C0|3.572933755075728e-7|6.76959753036499e-5|
|88200/FG_event_C0|2.3971352363117565e-4|4.307568073272705e-3|
|176400/F0_C25|3.570330415342271e-8|0|
|176400/FG_event_C0|9.863511846541079e-4|1.8378257751464844e-2|
|192000/F0_C25|1.059435778645243e-8|4.187226295471191e-6|
|192000/FG_event_C0|1.0446044844444335e-3|1.8460869789123535e-2|

run.py and PROTOCOL.json define the fixed source, novel inputs and both prospective gates. FROZEN-BEFORE.json hashes script, protocols, new inputs, candidate, baseline, runner, bridge, public math header and host before native execution. predictions/FROZEN-BEFORE.json freezes the strict native build inputs. PREDICTIONS-BEFORE-REFERENCE.json locks all20 complete H0/H1 compressed predictions and builds before any licensed reference call. All freeze hashes were checked before capture and after capture. REFERENCE-PROVENANCE.json preserves public-host commands, success statuses and hashes for every complete capture/manifest; reference-*.log retains host logs. Captures declare zero warmup and no latency compensation.

The existing shared/runner_store.py generated predictions using the input WAV as an explicitly declared placeholder reference because real references had not yet been acquired. Therefore predictions/RESULTS.json and its printed summary are **placeholder comparisons to input**, not licensed-reference accuracy results. The final actual-reference results are RESULTS.json, SCREENS.json and ALL-REGRESSIONS.json in this folder. Predictions remain at predictions/audio/{H0,H1}/000.npy.gz through019.npy.gz, full lossless content-addressed hard links; actual full reference WAVs remain at reference/{rate}/{case}/probe.wav. Inputs and plans remain indexed in RECORDS.json and PLAN-*.json. No failed artifacts were deleted.

Full raw stereo scoring includes initial silence, startup, control events and tails. No alignment, normalization, trimming, fitting or gain correction. The parent175-record trial already establishes exact current159 baseline golden parity; this separate fresh validation does not invent old goldens for new probes. These20 public-parameter cases establish rejection, not whole-plugin behavior; wrapper/MPC parity and CPU were not tested.
