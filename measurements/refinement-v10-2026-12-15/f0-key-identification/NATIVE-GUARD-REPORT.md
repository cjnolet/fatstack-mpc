# F0/C0 key identification: native instrument rejected

The frozen native preparation fails its complete-record low-companion headroom guard at 44.1 kHz. Both Gain0 and Gain+36 low companions reach the modeled limiter ceiling, 0.9885520935058594 FS, rather than staying below 0.4 FS. Execution stopped before any actual ARM H2 or reference render. There is no actual/native parity result, reference accuracy result, conditional scalar query analysis, fit or candidate promotion from this study.

All twelve native predictions were generated once and locked before the guard was checked. They remain intact, including both failures. No waveform, source, criterion or output was changed, rerendered or relaxed.

## Frozen execution

Root approved the prepared study through ROOT-GO.json, binding FROZEN-BEFORE.json SHA-256 `28fa04338b192e344f2c12b110f6c2234a6a4fa27bc58268ed57dafff0848d2c`. The unchanged native H2 predictor/source and twelve deterministic input conditions use F0/C0, fixed Gain0/+36, rounded eight-second zero prefixes, two live seconds and quarter-second zero tails.

The executed command was `driver.py native` with the existing SDK Python environment at `/Users/cnolet/Documents/New project 2/FATSTACK-build/mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python`. It returned exit1 at the declared assertion:

```text
AssertionError: Native instrument guard failure: stop before actual
```

NATIVE-PREDICTIONS-FROZEN.json contains all twelve output hashes, raw audio hashes and all guard results. NATIVE-FAILURE.json preserves the assertion and inventories all existing outputs.

## Native guard findings

| Pair | Low complete stereo peak FS | Strong complete left peak FS | Low left minimum denominator FS | All guards |
| --- | ---: | ---: | ---: | --- |
| 44.1k Gain0 | .9885520935058594 | .2064475119113922 | .0010896277381107211 | **Fail** |
| 44.1k Gain+36 | .9885520935058594 | .20352891087532043 | .0010742231970652938 | **Fail** |
| 48k Gain0 | .07112143933773041 | .001111556077376008 | .001089280704036355 | Pass |
| 48k Gain+36 | .07011597603559494 | .0010958417551591992 | .0010738811688497663 | Pass |
| 96k Gain0 | .07066125422716141 | .0011036413488909602 | .0010916468454524875 | Pass |
| 96k Gain+36 | .06966229528188705 | .001088038901798427 | .0010762140154838562 | Pass |

Only the low complete stereo peak guard fails, in the two 44.1k pairs. Every pair passes strong-left peak below.8 FS and low-left denominator above1e-6 FS. All twelve declared settled scaling windows pass literal strong-right=32×low-right and strong-left=low-left checks.

The first modeled low-companion ceiling sample is original frame353086, right channel, in both 44.1k Gain cases. This is live frame62, approximately1.405896ms after the zero prefix. Gain0 has761 frames with at least one channel at or above.4FS, spanning live frames37–797. Gain+36 has760, spanning live frames38–797.

The later live.3–2s low-companion peaks are .07120499759912491FS and .07019834965467453FS, respectively. These are descriptive failure-localization numbers. They do not replace the frozen complete-record guard or permit trimming the startup. The native failure concerns this complete instrument, not a new observation of proprietary reference behavior.

## Integrity and scope

A read-only closeout rechecked all87 frozen dependencies, all twelve native output hashes/raw audio hashes, declared shapes/rates and finite float32 stereo values. They all match. The twelve outputs contain15,425,992 channel words. No actualH2 or reference output directory exists.

| Artifact | SHA-256 |
| --- | --- |
| ROOT-GO.json | `91dd6e16b0474fbc2e992282aff647a85bbc39cf532a535995af6bd1a5c1c9e0` |
| NATIVE-PREDICTIONS-FROZEN.json | `8e23ea5c9a276cb7efbfb715d68f0f140ca3bf4a97c1207cebba5439a985e5d7` |
| NATIVE-FAILURE.json | `aeb2c47cd4d188731ef6f8cdd44f7041f92b1f7d55d85e775f67cdcb596c7dc4` |

The initial four pair passes do not authorize a partial actual/reference run under this failed twelve-condition freeze. A revised instrument would require a new declaration and output directory; these inputs, thresholds and failed outputs stay preserved.

No actual plugin/reference was loaded in this run. No new build, product source/UI change, Git action, network work, MPC operation, fit or promotion occurred.

