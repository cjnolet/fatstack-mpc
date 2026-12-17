# Experiment 07: Gain after HP pair, before Color

REJECTED. The one fixed candidate changes audio order from HP1 → HP2 → Color → Input Gain to HP1 → HP2 → Input Gain → Color. Across all159 reused selection/regression records, RMS improves on19, regresses on50, and is unchanged on90. Peak regresses on19; 50 records fail the strict per-record gate. No promotion or follow-up tuning.

All159 current-main H0 golden outputs are byte-exact. All H0/H1 samples are finite. Baseline/candidate 1e-6FS pass counts are53/53; lost passes=0. Complete original stereo frames, startup, silence, events and tails are scored without alignment, normalization, trimming or fitted gain. This is known selection/regression evidence, not independent validation or proof of physical topology.

## Exact scope and prior review

Reviewed `../COMMON.md`, previous20 `EXPERIMENT-TABLE.md`, and the previous exact-Color `PRIOR-REVIEW.md` describing conditional C0 HP gain-placement alternatives. This candidate is specifically distinct from gain before all filters: HP1/HP2 still consume the original pre-Gain input. Only Color audio processing is moved across the existing Gain block. HP role0/1, Color role2, Gain role3, compressor role4 and limiter role5 remain fixed. Color uses the identical ordinary stage2 coefficient/process branch. The unchanged HP loop stops at2 instead of3, and that Color branch runs after Gain.

The Gain gate now observes post-HP/pre-Color input and the Color gate observes post-Gain input, as required by this placement. Gate thresholds/algorithms, begin/end calls per role, float smoothers, per-sample control update counts, Color coefficients, HP phase updates, bundle/integer/short-wake helpers and compressor replay calls remain unchanged. Gain range stays ±24dB. No parameters fitted or additional cases selected after outputs.

## Reproduction and provenance

Run from workspace root:

```
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/07-gain-position/run.py > fatstack-twenty-round2-20261217/07-gain-position/run.log 2>&1
```

`run.py` derives the one candidate with asserted exact replacements; its hash is pinned in `trial/PROTOCOL.json`. `trial/H1.patch` is the complete patch. `trial/FROZEN-BEFORE.json` pins exact H0/H1 source, protocol, records, bridge, helper, SDK headers, shared runner, and all input/reference/current-golden files before native build or candidate output. It is rechecked by shared runner after rendering. The actual command lines and dylib hashes are in `trial/BUILD.json`; compiler stdout/stderr is retained in `trial/build/H0/compile.log` and H1 equivalent. Native complete outputs: `trial/audio/H0/000.npy`…`158.npy` and H1 equivalent (318 files).

The first invocation accidentally used a1-second process timeout and was terminated during native build before any audio directory/output. Its frozen artifacts are retained as `interrupted-timeout-before-audio/` and its empty log as `interrupted-timeout.log`. The same exact source/protocol/run.py was then rerun in the new empty `trial/` with a120-second timeout and completed successfully. No candidate modification occurred between attempts.

H0 compile command:
```
/Library/Developer/CommandLineTools/usr/bin/clang++ -std=c++17 -O3 -fno-fast-math -ffp-contract=off -fno-associative-math -dynamiclib -nostdinc++ -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -isystem /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1 -I/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/framework /Users/cnolet/Documents/New project 2/fatstack-twenty-round2-20261217/07-gain-position/trial/build/H0/bridge.cpp -o /Users/cnolet/Documents/New project 2/fatstack-twenty-round2-20261217/07-gain-position/trial/build/H0/render.dylib
```
H1 uses the corresponding `build/H1` paths. Strict `-O3 -fno-fast-math -ffp-contract=off -fno-associative-math` native dylibs are used.

Full scores and hashes: `trial/RESULTS.json`; exact source records: `trial/RECORDS.json`; compact complete scores: `ALL-RESULTS.csv`; all failed records unabridged: `FAILURES.json`. No earlier failure was removed or reinterpreted.

## Every strict failure

|Index|Record|H0 RMS FS|H1 RMS FS|H0 peak FS|H1 peak FS|
|---:|---|---:|---:|---:|---:|
|13|v7/v7ref84/0872|3.98926138184e-05|4.04544385584e-05|0.00027933716774|0.00027933716774|
|17|v7/v7ref84/0876|6.70137269821e-06|4.34420509353e-05|6.06812536716e-05|0.000760465860367|
|18|v7/v7ref84/0877|5.00513602589e-06|0.000117759746273|0.00038069486618|0.00133407115936|
|19|v7/v7ref84/0878|6.36742474072e-06|9.93532822315e-05|4.11868095398e-05|0.00103014707565|
|21|v7/v7ref84/0880|0.000178093776332|0.000266338137218|0.00240087509155|0.0127541124821|
|22|v7/v7ref84/0881|0.00411992757208|0.00417181790469|0.0392789784819|0.0392789784819|
|23|v7/v7ref84/0882|0.00268991786151|0.00281020128778|0.0355921238661|0.0455618058331|
|24|v7/v7ref84/0883|5.00683293036e-06|0.000117759818373|0.00038069486618|0.00133407115936|
|25|v7/v7ref84/0884|0.00399256120432|0.00403595465682|0.0373430307955|0.0373430307955|
|26|v7/v7ref84/0885|5.0037917124e-06|0.000117759689163|0.00038069486618|0.00133407115936|
|27|v7/v7ref84/0886|0.00395841215949|0.00400540274358|0.0352407321334|0.0352406203747|
|33|v7/v7ref84/0895|5.47282580649e-05|5.47282580653e-05|0.000268638134003|0.000268638134003|
|35|v7/v7ref84/0897|0.00196966292351|0.00196971615338|0.00873945839703|0.00873945839703|
|38|v7/v7ref84/0900|0.00145827963292|0.00146028262895|0.0192068591714|0.019222997129|
|39|v7/v7ref84/0901|0.00224646431473|0.00224737732821|0.0181342661381|0.0180903077126|
|41|v7/v7ref84/0903|4.7399416509e-05|4.73994165557e-05|0.000299274921417|0.000299274921417|
|42|v7/v7ref84/0904|0.000252121706064|0.000257242366507|0.00196714699268|0.00217168033123|
|43|v7/v7ref84/0905|0.000361451336254|0.000364067021004|0.00132566690445|0.00132566690445|
|45|v7/v7ref84/0907|6.59071254395e-06|6.59082802171e-06|7.92145729065e-05|7.92145729065e-05|
|46|v7/v7ref84/0908|3.57278925189e-06|2.72978924219e-05|7.61747360229e-05|0.0021784901619|
|47|v7/v7ref84/0909|6.55796063243e-06|5.63086047442e-05|0.000111490488052|0.0021545290947|
|49|v7/v7ref84/0911|0.000354344003714|0.000402082009538|0.00365647673607|0.0140588283539|
|50|v7/v7ref84/0912|0.00238141858248|0.00243095975945|0.0275492668152|0.0263645648956|
|51|v7/v7ref84/0913|0.00485190470241|0.00491290904218|0.0475591719151|0.0475591719151|
|52|v7/v7ref84/0914|3.56577903755e-06|2.72969756251e-05|7.61747360229e-05|0.0021784901619|
|53|v7/v7ref84/0915|0.00221940850483|0.00230252917151|0.0262775421143|0.0253368020058|
|54|v7/v7ref84/0916|3.57113946465e-06|2.72976760674e-05|7.61747360229e-05|0.0021784901619|
|55|v7/v7ref84/0917|0.00240822221566|0.00242911418584|0.0273374915123|0.0262285470963|
|61|v7/v7ref84/0926|0.000147203034115|0.000147203034124|0.000787399709225|0.000787399709225|
|65|v7/v7ref84/0930|8.01538895392e-05|8.01538898503e-05|0.0003970451653|0.0003970451653|
|67|v7/v7ref84/0932|0.00199742742247|0.0020039732857|0.0357832610607|0.0357591509819|
|70|v7/v7ref84/0935|0.000874087953388|0.000878380505692|0.00556274503469|0.00654152035713|
|73|v7/v7ref84/0938|1.26222653179e-05|1.26222881506e-05|0.000142216682434|0.000142216682434|
|74|v7/v7ref84/0939|1.24764414518e-05|2.63083845463e-05|0.000362455844879|0.00164097547531|
|75|v7/v7ref84/0940|3.8440838073e-05|6.73837360326e-05|0.00139604508877|0.00231426954269|
|77|v7/v7ref84/0942|0.000597269897499|0.000611074022037|0.0103471279144|0.0103464126587|
|78|v7/v7ref84/0943|0.0200005688902|0.0200093513733|0.194470316172|0.194470316172|
|79|v7/v7ref84/0944|0.0234866603507|0.0234982098798|0.207198560238|0.207198768854|
|80|v7/v7ref84/0945|1.24801276281e-05|2.63101315004e-05|0.000362455844879|0.00164097547531|
|81|v7/v7ref84/0946|0.0199668820496|0.0199710852216|0.195150196552|0.195150196552|
|82|v7/v7ref84/0947|0.000165698671969|0.000167309650229|0.00242274999619|0.00242274999619|
|83|v7/v7ref84/0948|0.0210165302374|0.0210200782351|0.207318663597|0.207318663597|
|84|known930/main-r44100-immediate/grid_F0_C0_G1/probe.wav|1.54420310874e-09|1.54420311616e-09|2.98023223877e-08|2.98023223877e-08|
|86|known930/main-r44100-immediate/grid_F0_C0_G3/probe.wav|1.70686348412e-05|1.70686348936e-05|7.31945037842e-05|7.31945037842e-05|
|87|known930/main-r44100-delayed/grid_F0_C0_G1/probe.wav|1.02506241148e-09|1.02506241649e-09|1.49011611938e-08|1.49011611938e-08|
|89|known930/main-r44100-delayed/grid_F0_C0_G3/probe.wav|1.1425655559e-05|1.14256555941e-05|7.31945037842e-05|7.31945037842e-05|
|90|known930/main-r48000-immediate/grid_F0_C0_G1/probe.wav|1.54147251244e-09|1.54147296325e-09|1.49011611938e-08|1.49011611938e-08|
|92|known930/main-r48000-immediate/grid_F0_C0_G3/probe.wav|1.7039581425e-05|1.7039581425e-05|7.42077827454e-05|7.42077827454e-05|
|95|known930/main-r48000-delayed/grid_F0_C0_G3/probe.wav|1.14085801903e-05|1.14085801903e-05|7.42077827454e-05|7.42077827454e-05|
|101|known930/main-r96000-delayed/grid_F0_C0_G3/probe.wav|1.14426921534e-05|1.14426921937e-05|7.48634338379e-05|7.48634338379e-05|
