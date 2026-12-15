# Rejected bounded inverse-HP instrument preparation

The declared owned-model preparation fails. No reference plugin was loaded, no reference output was rendered, and no plugin parameter plan was created. Bounds were not relaxed.

`PREPARATION-BEFORE.json` pins the public reconstructed 96 kHz two-stage float DFI/FMA generator and fixed construction: 144,017 samples, 8,192 natural-carrier prefix samples, then target alternating ±2^-4 with two declared amplitude changes. A separate quiet target is ±2^-12. Each desired output uses the algebraic inverse as a float starting point, followed by a fixed ±128 adjacent-word search through the exact owned forward kernels. Key B would be the exact 2× scaling of key A.

The construction requires modeled target error at most one ULP and key-B input peak at most .35 FS before any actual plugin render. A future actual F0 reference would additionally have to show magnitude variation at most four ULP. The preparation already fails the first two gates:

| Owned model target | Input peak FS | Worst modeled target error ULP | Exact target frames after prefix |
| --- | ---: | ---: | ---: |
| Key A | 723.390137 | 10,906 | 2,080/135,825 |
| Quiet witness | 3.18274641 | 5,456 | 2,078/135,825 |

The implied key-B peak exceeds 1,446 FS. Large inverse-state growth and float quantization defeat this bounded local recurrence. Cascaded high-pass DC zeros make a long flat-output inverse ill conditioned; the result rejects this construction rather than proving that no other finite instrument can work. No target waveform or bound was adjusted after observing the result.

`generate.cpp`, compiler log, declaration, result statistics and final audit are source/text evidence. Modeled input/output NPY arrays and the generator dylib remain local and are hashed. These arrays were never packaged as playable probes or sent to a plugin/device. The subsequent ordinary-carrier model check is separate under `../natural-carrier-check/` and uses no inverse.
