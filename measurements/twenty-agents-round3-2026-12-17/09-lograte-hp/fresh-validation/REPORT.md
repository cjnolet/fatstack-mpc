# Fixed log-rate HP candidate: fresh validation fails both screens

The exact previously selected source was tested on35 genuinely new licensed-reference recordings without fitting or tuning. Both the strict nonregression gate and round3 engineering screen fail. Ten records improve RMS; fifteen regress RMS and peak. All ten48/96kHz anchor controls are word-identical. Baseline/candidate peak<=1e-6FS passes remain2/35; zero lost passes. All70 native arrays and35 reference arrays are finite. Fresh source compilation reproduces the original selected H0/H1 compiled implementations word-exact on every new input.

Maximum RMS reference-error increase is 0.00010173057114112302FS; maximum peak increase is 0.00062763690948486328FS. Engineering increase failures are indices[5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18, 19, 20, 21, 22, 23, 24]. Meaningful improvement indices are[0, 1, 2, 3, 15]; these isolated improvements do not override the failures. No tuning followed fresh output.

One new deterministic stereo probe per rate uses seed202612170903+rate: independent channel phases, seven low-to-high tone frequencies, seeded noise, asymmetric decaying transients, a quiet amplitude region,13.7ms initial digital silence, and a zero tail after1.03s. Length is int(1.15*rate)+139frames. Rates46/64/72/88.2/92kHz test interpolation, and48/96kHz are negative controls. Each rate tests static F0C0,F50C0,F0C25,F50C25, plus a C0 case with three Fatness/Gain events at non-block boundaries. Block128; public host/native bridge split events at the exact frame. All primary comparisons retain full raw stereo with no normalization, fitting, alignment or trimming.

`FROZEN-BEFORE.json` hashes this run's sources, input WAVs, protocol, plans and outer script before any predictions or reference acquisition. `PREDICTIONS-BEFORE-REFERENCE.json` hashes all70 native H0/H1 predictions and compiled binaries before the first reference call. The unmodified fixed candidate source equals `../trial/H1.cpp`; baseline equals current c655. Native predictions were freshly compiled and compared against original selection binaries before references. Sources/protocol were never changed after seeing output.

Licensed reference acquisition used only public offlinehost audio/parameters. `REFERENCE-PROVENANCE.json` retains each exact command, return code and output hashes. Every manifest confirms warmup_cycles=0 and latency_compensation=false. All source/prediction/reference hashes were reverified, and saved arrays were independently reloaded and rescored (`AUDIT.json`).

|Index|Rate/case|H0 RMS FS|H1 RMS FS|H0 peak FS|H1 peak FS|Strict nonregression|
|---:|---|---:|---:|---:|---:|---|
|0|46000/F0_C0|0.000525869373756|0.000514925557676|0.00276499986649|0.0027082413435|True|
|1|46000/F50_C0|0.00384257908537|0.0037632868289|0.0226694345474|0.0221879184246|True|
|2|46000/F0_C25|0.000546792223937|0.000535191474454|0.00279708951712|0.0027364268899|True|
|3|46000/F50_C25|0.00395581060153|0.00387525621248|0.0234128236771|0.0229122638702|True|
|4|46000/F_Gain_events_C0|0.069361039893|0.0693529799865|0.278400063515|0.278234422207|True|
|5|64000/F0_C0|5.57727859297e-05|6.97527937172e-05|0.000314012169838|0.000372216105461|False|
|6|64000/F50_C0|0.000397614683114|0.000499345254255|0.00276386737823|0.00339150428772|False|
|7|64000/F0_C25|0.000574248406584|0.000579430510167|0.00361067056656|0.0036488994956|False|
|8|64000/F50_C25|0.00318949613435|0.00320675209548|0.0178596377373|0.0175475478172|False|
|9|64000/F_Gain_events_C0|0.0698691413766|0.0698776521424|0.27158254385|0.27174693346|False|
|10|72000/F0_C0|0.00018308117349|0.000193821762053|0.000915981829166|0.00095958262682|False|
|11|72000/F50_C0|0.00136530319804|0.00143805528028|0.00744166970253|0.00798955559731|False|
|12|72000/F0_C25|0.000789883744019|0.000787708007563|0.00518218427896|0.00519073009491|False|
|13|72000/F50_C25|0.00469224357556|0.00469802706887|0.0268900990486|0.0270030498505|False|
|14|72000/F_Gain_events_C0|0.0717686574629|0.0717789244424|0.273107230663|0.273294329643|False|
|15|88200/F0_C0|0.000227457160603|0.000223662578648|0.0012321472168|0.00121183693409|True|
|16|88200/F50_C0|0.00165645752188|0.00163332444347|0.00928862392902|0.00921887159348|True|
|17|88200/F0_C25|0.00135720168715|0.0013540489758|0.008983746171|0.00895987451077|True|
|18|88200/F50_C25|0.00688480037685|0.00687343212421|0.0384435653687|0.0385476350784|False|
|19|88200/F_Gain_events_C0|0.0730986974604|0.0731030339156|0.273202478886|0.273129463196|False|
|20|92000/F0_C0|0.000248783535288|0.000252668071933|0.00126165151596|0.00128307193518|False|
|21|92000/F50_C0|0.00178776325614|0.00181628707742|0.0117141008377|0.0119130909443|False|
|22|92000/F0_C25|0.0014194954283|0.00142161823141|0.00938902795315|0.0094008743763|False|
|23|92000/F50_C25|0.00735317164203|0.00736535357735|0.0374188818969|0.037458143197|False|
|24|92000/F_Gain_events_C0|0.0751104513464|0.0751130666239|0.274489879608|0.274550318718|False|
|25|48000/F0_C0|2.58546934286e-09|2.58546934286e-09|2.98023223877e-08|2.98023223877e-08|True|
|26|48000/F50_C0|6.96347075303e-07|6.96347075303e-07|1.15036964417e-05|1.15036964417e-05|True|
|27|48000/F0_C25|7.77863193033e-05|7.77863193033e-05|0.000736840069294|0.000736840069294|True|
|28|48000/F50_C25|0.000512595948584|0.000512595948584|0.00679159164429|0.00679159164429|True|
|29|48000/F_Gain_events_C0|0.0690311880321|0.0690311880321|0.270936012268|0.270936012268|True|
|30|96000/F0_C0|2.62981133423e-09|2.62981133423e-09|2.98023223877e-08|2.98023223877e-08|True|
|31|96000/F50_C0|6.78119557209e-07|6.78119557209e-07|1.80602073669e-05|1.80602073669e-05|True|
|32|96000/F0_C25|0.00154431281594|0.00154431281594|0.0103247016668|0.0103247016668|True|
|33|96000/F50_C25|0.00818469450176|0.00818469450176|0.0491157770157|0.0491157770157|True|
|34|96000/F_Gain_events_C0|0.0743797744401|0.0743797744401|0.270950257778|0.270950257778|True|

`RESULTS.json` retains every record, complete raw metrics and gate predicates. `ALL-FAILURES.json` preserves every failing row. `ARRAY-INDEX.json` maps full H0/H1 gzip numpy arrays and raw hashes; original fresh input and reference WAVs are retained. `BUILD.json` and build logs preserve strict compile commands/binary hashes. `PROTOCOL.json` declares both gates prospectively.

Reproduce only in a new owned folder with the recorded environment's Python and `run.py`; the existing frozen validation must not be overwritten. `report.py` verifies saved evidence and regenerates this report.

The earlier175 known selection results remain valid as selection evidence, but their passing screens do not generalize to these fresh rates/signals. This fresh failure rejects general promotion of the fixed law. No wrapper/MPC/CPU checks or release actions were attempted. All evidence remains, and no product/shared/Git/device/installation sources were changed. The request to add experiment10 predictions arrived after reference acquisition completed; no experiment10 output was retroactively labeled independent validation.
