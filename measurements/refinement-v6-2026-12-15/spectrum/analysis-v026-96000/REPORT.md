# Full-band comparison at 96000 Hz

Nine Fatness/Color settings, three full-band probes, one active warm-up cycle per render.
Quiet white noise reaches Nyquist; logarithmic chirps cover 20 Hz to 49% of sample rate at quiet and moderate levels.

| Region | Cases / eligible | Mean absolute band-level error (dB) | Median relative waveform MSE (dB) |
|---|---:|---:|---:|
| audible | 27 / 27 | 0.0000 | -101.3425 |
| ultrasonic | 27 / 27 | 0.0000 | -118.1829 |
| near-nyquist | 27 / 27 | 0.0000 | -131.3196 |

Band levels integrate Welch power spectral density equally over both channels. Relative waveform MSE integrates the spectrum of candidate minus reference, divided by reference power in that band. No alignment or gain fitting is applied. Lower errors and more-negative relative MSE indicate closer agreement.

The PSD analysis pads 16384 zeros on both sides before overlapping Hann windows, so the final partial audio block and the end of each frequency sweep contribute. This analysis extension does not alter the rendered audio.

Summary statistics exclude reference band powers below -120 dBFS. These low-reference or effectively unexcited bands are flagged in the CSV/JSON, and all their raw levels and residuals are retained. Candidate silence never excludes an otherwise excited reference band. Candidate energy above the floor in a low-reference band is separately flagged; exclusion is not a passing result.

Detailed octave-like bands are in bands.csv; 96 logarithmically spaced frequency cells are in spectra.csv (empty low-frequency cells are omitted). Absolute power has a 1e-30 floor. These measurements characterize tested inputs and settings; they do not prove exact or perceptual identity.
