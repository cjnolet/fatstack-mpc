# 01: Color own activity control clock — rejected

One native general candidate was actually compiled against the current c655 baseline. Both the original strict screen and prospectively frozen engineering screen fail. All159 current H0 goldens are exact and every output is finite. RMS improves5/regresses10; peak regresses0; existing1e-6FS passes remain53→53. Fifteen recordings change.

The candidate moves only Color frequency/gain smoother and coefficient-ramp preparation after stage2 own activity begin. A private counter starts at zero, advances per awake sample only, and freezes phase/endpoints/smoothers during sleep. First own-awake sample snaps after its smoother step once; later wakes resume without a snap or state reset. This handles initial silence and reentry consistently with the local time. It leaves the original global frameCount increment, knee/output clocks, HP and Color audio memory, all activity gates and shortwake gain/compressor helpers intact.

Prior scope: V11 first-own-Color snap retained always-running smoothers/global coefficient phase; V7 first-active epoch reset changed a global counter only once; round2/15 reset expired Color audio history only. This is a related but distinct whole control lifecycle test. It is not evidence for the reference private implementation.

The engineering screen required every RMS/peak increase <=1e-6FS and at least one nonsilent H0 RMS>1e-5 case with both RMS and peak improving >=1%, plus finite/exact baseline/no lost passes/exact wholly silent controls. Index110 meets meaningful improvement: RMS0.0005092060321989634→0.0004940249616768172 FS; peak0.011732280254364014→0.01023244857788086 FS. But indices50 and53 exceed the allowed RMS increase, so engineering fails. All18 wholly silent controls remain bit exact.

## All strict regressions

|Index|ID|H0 RMS FS|H1 RMS FS|RMS increase FS|
|---|---|---:|---:|---:|
|22|v7/v7ref84/0881|0.0041199275720839564|0.0041202403111017562|3.127390177997888e-07|
|25|v7/v7ref84/0884|0.0039925612043238542|0.0039928748001468381|3.1359582298388228e-07|
|27|v7/v7ref84/0886|0.0039584121594862529|0.0039588264951765295|4.1433569027658768e-07|
|50|v7/v7ref84/0912|0.0023814185824818325|0.0023825266289582629|1.1080464764304417e-06|
|51|v7/v7ref84/0913|0.0048519047024132367|0.0048519048815026805|1.7908944379557701e-10|
|53|v7/v7ref84/0915|0.0022194085048257988|0.0022204924371882684|1.0839323624695953e-06|
|55|v7/v7ref84/0917|0.002408222215661766|0.0024091016117620285|8.793961002624695e-07|
|78|v7/v7ref84/0943|0.02000056889020918|0.020000689647018424|1.2075680924303334e-07|
|81|v7/v7ref84/0946|0.019966882049643236|0.019967010302003558|1.2825236032215637e-07|
|83|v7/v7ref84/0948|0.021016530237351873|0.021016633456014545|1.0321866267259949e-07|

No peak regressions or lost passes. Full per-record scores, hashes and strict failures remain in trial/RESULTS.json and trial/FAILURES.json; the engineering predicate and witnesses are trial/ENGINEERING.json.

## Reproduction and storage failure

run.py froze HYPOTHESIS.md, its own hash and protocol before invoking the unchanged shared runner. trial/FROZEN-BEFORE.json freezes exact H0/H1 source, patch, protocol, records, runner/bridge/math/SDK and every input/reference/golden before build/output. trial/BUILD.json contains both strict compile commands and native library hashes; trial/build/{H0,H1}/compile.log contains successful logs. Source was never tuned after output.

The original shared run hit disk-full OSError while writing H1 index114; it had already compiled both libraries and verified H0 through index114. This infrastructure failure is retained. recover.py and RECOVERY-FREEZE.json froze storage recovery before re-rendering unchanged compiled libraries. Existing NPY bytes were individually gzip-compressed, byte-verified and only the uncompressed duplicate removed. The truncated original H1/114.npy is retained losslessly at trial/audio/H1/114.npy.gz.failed-write. All318 complete native outputs are retained indexed trial/audio/{H0,H1}/000.npy.gz through158.npy.gz; gzip decompression yields ordinary NumPy arrays. Existing complete outputs were checked byte exact against rerenders. No source, record, reference or protocol changed; the runner freeze was reverified after all159. ARTIFACTS.json hashes every retained trial artifact.

Run the original script only with a new empty trial location; to reproduce the saved scoring/storage recovery use the exact frozen libraries with recover.py after preserving its original outputs. Python: /Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python.

These159 recordings are known selection/regression evidence. No new licensed reference capture, fitting, output normalization, alignment, trimming, wrapper/device test, release or product mutation occurred. Candidate rejected; no fresh validation or CPU claim.
