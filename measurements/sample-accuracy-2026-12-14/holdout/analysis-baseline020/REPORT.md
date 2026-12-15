# Independent sample-domain holdout

Raw complete cold-start renders; no alignment, trimming, or gain normalization.

Audio cases: 108; tolerance passes: 0; worst sample error: 0.89858685.
Named digital-silence controls: 18, reported separately.

| Rate | Audio cases | Pass <=1e-6 | Maximum sample error | Mean raw RMS error | Median relative error, dB |
|---|---:|---:|---:|---:|---:|
| 44100 | 36 | 0 | 0.89858685 | 0.0052395577 | -50.812 |
| 48000 | 36 | 0 | 0.89787605 | 0.005186303 | -51.632 |
| 96000 | 36 | 0 | 0.88478912 | 0.0056090114 | -49.902 |

The tolerance is numerical, not an audibility threshold. Failing cases remain failures regardless of aggregate level error.
These files and off-grid controls were frozen before candidate fitting. If they are used to tune a model, they become regression data and another independent holdout is required.
Procedural program material is not a blind listening test. Float noise and stage idle behavior are intentionally included, not gated away.
Reference Gain uses the measured72dB normalized range; candidate gain uses its48dB normalized range. Neither output alignment nor fitted level correction is used.
