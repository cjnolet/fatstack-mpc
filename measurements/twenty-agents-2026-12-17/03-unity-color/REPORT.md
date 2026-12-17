# Agent03: exact-unity Color kernel rejected by strict gate

One frozen candidate ports only later H2's `Biquad::processUnityAware` helper and Color dispatch at measured rates (`stage==2 && identifiedHpPair`) to exact current-main source bebedec73e662b133d753cf9fd158788d7734a311f5c66e1614b392fe77102dd. It preserves the identity subspace when coefficients and paired input/output histories match exactly; all other cases retain the inherited double kernel. Equations, coefficient scheduling, audio rounding, detector, Gain range and stage wake behavior are unchanged. No product, Git, device or reference was modified.

`FROZEN-BEFORE.json` pins the exact candidate, runner, controls, references, inputs and baseline caches before compilation or candidate audio. Native builds use the inherited clang O3, no-fast-math, no contraction recipe. All114 newly rendered H0 recordings reproduce prior minimal-wake/H1 cached audio word for word. Both outputs are finite. Full stereo NPY outputs are under audio/H0 and audio/H1; no gain fitting, alignment, normalization or trimming occurs.

The114 known selection records comprise broad84, static neutral Color/Fatness Gain18, neutral prefixes8 and factorial automation4. The factorial controls include Color return-to-zero at frames353055 and477827. This is reused known selection, not unseen reference validation. There is no claim of whole-plugin or wrapper validation.

Result: 39/114 complete records change; 75 stay word-exact to main. RMS improves14, regresses22, and stays equal78. Every per-record maximum remains unchanged. Full raw 1e-6 passes remain46/114; whole-record reference equality remains0/114. Mean record RMS changes0.0013314814737356443 →0.0013314814737309907 FS; worst raw maximum remains0.20731866359710693 FS. The strict per-record RMS nonregression gate fails despite tiny magnitudes. Do not promote this isolated patch under that gate.

Prior exact-unity reports were inspected at refinement-v8/unity-subspace/REPORT.md and unseen-unity-v028/REPORT.md. Those studies used a different scalar graph and explicitly tolerated small RMS increases in their aggregate gate. This experiment intentionally does not import that graph or relabel its stricter gate after seeing outputs. The mathematical identity helper does not close the existing large Color/dynamics errors here.

All raw metrics and regressions appear in RESULTS.json, SUMMARY.json and PER-RECORD.csv. Cohort/rate metrics follow; silence is included in these record counts (the broad cohort includes silence).

| Cohort | Rate | N | H0 RMS mean | H1 RMS mean | H0/H1 worst max | Pass H0/H1 |
|---|---:|---:|---:|---:|---:|---:|
| gain_held_automation4 | 44100 | 4 | 0.00024759427293484266 | 0.00024759427293482623 | 0.011732280254364014/0.011732280254364014 | 1/1 |
| neutral_prefix8 | 44100 | 8 | 9.9653365627663275e-09 | 9.9653365628379514e-09 | 5.9604644775390625e-08/5.9604644775390625e-08 | 8/8 |
| static_gain18 | 44100 | 6 | 4.7524903166316975e-06 | 4.7524902439398518e-06 | 7.3194503784179688e-05/7.3194503784179688e-05 | 4/4 |
| static_gain18 | 48000 | 6 | 4.744809603593256e-06 | 4.7448096035949924e-06 | 7.4207782745361328e-05/7.4207782745361328e-05 | 4/4 |
| static_gain18 | 96000 | 6 | 4.7589671441741702e-06 | 4.758967133658401e-06 | 7.4863433837890625e-05/7.4863433837890625e-05 | 4/4 |
| v7_broad84 | 44100 | 28 | 0.00099190237825912261 | 0.00099190237825909594 | 0.04855123907327652/0.04855123907327652 | 7/7 |
| v7_broad84 | 48000 | 28 | 0.00068935283983096959 | 0.00068935283982652674 | 0.047559171915054321/0.047559171915054321 | 9/9 |
| v7_broad84 | 96000 | 28 | 0.0037013481243758084 | 0.0037013481243791625 | 0.20731866359710693/0.20731866359710693 | 9/9 |

Every strict regression is retained below. Peak delta is zero for each.

| Record | Rate | H0 RMS FS | H1 RMS FS | RMS increase FS |
|---|---:|---:|---:|---:|
| v7/v7ref84/0922 | 96000 | 3.6721562783125903e-09 | 3.6721566675179975e-09 | 3.8920540728461603e-16 |
| v7/v7ref84/0923 | 96000 | 3.4676827169734792e-09 | 3.467756596605775e-09 | 7.38796322957773e-14 |
| v7/v7ref84/0924 | 96000 | 1.3555322432949502e-08 | 1.3555342080888673e-08 | 1.9647939170967283e-14 |
| known930/main-r44100-immediate/grid_F0_C0_G1/probe.wav | 44100 | 1.5442031087414661e-09 | 1.5442031160281828e-09 | 7.2867167340408761e-18 |
| known930/main-r44100-delayed/grid_F0_C0_G1/probe.wav | 44100 | 1.0250624114820578e-09 | 1.0250624164010852e-09 | 4.9190274155081324e-18 |
| known930/main-r48000-immediate/grid_F0_C0_G1/probe.wav | 48000 | 1.5414725124364879e-09 | 1.5414725141775093e-09 | 1.7410214223656327e-18 |
| known930/main-r48000-immediate/grid_F0_C0_G2/probe.wav | 48000 | 1.0854804356225088e-08 | 1.0854804359227302e-08 | 3.0022139829530365e-18 |
| known930/main-r48000-immediate/grid_F0_C0_G3/probe.wav | 48000 | 1.7039581424985544e-05 | 1.7039581424987041e-05 | 1.497554250745603e-18 |
| known930/main-r48000-delayed/grid_F0_C0_G1/probe.wav | 48000 | 1.0320681191015274e-09 | 1.0320681202672009e-09 | 1.1656734657625367e-18 |
| known930/main-r48000-delayed/grid_F0_C0_G2/probe.wav | 48000 | 7.2676612681655113e-09 | 7.2676612701755974e-09 | 2.0100861116314221e-18 |
| known930/main-r48000-delayed/grid_F0_C0_G3/probe.wav | 48000 | 1.1408580190318062e-05 | 1.1408580190319067e-05 | 1.0045810754436002e-18 |
| known930/main-r96000-immediate/grid_F0_C0_G2/probe.wav | 96000 | 1.0797631519571891e-08 | 1.0797656226779072e-08 | 2.4707207181265627e-14 |
| known930/main-r96000-delayed/grid_F0_C0_G2/probe.wav | 96000 | 7.229382106524306e-09 | 7.2293986488411268e-09 | 1.6542316820874027e-14 |
| prefix48/p0/A/all_neutral/probe.wav | 44100 | 1.0822766527687501e-08 | 1.082276652776529e-08 | 7.7789719165711829e-20 |
| prefix48/p256/A/all_neutral/probe.wav | 44100 | 1.081793699022603e-08 | 1.0817936990303783e-08 | 7.7753323218759495e-20 |
| prefix48/p8192/A/all_neutral/probe.wav | 44100 | 1.0671355514954273e-08 | 1.0671355515030973e-08 | 7.6699495118366938e-20 |
| prefix48/p32768/A/all_neutral/probe.wav | 44100 | 1.025261312339642e-08 | 1.0252613123470108e-08 | 7.3688557688673917e-20 |
| prefix48/p44032/A/all_neutral/probe.wav | 44100 | 1.0076483197559019e-08 | 1.0076483197631442e-08 | 7.2422971351467785e-20 |
| prefix48/p44288/A/all_neutral/probe.wav | 44100 | 1.0072585067462507e-08 | 1.0072585067534903e-08 | 7.2396501571866088e-20 |
| prefix48/p65536/A/all_neutral/probe.wav | 44100 | 9.764010074453017e-09 | 9.764010074523195e-09 | 7.0178003168998868e-20 |
| prefix48/p353024/A/all_neutral/probe.wav | 44100 | 7.2449420063918498e-09 | 7.2449420064439225e-09 | 5.2072673921438198e-20 |
| factorial16/A/all_controls_held | 44100 | 7.2449420063918498e-09 | 7.2449420064439225e-09 | 5.2072673921438198e-20 |
