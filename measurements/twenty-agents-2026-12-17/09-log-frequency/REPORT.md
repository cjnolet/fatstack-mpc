# Log2-frequency smoothing trial

**Rejected.** One frozen conventional model alternative, compiled against current-main H0, completed all141 full raw stereo comparisons. H0 reproduced114 cached main golden arrays bit for bit. All outputs are finite. No product, Git, device or installation writes occurred.

The candidate stores Color frequency in Float log2-Hz instead of Float linear Hz, resetting to `std::log2(40.f)`. It retains the original recovered10ms Float decay, explicit FMA/stagnation snap and global32-frame coefficient clock. The public fastapprox requested-center law and RBJ coefficient formula remain unchanged. When the log coordinate reaches its Float target, the original exact requested Float Hz center is used, avoiding a permanent log roundtrip offset.

Precision disclosure: both previous and new state are Float. The new log2 target uses Float `std::log2`; the inverse uses Double `std::exp2` rounded to Float Hz. Existing Double coefficient arithmetic is unchanged. This changes the coordinate trajectory, rounding and target-equality/snap timing together; the experiment does not isolate an abstract exact-arithmetic coordinate substitution.

Reviewed before freeze: sample-accuracy-2026-12-14/linear/README.md (existing linear-Hz FMA/snap and exact decay anchors), color-schedule/README.md (global32 phase) and sample-accuracy-2026-12-15/linear-v3/README.md (coefficient grids retaining the same frequency control). Prior evidence supports linear-Hz controls. This log-state alternative tests a falsifiable conventional mechanism and makes no private-implementation claim.

| Fullraw result | Count |
|---|---:|
| RMS improved / regressed / unchanged | 9 /68 /64 |
| Peak regressed |51|
| Any declared nonregression failure | 68 |
| Peak ≤1e-6 FS, H0 /H1 |49 /49|
| Lost passes |0|

All18 nonzero-Color matched-Gain0 benchmark records regress RMS; all9 C0 benchmark controls have identical metrics. At44.1kHz F0/C100/G0, RMS worsens from1.648294936e-6 to2.180121421e-4 FS and peak from1.552700996e-5 to1.701748371e-2 FS. At48kHz the analogous RMS changes1.511450666e-6 to7.572808413e-6; at96kHz1.574160000e-6 to8.643984915e-6. These clear regressions reject promotion despite nine improvements elsewhere. No audible similarity inference is warranted.

No parameters were fitted. No alignment, normalization, output correction or primary trimming was used. All141 selection/regression records are complete stereo native Float32 arrays; these reused data are not unseen validation.

Reproduction: run `run.py` using `/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python` with a fresh `trial` destination. `trial/H1.patch` is the exact candidate diff; `H0.cpp`, `H1.cpp`, `PROTOCOL.json`, and `RECORDS.json` were hashed in `FROZEN-BEFORE.json` before compilation/output, including every input/reference/golden and shared runner/header. `BUILD.json` contains exact strict compile commands and library hashes; build logs and compiled libraries are retained. The driver is preserved as `run.py`; it was written before execution but its hash is included only in the post-run manifest.

An initial invocation was terminated by a1-second shell timeout during compilation, before RESULTS/audio. Its complete frozen packet is retained in `interrupted-before-results`; the same candidate was then compiled and fully evaluated in `trial`. There was no candidate revision or parameter search.

`trial/RESULTS.json` retains every complete stereo full-record RMS/peak/pass, raw-word output hashes and finite status. `trial/METRICS-INDEX.csv` maps every RECORDS zero-based index/id to both full native output arrays. `trial/ALL-REGRESSIONS.csv` enumerates every declared regression, without exclusions. `ARTIFACTS-SHA256.json` hashes complete artifacts after report creation.

All regressions follow (H0→H1 RMS and peak in FS):

|Index|Record|RMS H0→H1|Peak H0→H1|
|---:|---|---|---|
|5|v7/v7ref84/0864|7.699072869e-06 → 7.699095867e-06|0.0001500062644 → 0.0001500062644|
|7|v7/v7ref84/0866|0.0001996906175 → 0.0001996988519|0.004569113255 → 0.004569113255|
|11|v7/v7ref84/0870|0.008138203772 → 0.008138211209|0.04855123907 → 0.04855123907|
|13|v7/v7ref84/0872|3.989261382e-05 → 7.102284446e-05|0.0002793371677 → 0.001205600798|
|14|v7/v7ref84/0873|0.0002105849105 → 0.000704564385|0.002131640911 → 0.02108252048|
|15|v7/v7ref84/0874|0.0003074601605 → 0.0008316594182|0.001928985119 → 0.01926863194|
|17|v7/v7ref84/0876|6.701372698e-06 → 0.0004138083395|6.068125367e-05 → 0.007291257381|
|18|v7/v7ref84/0877|5.005136026e-06 → 0.001664469046|0.0003806948662 → 0.1022654772|
|19|v7/v7ref84/0878|6.367424741e-06 → 0.0002251171025|4.118680954e-05 → 0.006502866745|
|21|v7/v7ref84/0880|0.0001793537428 → 0.017119202|0.002400875092 → 0.9760201573|
|22|v7/v7ref84/0881|0.004120705441 → 0.01100361536|0.03927897848 → 0.3624197245|
|23|v7/v7ref84/0882|0.002690602851 → 0.01964036372|0.03559212387 → 0.8912970945|
|24|v7/v7ref84/0883|5.00683293e-06 → 0.001664469051|0.0003806948662 → 0.1022654772|
|25|v7/v7ref84/0884|0.003993363883 → 0.01084724768|0.0373430308 → 0.3576500416|
|26|v7/v7ref84/0885|5.003791712e-06 → 0.001664469041|0.0003806948662 → 0.1022654772|
|27|v7/v7ref84/0886|0.003959221761 → 0.01088487602|0.03524073213 → 0.3551343679|
|33|v7/v7ref84/0895|5.472825806e-05 → 5.472825807e-05|0.000268638134 → 0.000268638134|
|34|v7/v7ref84/0896|0.0005996445864 → 0.0005996446421|0.003311656415 → 0.003311656415|
|37|v7/v7ref84/0899|7.197495638e-05 → 7.197495638e-05|0.0003886595368 → 0.0003886595368|
|39|v7/v7ref84/0901|0.002246464315 → 0.002246467434|0.01813426614 → 0.01813387871|
|41|v7/v7ref84/0903|4.739941651e-05 → 4.739953101e-05|0.0002992749214 → 0.0002992749214|
|42|v7/v7ref84/0904|0.0002521217061 → 0.001251599024|0.001967146993 → 0.04500046|
|43|v7/v7ref84/0905|0.0003614513363 → 0.0005922957971|0.001325666904 → 0.01020687819|
|45|v7/v7ref84/0907|6.590712544e-06 → 1.893585309e-05|7.921457291e-05 → 0.0005927628372|
|46|v7/v7ref84/0908|3.572789252e-06 → 0.004851553543|7.617473602e-05 → 0.4254849255|
|47|v7/v7ref84/0909|6.557960632e-06 → 0.002551764066|0.0001114904881 → 0.06899118423|
|49|v7/v7ref84/0911|0.0003543440037 → 0.01618023509|0.003656476736 → 0.9312016591|
|50|v7/v7ref84/0912|0.002381464077 → 0.01050380039|0.02754926682 → 0.3472055793|
|51|v7/v7ref84/0913|0.004852740544 → 0.02007574442|0.04755917192 → 0.9347078949|
|52|v7/v7ref84/0914|3.565779038e-06 → 0.004851553538|7.617473602e-05 → 0.4254849255|
|53|v7/v7ref84/0915|0.00221945732 → 0.01042587839|0.02627754211 → 0.3473801613|
|54|v7/v7ref84/0916|3.571139465e-06 → 0.004851553542|7.617473602e-05 → 0.4254849255|
|55|v7/v7ref84/0917|0.002408267204 → 0.01042498225|0.02733749151 → 0.3417816162|
|61|v7/v7ref84/0926|0.0001472030341 → 0.0001472030341|0.0007873997092 → 0.0007873997092|
|67|v7/v7ref84/0932|0.001997427422 → 0.001997477884|0.03578326106 → 0.03578239679|
|69|v7/v7ref84/0934|0.0001040931376 → 0.0001040931557|0.0006248950958 → 0.0006248950958|
|70|v7/v7ref84/0935|0.0008740879534 → 0.001328319224|0.005562745035 → 0.04764339328|
|71|v7/v7ref84/0936|0.001241139928 → 0.001345060449|0.004628181458 → 0.01369681954|
|73|v7/v7ref84/0938|1.262226532e-05 → 1.711812601e-05|0.0001422166824 → 0.000481258845|
|74|v7/v7ref84/0939|1.247644145e-05 → 0.004469009668|0.0003624558449 → 0.3066410422|
|75|v7/v7ref84/0940|3.844083807e-05 → 0.002548088483|0.001396045089 → 0.07215636969|
|77|v7/v7ref84/0942|0.0005972698975 → 0.01087491771|0.01034712791 → 0.6909688711|
|78|v7/v7ref84/0943|0.02000057112 → 0.02207399989|0.1944703162 → 0.3025224805|
|79|v7/v7ref84/0944|0.0234867242 → 0.03073149686|0.2071985602 → 1.016408533|
|80|v7/v7ref84/0945|1.248012763e-05 → 0.004469009678|0.0003624558449 → 0.3066410422|
|81|v7/v7ref84/0946|0.01996688428 → 0.02192885645|0.1951501966 → 0.2911354303|
|82|v7/v7ref84/0947|0.000165698672 → 0.004472063036|0.002422749996 → 0.3066410422|
|83|v7/v7ref84/0948|0.02101653236 → 0.02289920506|0.2073186636 → 0.288367331|
|110|factorial16/A/gain_held_0dB|0.0005092060322 → 0.004474046038|0.01173228025 → 0.3761491776|
|111|factorial16/A/fatness_gain_held|0.0004800740196 → 0.002267080962|0.01021566987 → 0.1276208758|
|115|benchmark/44100/F0_C25_G0|4.774415306e-05 → 6.152289021e-05|0.001286536455 → 0.001575022936|
|116|benchmark/44100/F0_C100_G0|1.648294936e-06 → 0.0002180121421|1.552700996e-05 → 0.01701748371|
|118|benchmark/44100/F50_C25_G0|7.70376537e-05 → 0.0002176141418|0.003130465746 → 0.01028424501|
|119|benchmark/44100/F50_C100_G0|2.591702043e-06 → 0.0004458733787|6.419420242e-05 → 0.03934705257|
|121|benchmark/44100/F100_C25_G0|0.0001452318704 → 0.0003530549142|0.01307588816 → 0.03399151564|
|122|benchmark/44100/F100_C100_G0|3.467726195e-06 → 0.000178234423|0.0001062676311 → 0.02127170563|
|124|benchmark/48000/F0_C25_G0|8.770493477e-05 → 8.770516079e-05|0.0004504919052 → 0.0004504919052|
|125|benchmark/48000/F0_C100_G0|1.511450666e-06 → 7.572808413e-06|1.209974289e-05 → 0.0003881221637|
|127|benchmark/48000/F50_C25_G0|7.522620063e-05 → 7.523624939e-05|0.0008382797241 → 0.0008382797241|
|128|benchmark/48000/F50_C100_G0|2.701882521e-06 → 3.9233067e-05|5.07235527e-05 → 0.00193722744|
|130|benchmark/48000/F100_C25_G0|0.000100212336 → 0.0001005675183|0.001352727413 → 0.001352727413|
|131|benchmark/48000/F100_C100_G0|3.502413415e-06 → 0.000249429714|7.304549217e-05 → 0.01061170711|
|133|benchmark/96000/F0_C25_G0|0.005219199962 → 0.005219199967|0.02670174837 → 0.02670174837|
|134|benchmark/96000/F0_C100_G0|1.57416e-06 → 8.643984915e-06|1.290440559e-05 → 0.0004740737058|
|136|benchmark/96000/F50_C25_G0|0.007937552471 → 0.007937552599|0.05987405777 → 0.05987405777|
|137|benchmark/96000/F50_C100_G0|2.916829259e-06 → 4.706710634e-05|5.090236664e-05 → 0.002352360752|
|139|benchmark/96000/F100_C25_G0|0.01026799259 → 0.01026799715|0.07713324577 → 0.07713324577|
|140|benchmark/96000/F100_C100_G0|3.761082019e-06 → 0.0003111687045|6.648898125e-05 → 0.01325101964|
