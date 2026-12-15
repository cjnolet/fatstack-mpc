# Fixed Color feedthrough boundary study

The fixed 140-recording public-reference experiment is complete. The up transition failed isolation and cannot support an isolated Color feedthrough conclusion. The down transition passes the preregistered causal checks and provides a bounded observation of where its per-sample feedthrough increment changes. No candidate, target formula, bandwidth, coefficient model, product, installation, Git, or device change was made.

The initial `DECLARATION.json` records feasibility-only status at its creation. The subsequent `EXECUTION-LOCK.json` pins the runner, all 70 new float32 input WAVs, two public parameter plans, existing supporting evidence, reference-binary hash and explicit diagnostic predictions before any new reference audio. Both files are retained. The unchanged c6f candidate snapshot is included in that lock. `FROZEN-AFTER.json` confirms all dependencies remained unchanged.

At 96 kHz/block128, separate Color .11→1 and 1→.11 histories receive their event at frame288000 (3 seconds, global phase0 modulo32). The right channel uses the fixed .25-second prime then raw9.8e-6 guard, switching40↔6720Hz at the event. Each history is measured at the known exact public quarter/eighth Gain bins. New independent instances receive zero or a signed2^-17 left impulse at offsets -1,0,1,2,30,31,32,33,34,62,63,64,65,94,95,96,97. Complete raw recordings, failures and all control outputs are preserved. There was no postaudio guard adjustment or expansion.

| Causal check | Up .11→1 | Down 1→.11 |
|---|---:|---:|
| Exact right quarter/eighth scaling after settling | **Fail** | Pass |
| Quarter stereo peak after settling | 9.799996405490674e-6 | 6.15389626545948e-6 |
| Longest inferred quiet run after prime, frames | 94,144 | 485 |
| Longest inferred quiet run after settling, frames | 128 | 485 |
| Right raw bits unchanged by every left probe | Pass | Pass |
| Largest left difference after4/8 rescaling, FS | **3.0517578125004e-5** | 0 |
| All sign/scalar direct float bits agree | **Fail** | Pass |

Both peaks are below the established9.999959729611874e-6 threshold, but headroom alone does not establish isolation. The up scalar failures invalidate its isolated b0 trajectory; its reported raw estimates and diagnostic fields are retained solely as failed-control evidence. No hidden cause is uniquely established, and no isolated update law is inferred for that direction.

For the down transition, all four sign/scalar estimates and the signed-odd estimate corroborate each direct float32 value below:

| Event offset | Direct b0 bits | Direct b0 |
|---:|---:|---:|
| -1 | 1067434512 | 1.2481098175048828 |
| 0 | 1067434512 | 1.2481098175048828 |
| 1 | 1067434386 | 1.2480947971343994 |
| 2 | 1067434260 | 1.248079776763916 |
| 30 | 1067430732 | 1.2476592063903809 |
| 31 | 1067430606 | 1.2476441860198975 |
| 32 | 1067430480 | 1.247629165649414 |
| 33 | 1067426605 | 1.2471672296524048 |
| 34 | 1067422730 | 1.2467052936553955 |
| 62 | 1067314230 | 1.2337710857391357 |
| 63 | 1067310355 | 1.2333091497421265 |
| 64 | 1067306480 | 1.2328472137451172 |
| 65 | 1067302851 | 1.2324146032333374 |
| 94 | 1067197610 | 1.2198688983917236 |
| 95 | 1067193981 | 1.2194362878799438 |
| 96 | 1067190352 | 1.219003677368164 |
| 97 | 1067186954 | 1.2185986042022705 |

At every measured adjacent pair ending at offsets1,2,31,32, the down increment is -126 float-bit steps. At33,34,63,64 it is -3875; at65,95,96 it is -3629; at97 it is -3398. Thus the newly observed increment takes effect after the nominal boundary sample: changes are seen at33,65,97. The predeclared phase1 grouping is compatible with a constant integer increment in each populated32-sample group; phase0 and held32 diagnostics fail. This is a single rate/event-phase/direction/history, with sparse neighborhoods. It does not distinguish all accumulation/FMA/interpolation alternatives or determine a general coefficient target or update law. Because the up direction failed isolation, no two-direction isolated model is selected.

`RESULTS.json` retains all causal gates, every individual sign/scalar estimate, fixed diagnostics, and all140 raw-audio/WAV SHA256 values. `B0-TRAJECTORY.csv` contains the compact per-offset observations, including the invalid up values with failed corroboration flags. `RENDER-PROVENANCE.json` pins commands, return codes and complete rendered files. `FINAL-EVIDENCE-HASHES.json` also pins this completed report.

Recheck existing audio without generating new recordings:

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python measurements/refinement-v6-2026-12-15/color-b0-boundaries/run.py analyze
```
