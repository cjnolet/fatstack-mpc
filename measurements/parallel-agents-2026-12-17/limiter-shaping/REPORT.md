# Float32 limiter arithmetic experiment

**Rejected; no production change.** The complete six-record screen found no improvement. All six freshly compiled H2 baselines exactly reproduce accepted cached audio words, and all candidate outputs are finite.

The candidate evaluates limiter knee start/span, argument and the existing 4,096-interval linear tanh-table interpolation with Float32 arithmetic and explicit Float32 FMA. It retains the knee smoother, ceiling, table grid, clipping law, upstream DSP, clocks and other paths. This is distinct from the analytical Double tanh replacement rejected in iteration8; that old hypothesis was reviewed and not rerun.

The fixed known-data screen uses six96kHz immediate-start, Gain1 records at Color25/100 and Fatness0/50/100. These are reused selection records. Primary measurements retain every original stereo sample, including startup and tail, without alignment, normalization, fitted gain, compensation or trimming. Post100ms values in JSON are diagnostics only.

| Case | H2 RMS FS | Candidate RMS FS | H2 max FS | Candidate max FS |
| --- | ---: | ---: | ---: | ---: |
| grid_F0_C1_G4 | 0.0076469788902913 | 0.0076469788956182 | 0.055833697319 | 0.055833697319 |
| grid_F2_C1_G4 | 0.010526717170491 | 0.01052671717907 | 0.088911652565 | 0.088911652565 |
| grid_F4_C1_G4 | 0.014240506440888 | 0.014240506461835 | 0.116742864251 | 0.116742864251 |
| grid_F0_C4_G4 | 1.7103531864489e-05 | 1.7103531864489e-05 | 0.000101149082184 | 0.000101149082184 |
| grid_F2_C4_G4 | 4.1870642326495e-06 | 4.1870642326495e-06 | 6.75916671753e-05 | 6.75916671753e-05 |
| grid_F4_C4_G4 | 5.6153357540741e-06 | 5.6153357928562e-06 | 0.000102818012238 | 0.000102818012238 |

Four RMS scores regress by tiny amounts; two are unchanged. All six maximum errors and all tolerance-pass results are unchanged (0/6 pass1e-6FS). The three Color25 RMS errors become slightly worse, rather than meeting the frozen1% improvement requirement. At full Color the hard-clip endpoint makes two records word-identical to H2; startup knee smoothing permits tiny differences in the remaining record. No practical sonic gain is demonstrated.

The screen requires >=1% complete peak/RMS improvement on all three Color25 targets and no complete peak/RMS or numeric-pass regression anywhere. It fails. No broader validation, listening equivalence, release, deployment, proprietary-state identification or production readiness is claimed.

## Reproduction and evidence

Use the existing Python with NumPy/SciPy:

```sh
cd '/Users/cnolet/Documents/New project 2'
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' -B fatstack-parallel-20261217/limiter-shaping/run.py build
'/Users/cnolet/Documents/New project 2/focus-dynamics-mpc/.venv/bin/python' -B fatstack-parallel-20261217/limiter-shaping/run.py evaluate
```

`prepare` is deliberately one-shot; its source/protocol/data freeze exists already. `run.py`, `H1.patch`, `PROTOCOL.json`, `FROZEN-BEFORE.json`, `BUILD.json`, `RESULTS.json`, `execution.log` and the12full WAVs preserve source, compiler recipe, input/reference/cache pins, all metrics and outputs. SHA256 candidate: `2e194d98fdc22f7a85bd6099e46e842bb8a4f4fcb3c0e0203062c5552f18d681`. H2 source: `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`.

The first shell command timed out after1second during preparation/build orchestration, before any candidate audio; the same frozen runner was then built and evaluated successfully without a source/protocol change. A direct NumPy reload independently recomputes all12complete peak/RMS pairs exactly. No shared or production files were modified.
