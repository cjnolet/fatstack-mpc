# Experiment 06: Color -> HP1 -> HP2

Rejected on the frozen strict shared159 selection/regression screen. H1 improved RMS on 25 records, worsened RMS on 111, and worsened peak on 65. The remaining 23 RMS results tied. 48/159 records met both raw metric nonregression requirements. All 159 H0 goldens were bit exact and all H0/H1 samples were finite. Both models passed the 1e-6 FS peak threshold on 53 records, with no lost passes. Outputs changed on 139 records. No source revision or additional candidate was tried.

The only patch changes filter traversal to the indexed order `{2,0,1}`, preserving role indices HP1=0, HP2=1, Color=2. The HP coefficients, measured HP ramp states, filter states, activity gates and their begin/end operations remain indexed by original role. Control clocks, startup preparation, compressor/gain logic and all shortwake helpers remain intact. Consequently, each role's input signal changes as intended by the physical cascade hypothesis, and its activity gate responds to that new input. This is not an accidental exchange of state roles.

The previous20 EXPERIMENT-TABLE was reviewed before implementation. Its Color arithmetic, HP rate warp and shortwake tests did not test this order. This candidate is distinct from agent05's HP1 -> Color -> HP2.

## Concrete failures

Values are complete unaligned, unnormalized raw output errors against licensed references.

| Record | H0 RMS FS | H1 RMS FS | H0 peak FS | H1 peak FS |
| --- | ---: | ---: | ---: | ---: |
| benchmark/44100/F100_C25_G0 | 0.0001452318704 | 0.002697224638 | 0.01307588816 | 0.1765559316 |
| benchmark/44100/F50_C25_G0 | 0.00007703765370 | 0.001626112964 | 0.003130465746 | 0.07893252373 |
| v7/v7ref84/0874 | 0.0003074601605 | 0.001742425600 | 0.001928985119 | 0.04525399208 |

All failures remain in trial/RESULTS.json and complete native float32 outputs are retained under trial/audio/H0 and trial/audio/H1 (000.npy through 158.npy for each).

## Reproduction and provenance

Executed successfully:

```sh
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' fatstack-twenty-round2-20261217/06-color-hp-hp/run.py
```

`run.py` invokes the unchanged shared runner. Before either build or candidate output, the runner froze the exact H0/H1 sources, patch, protocol, records, shared runner/bridge/header, SDK headers and all input/reference/current golden file hashes in trial/FROZEN-BEFORE.json. The launcher itself is retained in this folder; it is not separately listed in the runner's freeze manifest. Exact clang commands, strict floating point flags and output library hashes are retained in trial/BUILD.json; compiler logs in trial/build/{H0,H1}/compile.log. The full candidate patch is trial/H1.patch. The acceptance gate was frozen in trial/PROTOCOL.json before output and rejected any individual full RMS or peak regression.

SHA256:

- H0.cpp: c655edd3a7a0c4687ef8408e7b8e6c51e4543b8b76605ec5af94f9e021452be6
- H1.cpp: 79a6de3cbf257929d1797126fd28f0cbcf0797b4e9d8e96e7f2c170deb229ea5
- PROTOCOL.json: 81ce1f3f59b439aa0641c6eec6bcd067f02812c5a5afd59ccf5a16e558085fb0
- RECORDS.json: b861ddd2a26cbbd0f95f185dd08e432fa8aee2d3a51e0cd61d92acb960b43a30
- FROZEN-BEFORE.json: 4f5923d3d695c13a2c2436123636af0619b12fab3dc37398f37c331f08de08c2

These 159 records are reused selection/regression controls, not independent unseen validation. No fitting, gain corrections, alignment, trimming, external source changes or proprietary inspection was performed. The observed failures reject automatic promotion of this exact order while leaving other physical model hypotheses unresolved.
