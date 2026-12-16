# Separate public logs: rejected scalar graphs

None of the three fixed separate-log graphs explains the existing reduction
constraints. All retain **0/642** current F0 active memberships. On the separate
historical positive-Fatness cohort, active membership drops from **928/1113**
for H0 to **3/1113**, **10/1113**, and **10/1113**. No DSP/audio candidate,
retune, new reference recording, source/Git/UI or device change follows.

The parent explicitly authorized this scalar-only test after the initial
read-only proposal. Source/operands/compiler command were frozen at
`a020180a977baa6d6e775ef0dfbd7064e6e78ad795d1128d69926dba7b74dcbf`
before compilation. The public-only scalar library was then pinned by
COMPILED-BEFORE-OUTPUT.json before loading or function output. The compile log
is empty. All **7,662/7,662 H0 words** match saved source traces before any
reference scores are interpreted.

## Fixed formulas and precision

Let E be the saved binary64 envelope, T the saved binary32 threshold state,
P the existing binary64 product of public L and C, and N=P². The approximate
public log2 and exp2 source/constants are unchanged. Every float intermediate
is explicit, with contraction off. All four formulas retain the original
binary64 `E/(double(T)*N)>1` branch; otherwise they return exact float one.

| Variant | Active formula; every log argument is explicitly float |
| --- | --- |
| H0 | `exp2(-.9f * log2(float(E/(double(T)*N))))` |
| H1 | `exp2(.9f * (log2(float(double(T)*N)) - log2(float(E))))` |
| H2 | `exp2(.9f * (log2(T) - log2(float(E/N))))` |
| H3 | `sum=float(log2(T)+log2(float(N))); exp2(.9f * float(sum-log2(float(E))))` |

H0 additionally retains the exact source FLTMAX clamp before its ratio cast.
The finite observed E/T operands require no new clamp in H1–H3. No threshold
target, smoother, calibration, exponent or constant is fitted or varied.

## Exact scalar results

Distances below are **dimensionless compressor R distance** to the nearest
allowed word in the full reference union, not waveform FS error. No latent
reference word is selected to synthesize a prediction. All unrestricted-float
unions remain unions; no public-gain-lattice filter is imposed.

| Current209 F0 active,642 points | Membership | RMS distance | Max distance | Improve / regress / tie versus H0 |
| --- | ---: | ---: | ---: | ---: |
| H0 |0|3.485320065515709e-5|6.866455078125e-5|0 /0 /642|
| H1 |0|3.520701033185289e-5|6.866455078125e-5|50 /78 /514|
| H2 |0|3.404763762110742e-5|6.866455078125e-5|294 /74 /274|
| H3 |0|3.428509670351878e-5|7.2479248046875e-5|289 /91 /262|

All4,356 inactive F0 points retain exact membership for every graph. All three
rates have zero active memberships for every graph. H2's small distance decrease
does not close any active observation and does not establish a replacement law.

| Historical207 positive-F active,1113 points | Membership | RMS distance | Max distance | Improve / regress / tie versus H0 |
| --- | ---: | ---: | ---: | ---: |
| H0 |928|2.831578001020639e-6|4.57763671875e-5|0 /0 /1113|
| H1 |3|1.179957726094811e-5|1.029372215270996e-4|16 /1083 /14|
| H2 |10|1.135731061536362e-5|9.912252426147461e-5|14 /1072 /27|
| H3 |10|1.134874311092738e-5|9.912252426147461e-5|14 /1070 /29|

All1,551 inactive historical points retain membership. Regressions affect both
static F100 and the F0→100 condition. In the original predicted-makeup-settled
active cohort, H0 matches911/1061 points; H1/H2/H3 match0/6/8. That cohort name
does not mean every threshold state is settled. Every original grouping, query,
output word, union, distance and regression is retained in RESULTS.json.

## Scope and audit

The current cohort reuses all4,998 fixed v10 host-call-end points across
44.1/48/96kHz and Gain0/+36dB. The all-float shared-left/uncompressed-companion
graph and its post-warm guards remain conditional. The original failed cold
instrument and all complete raw stereo failures remain unchanged.

The positive-F cohort reuses all2,664 v8 precision-witness reference points and
the exact all-float reduction-first H4 common ranges. Saved source207 E/T/R
operands are used, with mandatory exact H0 trace containment. This historical
cohort is reported separately and is not treated as current209 golden audio.
It uses the complete common ranges, rather than only the single necessary
public-lattice word or older final-round-only bounds. Prior freezes and audits
are pinned; the earlier entire audio study was not rerendered here.

INDEPENDENT-AUDIT.json reports PASS. An independent Python implementation of
binary32 operations and float FMA reconstructs all **30,648 C++ output words**
without loading the scalar library. It independently verifies all input/result
rows, set memberships/distances and **69 metric groups**, and rehashes every
frozen dependency and compiled artifact. The public BSD math notice is retained.

These are post-observation, reused-data identification results, not independent
validation or proof of reference internals. Complete raw stereo scores remain
the primary audio criterion; no new audio score is claimed. Raw209/UI21 and
installed-device work are untouched.
