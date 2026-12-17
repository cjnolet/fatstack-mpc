# 19: digital band-edge prewarp Color bandwidth — rejected

One fixed source candidate ran all **159 known selection/regression records**. Both prospective screens fail: **117 strict failing records**, **44 engineering bound failures**, and **zero qualifying nonsilent improvements**. RMS improves29/regresses111; peak regresses53. Complete-record1e-6FS passes remain53→53 with no losses. All159 current c655 H0 goldens are word-exact; both models are finite. All18 silence records remain word-exact zero. No promotion or post-result tuning.

## Mechanism and prior scope

Only Color alpha construction changes. With h=2^(1.893/2), lower edge=f/h and upper edge=min(f*h,.45rate), use gcenter=tan(w/2), gl=tan(pi*lower/rate), gh=tan(pi*upper/rate), Q=gcenter/(gh-gl), alpha=sin(w)/(2Q). Nominal center, 8C gain, BW1.893, target update clocks/interpolation, Double state/audio, wake/idle helpers, all other graph and controls stay inherited. The exact five-line addition is in trial/H1.patch; no fitting or source grid occurred.

Reviewed both preceding EXPERIMENT-TABLE.md files, round2/03-constant-q and04-bandwidth reports, the reference-matching policy, and old measurements .md/.py/.cpp search for prewarp/bandedge. No explicit digital Color band-edge prewarp implementation was found; the old prewarp mention concerned HP. Constant-Q removes the local w/sin factor; scalar bandwidth fitting preserves it. This fixed alternative bandwidth definition is distinct from those prior rejected experiments, with limited keyword-review scope explicitly acknowledged.

This is **not an exact same-bandwidth guarantee**. Retaining the nominal bilinear center means gcenter² generally differs from gl*gh; both chosen warped edges cannot be exact half-gain locations under that center constraint. Upper-edge clipping adds asymmetry. Formula-only pre-output checks in LOW-FREQUENCY-CHECK.json verify Q→1/(h−1/h)=0.7100750627889201: at f/rate1e-8, relative Q=0.9999999999999983 and alpha/RBJ=1.000000000000001. At f/rate.1, alpha/RBJ=1.068142700545661, illustrating this is a material high-frequency alternative.

## Gates and complete evidence

Strict requires every full-raw stereo RMS/peak error nonregression, finite/exact H0, no lost1e-6FS pass, and an improvement. Engineering additionally permits each RMS/peak increase up to1e-6FS but requires a nonsilent record with H0 RMS>1e-5FS improving both errors at least1%. Both fail. Maximum RMS increase is0.021547973158617FS; maximum peak increase is0.5381230935454369FS. No candidate is eligible for release.

PRE-OUTPUT-FREEZE.json pins outer script, candidate, protocol, formula check and runner before execution. trial/FROZEN-BEFORE.json pins all sources, SDK headers, record manifests, inputs, references and goldens before strict native build/output; all hashes were rechecked after completion. Source SHA256:6ca18e90f13fb5be81bf0106f617d2f3ecf1f9664fd940cb90f93e05d8604f87. trial/BUILD.json holds exact strict compiler commands and library hashes; build/H0,H1/compile.log preserves build output. The original baseline and shared sources were read-only.

trial/RECORDS.json indexes inputs/reference/goldens; trial/RESULTS.json retains every raw metric/hash; ALL-RECORDS.json adds all metric deltas/changed-word counts; FAILURES.json retains all117 strict and44 bounded failures in full, without filtering. SCREENS.json and trial/SUMMARY.json retain both decisions/counts. ARRAY-INDEX.json indexes every full Float32 stereo array and payload/sample hashes. All318 arrays at trial/audio/H0,H1/NNN.npy.gz were decompressed and checked for finite values and exact recorded raw sample hashes. Shared content-addressed hardlinks are lossless.

No alignment, gain fit, normalization, trimming, lookup corrections, additional reference acquisition, proprietary inspection, Git, device or installation actions occurred. The159 reused recordings are selection/regression evidence, not unseen validation or whole-plugin identity. Reproduce run.py using the COMMON.md NumPy/SciPy environment with a new output directory (frozen trials refuse overwrite).

## Every strict failing record

|Index|ID|RMS delta FS|Peak delta FS|Engineering bound failure|
|---:|---|---:|---:|---|
|2|v7/v7ref84/0861|1.590727874943576e-18|0|no|
|5|v7/v7ref84/0864|1.3477612192716571e-11|0|no|
|6|v7/v7ref84/0865|3.0261800918330965e-10|0|no|
|9|v7/v7ref84/0868|1.0351832422403166e-09|1.4901161193847656e-08|no|
|10|v7/v7ref84/0869|1.619767978468592e-08|1.1920928955078125e-07|no|
|11|v7/v7ref84/0870|7.4778174277700948e-10|-7.4505805969238281e-08|no|
|13|v7/v7ref84/0872|4.1851167045896107e-07|1.1682510375976562e-05|yes|
|14|v7/v7ref84/0873|1.411865037320492e-06|6.5565109252929688e-06|yes|
|15|v7/v7ref84/0874|2.9140149347829766e-06|5.7816505432128906e-06|yes|
|17|v7/v7ref84/0876|0.0021954086967344195|0.021436166018247604|yes|
|18|v7/v7ref84/0877|0.00062693499351098995|0.013782620429992676|yes|
|19|v7/v7ref84/0878|0.002087482135432181|0.0073161125183105469|yes|
|21|v7/v7ref84/0880|0.001146260441515381|0.010964885354042053|yes|
|22|v7/v7ref84/0881|9.9635196967873263e-08|-1.0430812835693359e-07|no|
|23|v7/v7ref84/0882|0.00037862935093470589|-2.9802322387695312e-08|yes|
|24|v7/v7ref84/0883|0.00062694030989358007|0.013781249523162842|yes|
|25|v7/v7ref84/0884|8.9700544592813403e-08|-1.0430812835693359e-07|no|
|26|v7/v7ref84/0885|0.00062692853398442635|0.013782680034637451|yes|
|27|v7/v7ref84/0886|8.9199819740606867e-08|-9.6857547760009766e-08|no|
|29|v7/v7ref84/0891|1.2599691053712091e-13|0|no|
|30|v7/v7ref84/0892|8.292899231150379e-21|0|no|
|33|v7/v7ref84/0895|1.8757002000864206e-11|0|no|
|34|v7/v7ref84/0896|4.2618328874657885e-10|0|no|
|35|v7/v7ref84/0897|3.2905977508795869e-10|-9.3132257461547852e-10|no|
|38|v7/v7ref84/0900|-6.0905975748926089e-09|2.2351741790771484e-08|no|
|39|v7/v7ref84/0901|5.1787213978943258e-09|-5.9604644775390625e-08|no|
|41|v7/v7ref84/0903|2.0089404562489808e-07|8.106231689453125e-06|yes|
|42|v7/v7ref84/0904|1.146808696664964e-06|2.4586915969848633e-06|yes|
|43|v7/v7ref84/0905|2.4596125156080696e-06|6.6161155700683594e-06|yes|
|45|v7/v7ref84/0907|0.0018176443328394188|0.025174796581268311|yes|
|46|v7/v7ref84/0908|0.00055061308888050705|0.010304257273674011|yes|
|47|v7/v7ref84/0909|0.0017521246996381973|0.0060438215732574463|yes|
|49|v7/v7ref84/0911|0.00078768025361890107|0.0080740153789520264|yes|
|50|v7/v7ref84/0912|2.1047531289673446e-07|5.9604644775390625e-08|no|
|51|v7/v7ref84/0913|0.00015079386315895553|2.9802322387695312e-08|yes|
|52|v7/v7ref84/0914|0.00055060715668654855|0.010304078459739685|yes|
|53|v7/v7ref84/0915|2.3549352266274623e-07|5.9604644775390625e-08|no|
|54|v7/v7ref84/0916|0.00055060915826543014|0.010302752256393433|yes|
|55|v7/v7ref84/0917|1.9682532080870715e-07|5.9604644775390625e-08|no|
|57|v7/v7ref84/0922|3.175085885520739e-15|0|no|
|58|v7/v7ref84/0923|6.8460252064831061e-14|0|no|
|65|v7/v7ref84/0930|5.3416852863717723e-11|1.862645149230957e-09|no|
|66|v7/v7ref84/0931|2.1468431980059544e-10|2.9802322387695312e-08|no|
|69|v7/v7ref84/0934|5.4302287405972715e-09|-5.3644180297851562e-07|no|
|70|v7/v7ref84/0935|2.3157442257477814e-07|-1.2721866369247437e-06|no|
|71|v7/v7ref84/0936|6.285438738896313e-07|1.6093254089355469e-06|yes|
|73|v7/v7ref84/0938|0.00037651659840662983|0.0042983889579772949|yes|
|74|v7/v7ref84/0939|0.0001249651324291282|0.0016930103302001953|yes|
|75|v7/v7ref84/0940|0.00038763894492277495|0.00017139315605163574|yes|
|77|v7/v7ref84/0942|4.4683394868220809e-05|0|yes|
|78|v7/v7ref84/0943|4.6100960340855757e-09|2.9802322387695312e-08|no|
|79|v7/v7ref84/0944|2.0219178557510931e-06|0|yes|
|80|v7/v7ref84/0945|0.00012496215809091113|0.0016930103302001953|yes|
|81|v7/v7ref84/0946|4.4971753647427004e-09|0|no|
|82|v7/v7ref84/0947|5.0905439570399084e-05|0.00029736757278442383|yes|
|83|v7/v7ref84/0948|4.0722350005961694e-09|0|no|
|84|known930/main-r44100-immediate/grid_F0_C0_G1/probe.wav|7.1826559654156332e-18|0|no|
|85|known930/main-r44100-immediate/grid_F0_C0_G2/probe.wav|1.1174122101475325e-15|0|no|
|87|known930/main-r44100-delayed/grid_F0_C0_G1/probe.wav|4.8487793087822196e-18|0|no|
|88|known930/main-r44100-delayed/grid_F0_C0_G2/probe.wav|7.4801453433119906e-16|0|no|
|90|known930/main-r48000-immediate/grid_F0_C0_G1/probe.wav|4.243970888665032e-16|0|no|
|91|known930/main-r48000-immediate/grid_F0_C0_G2/probe.wav|6.5051300983106535e-14|0|no|
|92|known930/main-r48000-immediate/grid_F0_C0_G3/probe.wav|2.490276864927643e-18|0|no|
|93|known930/main-r48000-delayed/grid_F0_C0_G1/probe.wav|2.8414837219665181e-16|0|no|
|94|known930/main-r48000-delayed/grid_F0_C0_G2/probe.wav|4.3554061877662986e-14|0|no|
|95|known930/main-r48000-delayed/grid_F0_C0_G3/probe.wav|1.6686549060909717e-18|0|no|
|97|known930/main-r96000-immediate/grid_F0_C0_G2/probe.wav|1.3251635267668279e-13|0|no|
|98|known930/main-r96000-immediate/grid_F0_C0_G3/probe.wav|8.4747353991214414e-14|0|no|
|100|known930/main-r96000-delayed/grid_F0_C0_G2/probe.wav|8.872421207795175e-14|0|no|
|101|known930/main-r96000-delayed/grid_F0_C0_G3/probe.wav|5.6741242970446623e-14|0|no|
|102|prefix48/p0/A/all_neutral/probe.wav|1.1018242098796524e-15|0|no|
|103|prefix48/p256/A/all_neutral/probe.wav|1.1013325337235509e-15|0|no|
|104|prefix48/p8192/A/all_neutral/probe.wav|1.0864096362990002e-15|0|no|
|105|prefix48/p32768/A/all_neutral/probe.wav|1.0437790851404282e-15|0|no|
|106|prefix48/p44032/A/all_neutral/probe.wav|1.0258479766734835e-15|0|no|
|107|prefix48/p44288/A/all_neutral/probe.wav|1.0254511218853601e-15|0|no|
|108|prefix48/p65536/A/all_neutral/probe.wav|9.9403628949133751e-16|0|no|
|109|prefix48/p353024/A/all_neutral/probe.wav|7.3757966413873242e-16|0|no|
|110|factorial16/A/gain_held_0dB|0.0076479897246345442|0.32676100730895996|yes|
|111|factorial16/A/fatness_gain_held|0.0020810587715597833|0.066415637731552124|yes|
|113|factorial16/A/all_controls_held|7.3757966413873242e-16|0|no|
|114|benchmark/44100/F0_C0_G0|1.1174122101475325e-15|0|no|
|115|benchmark/44100/F0_C25_G0|-5.4248001875610357e-08|2.9802322387695312e-08|no|
|116|benchmark/44100/F0_C100_G0|0.012199591591513941|0.11133664846420288|yes|
|117|benchmark/44100/F50_C0_G0|2.2003792246309719e-14|0|no|
|118|benchmark/44100/F50_C25_G0|-1.2789883051898669e-07|2.0563602447509766e-06|yes|
|119|benchmark/44100/F50_C100_G0|0.016205333010588737|0.3352772444486618|yes|
|120|benchmark/44100/F100_C0_G0|4.2037282731044608e-15|0|no|
|121|benchmark/44100/F100_C25_G0|-6.0205559330241435e-08|8.6426734924316406e-06|yes|
|122|benchmark/44100/F100_C100_G0|0.021547973158617|0.53812309354543686|yes|
|123|benchmark/48000/F0_C0_G0|6.5051300983106535e-14|0|no|
|124|benchmark/48000/F0_C25_G0|1.7743660061805366e-07|2.4437904357910156e-06|yes|
|125|benchmark/48000/F0_C100_G0|0.0094664280725588728|0.078427910804748535|yes|
|126|benchmark/48000/F50_C0_G0|7.1343087712936386e-13|0|no|
|127|benchmark/48000/F50_C25_G0|-1.3921035479305276e-07|4.8279762268066406e-06|yes|
|128|benchmark/48000/F50_C100_G0|0.012689581853709572|0.22335046529769897|yes|
|129|benchmark/48000/F100_C0_G0|1.5146017523090733e-14|0|no|
|130|benchmark/48000/F100_C25_G0|-1.7799101061122832e-07|1.3709068298339844e-05|yes|
|131|benchmark/48000/F100_C100_G0|0.016983683840742871|0.41974435746669769|yes|
|132|benchmark/96000/F0_C0_G0|1.3251635267668279e-13|0|no|
|133|benchmark/96000/F0_C25_G0|4.6486127103055608e-08|5.6624412536621094e-07|no|
|134|benchmark/96000/F0_C100_G0|0.0015186694963797876|0.013221591711044312|yes|
|135|benchmark/96000/F50_C0_G0|6.0908205884354629e-14|0|no|
|136|benchmark/96000/F50_C25_G0|3.4440759492590511e-08|-1.9669532775878906e-06|no|
|137|benchmark/96000/F50_C100_G0|0.002398339577687863|0.038599193096160889|yes|
|138|benchmark/96000/F100_C0_G0|6.9401933583274349e-15|0|no|
|139|benchmark/96000/F100_C25_G0|4.4023376005383752e-08|5.6624412536621094e-07|no|
|140|benchmark/96000/F100_C100_G0|0.0032398167148859755|0.055100888013839722|yes|
|141|r44100/p256/F50_before1/expired_wake|4.6573553915779621e-15|0|no|
|143|r44100/p8192/F50_before1/expired_wake|3.7587087034409578e-21|0|no|
|146|r44100/p8192/F100_before65/continuous|3.2784101056451947e-15|0|no|
|148|r48000/p256/F100_before65/expired_wake|3.6809934305303757e-17|0|no|
|151|r48000/p8192/F100_before65/expired_wake|1.1136789190499541e-17|0|no|
|154|r96000/p256/F100_before65/expired_wake|6.5734203629906791e-16|0|no|
|155|r96000/p8192/F50_before1/expired_wake|3.2943228901087876e-18|0|no|
|156|r96000/p8192/F50_before1/continuous|3.1343038128905786e-13|0|no|
|157|r96000/p8192/F100_before65/expired_wake|3.9947401093141151e-14|0|no|
