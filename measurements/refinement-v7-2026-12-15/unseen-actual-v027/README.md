# Independent actual VST3 v0.2.7 validation

The frozen v0.2.7 universal VST3 passes both preregistered gates in this new cohort. All93 Apple Silicon recordings match v0.2.6 Apple Silicon raw audio bit for bit. All93 Intel recordings match the new Apple Silicon recordings bit for bit, across27,992,442 raw channel samples. The previous Intel build matched Apple Silicon in34/93 recordings and differed by up to1.245737075805664e-5FS. This is a measured architecture-consistency improvement; the Apple Silicon reference error is unchanged.

Sausage Fattener sample accuracy remains incomplete: only7/66 audio conditions with a reference recording pass the1e-6FS maximum-error threshold. The largest reference error is .20731866359710693FS. No perceptual test was performed, and equality between our architectures does not establish equality to the reference plugin.

## Preparation, artifact lock and scope

The exact inputs, plans, seed2026121577, reporting rules, acceptance criteria and frozen ced2fbc metadata207 source were pinned in `INPUTS-LOCK.json` before plugin outputs. `FROZEN-BEFORE.json` then pinned the actual signed new bundle, old bundle, host and reference-binary hash before any role rendered. `ARTIFACT-METADATA-LOCK.json` separately pins both releases' source/hash metadata at that same stage. There was no audio fitting or model/source/parameter-plan change after the locks.

New actual bundle: `dist/0.2.7/FATSTACK.vst3`; executable SHA256 `56b19f3d84766a15e8809a541e651f0acbbf3c98674226fd660adcd4adb6ad12`. Its processing source is `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`, with desktop mapping source `9dfd6ca5538d1c3bfdd1eb94b2cdb39c750ffb99ab66ad951955ffafdc12fcc7`. The old executable SHA256 is `0a162d987e0995a6db562529514728681937e189944463c2c4b5874569120e24`.

Each input lasts `round(2.4*sampleRate)+17` frames. The three new audio families are independent stereo white noise with level changes, a synthetic bus with a .391–1.741-second quiet interval and renewed excitation after1.749 seconds, and a logarithmic chirp from20Hz to `min(.475*sampleRate,23000Hz)`. White noise spans the full sampled band. A separate digital-silence input is retained. The rates are44.1,48 and96kHz.

- Main: six Output0 settings × four probes × three rates, block128 =72 recordings per role:54 audio and18 silence controls.
- Odd subset: two existing settings on the existing bus input, block63/65 at three rates =12 additional host conditions. These reuse main waveforms and are not an independent waveform dataset.
- Output mapping: three arbitrary Output normalized settings on the bus at three rates =9 additional product conditions. These have architecture/preservation comparisons only and no reference-accuracy claim.

The six main settings include F0/C0/G0, Color.019/.089/.37/.73 off-grid cases, and combined automation at frames1,31,63,64,65 plus four later fixed positions. Exact plans, including all Fatness and Gain values, are retained. Each Output0 reference setting uses its own correct public parameter IDs; FATSTACK uses its named parameters and unchanged nominal Output0 anchor. Arbitrary Output cases are excluded from the reference plans.

Five roles rendered through the same frozen public generic host: reference ARM, old ARM, old Intel, new ARM and new Intel. Architectures were explicitly selected with `/usr/bin/arch`; no plugin was rebuilt by this test. Reference has84 recordings; each product role has93, giving456 actual plugin recordings overall. Shared output parents were created before concurrent jobs.

## Gain mapping and public metadata

Gain uses the stated72dB reference linear range and48dB FATSTACK range. Before audio, each chosen nominal off-grid Gain was assigned the nearest common float32 decoded value in a fixed±16-ULP neighborhood of each public normalized control. The FATSTACK calculation includes the JUCE plain conversion and existing SDK plain-to-normalized roundtrip. All matches were found within two normalized-word steps; no fallback or alternate nominal value was needed.

These controls are **matched under the stated linear float mapping formula**. The proprietary reference's internal plain state is opaque and is not claimed to have been observed. `GAIN-MAPPING.json` records the nominal requested dB, both normalized values/words, formula-matched decoded float, FATSTACK initial plain and SDK roundtrip. `PARAMETER-METADATA.json` records the literal host-reported public initial values and text for every actual manifest. No measured audio gain or output scale was fitted.

## Complete raw architecture results

| Comparison | Recordings | Bitwise equal | Largest raw difference FS | Differing raw samples |
|---|---:|---:|---:|---:|
| New ARM versus old ARM | 93 | 93 | 0 | 0 |
| Old Intel versus old ARM | 93 | 34 | 1.245737075805664e-5 | 669,973 |
| New Intel versus new ARM | 93 | 93 | 0 | 0 |

The old Intel equality counts are28/72 main,6/12 odd and0/9 Output-mapping conditions. Its largest discrepancy occurs at96kHz/block128 in the combined-events log chirp. The new build matches in every subgroup. This result is limited to the frozen cohort; earlier legacy research retains a separate one-word platform-libm difference and must not be erased by this cohort's exact result.

## Remaining raw reference errors

The following table includes66 audio conditions from main+odd, with22 per rate. Odd conditions reuse main inputs. Silence is excluded here and remains separately reported in `REFERENCE-SUMMARY.csv`. New ARM, old ARM and new Intel all have identical raw audio and therefore identical reference metrics.

| Rate | Audio conditions | Old Intel mean recording RMS | New Intel / ARM mean RMS | Largest raw error FS | Pass1e-6 |
|---:|---:|---:|---:|---:|---:|
| 44,100 | 22 | .0012624212086934288 | .001262421007807082 | .04855123907327652 | 1 |
| 48,000 | 22 | .0008773581597848701 | .0008773583069816189 | .04755917191505432 | 3 |
| 96,000 | 22 | .004710806703769891 | .004710806720715014 | .20731866359710693 | 3 |

Relative to the old Intel build, new Intel RMS error improves in32/66 audio conditions, regresses in16 and is unchanged in18. Every per-condition maximum error and every1e-6 pass result remains unchanged. Mean RMS at48/96kHz increases very slightly when old architecture-dependent error no longer happens to cancel part of the larger model error. Consequently, this release must not be presented as a uniform reference-accuracy improvement. Its validated change is preserving ARM output while removing the tested Intel discrepancies.

Every primary metric includes the complete raw stereo recording, startup, event boundaries, quiet interval and reentry. There is no alignment, gain fit, latency shift, startup removal or output normalization. `RESULTS.json` preserves every reference and architecture error, raw audio SHA256 and failed threshold. `REFERENCE-SUMMARY.csv` separates main/odd/rate/audio/silence and every product role.

`audit.py` independently rereads all456 WAVs, verifies every pinned artifact and recorded output hash, checks actual plugin versions and paths, and recomputes all615 raw error comparisons. `INDEPENDENT-AUDIT.json` records that verification. `FROZEN-AFTER.json` confirms unchanged dependencies. No product, Git, installation or device change was made by this validation task. Separate prior static/spectrum replays are owned by `prior-static-v027` and are not counted as new reference data here.

Reanalyse existing audio without new renders:

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python measurements/refinement-v7-2026-12-15/unseen-actual-v027/run.py analyze
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python measurements/refinement-v7-2026-12-15/unseen-actual-v027/audit.py
```
