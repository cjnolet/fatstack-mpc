# Actual 0.2.7 ARM preservation on 428 prior conditions

All 428 complete actual ARM recordings from the frozen 0.2.7 VST3 reproduce their prior actual 0.2.6 ARM audio byte for byte. All 455,264,250 channel samples match, including startup, silence, events, settling and final tails. No alignment, gain fitting, sample removal or numerical tolerance was used for this preservation gate.

| Reused cohort | Exact recordings | Channel samples | Maximum difference FS |
|---|---:|---:|---:|
| All-four-control static histories, three rates | 72/72 | 218,950,848 | 0 |
| Color histories, 96 kHz, full/half input | 32/32 | 148,992,000 | 0 |
| V6 fresh/automation/odd-block cases | 243/243 | 46,689,048 | 0 |
| V6 warm full-spectrum cases | 81/81 | 40,632,354 | 0 |

The actual universal plugin is `dist/0.2.7/FATSTACK.vst3`, executable SHA-256 `56b19f3d84766a15e8809a541e651f0acbbf3c98674226fd660adcd4adb6ad12`. The tested candidate core is `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`, desktop source `9dfd6ca5538d1c3bfdd1eb94b2cdb39c750ffb99ab66ad951955ffafdc12fcc7`. Every render explicitly selects `/usr/bin/arch -arm64` with the unchanged frozen universal host, SHA-256 `245ccd388752bd79bbe64f10119592878f562d112175e264897fb1668b3ab341`.

`FROZEN-BEFORE.json` was written before any new output. It pins all old goldens against their earlier provenance, exact existing input files/plans, host, current candidate/source metadata and every new bundle file. Each cohort receives hash checks before and after rendering. `RENDER-PROVENANCE.json` retains all 16 exact commands, return codes and output hashes. Controls, automation events, sample rates, blocks and warmup values also match the prior case manifests. Spectrum uses the original complete one-cycle warmup; other cohorts use zero warmup.

All 216 static windows were recomputed, including the 162 meaningful nonstatic comparisons. Their raw maximum/RMS metrics equal the prior report exactly; every meaningful window retains its declared maximum-error criterion of 1e-6 FS. The worst remains 2.9802322387695312e-8 FS. All 96 Color history windows likewise retain exactly the prior raw maximum/RMS metrics.

The static contract compares different histories at the same absolute input time. The earlier within-history temporal evolution is also preserved by complete audio equality. These results do not establish general periodic time invariance, all-control mathematical history independence, audibility or exact Sausage Fattener identity. They establish preservation on these exact prior ARM conditions; fresh independent controls and Intel validation are separate evidence.

No new reference audio, input, plan, model fitting, product source change, installation, restart or Git mutation occurred in this replay task. Generated WAVs remain local; the text handoff contains the runner, locks, reports, hashes, logs and case manifests.
