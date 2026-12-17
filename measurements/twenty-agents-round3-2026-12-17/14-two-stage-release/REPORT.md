# 14 — two-stage detector release: rejected

Tested the assigned fixed two-stage amplitude detector on all 159 known shared records. The first envelope retains original linked stereo peak and asymmetric attack/release. The second tracks the first instantly upward and uses original release downward; compression ratio uses the second. Both initialize to zero. No coefficients were fitted, and no post-result revision was made. The exact three source changes appear in `trial/H1.patch`; controls, makeup, limiter, gates, short-initial-silence/long-idle helpers and parameter contract are unchanged.

Prior scope: both earlier twenty-worker tables were reviewed. The older `model-v2-2026-12-14/model/iteration2` README and `tools/research_model_refine_v2.py` describe related rejected fitted Python families: symmetric squared-energy integration before asymmetric squared or amplitude envelopes; squared envelope followed by smoothed gain; integrated power followed by level-dependent smoothed gain. They did not test this fixed amplitude-envelope cascade with instantaneous second attack and the existing release. This experiment therefore retained the assigned hypothesis.

| Full raw stereo metric | Result |
| --- | ---: |
| Records / exact current H0 goldens | 159 / 159 |
| Finite native H0 and H1 | All |
| RMS improved / regressed / equal | 0 / 81 / 78 |
| Peak regressed | 81 |
| Existing 1e-6 peak passes H0 → H1 | 53 → 53 |
| Strict failed records | 81 |
| Engineering failed records (>1e-6 FS increase or lost pass) | 81 |
| Nonsilent meaningful simultaneous ≥1% RMS and peak improvement | 0 |
| Exact-silence H0/H1 controls | 18 / 18 preserved |
| Maximum RMS-error increase | 0.1311887775693362 FS |
| Maximum peak-error increase | 0.6986188590526581 FS |

Both strict and prospective engineering screens fail. At index 24, `v7/v7ref84/0883`, RMS error rises from 0.000005006832930355749 to 0.13119378440226656 FS and peak error from 0.0003806948661804199 to 0.5988465249538422 FS. Retaining a second release state substantially worsens these recordings. No promotion is warranted.

`run.py`, `CANDIDATE.cpp`, and `PROTOCOL.json` were SHA256-frozen in `OUTER-FROZEN-BEFORE.json` before the trial. `trial/FROZEN-BEFORE.json` prospectively locks runner, source, bridge, SDK headers, dataset records, inputs, references, goldens and build inputs. Frozen hashes were rechecked after execution. Native strict clang commands and dylib hashes are in `trial/BUILD.json`, compile logs and private copied sources under `trial/build/H0` and `trial/build/H1`. `trial/RECORDS.json` supplies exact ordered cases; `trial/RESULTS.json` supplies every indexed score and raw audio hash. `ALL-STRICT-FAILURES.json` and `ALL-ENGINEERING-FAILURES.json` retain complete failures; `SCREENS.json` and `trial/SUMMARY.json` give machine-readable decisions.

All 318 complete native arrays are retained losslessly at `trial/audio/{H0,H1}/000.npy.gz` through `158.npy.gz`, hard-linked into content-addressed shared storage using `shared/runner_store.py`. No cropping, alignment, normalization, fitted gain, or reserved data was used. Primary scores include startup, automation, silence and tails. This is known selection/regression evidence, not fresh validation. Full wrapper/MPC parity and CPU testing were not pursued for this rejected candidate. Product sources, Git, reference installation and device state were not changed.
