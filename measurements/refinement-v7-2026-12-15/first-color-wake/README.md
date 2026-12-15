# First Color wake: two-line snap-removal hypothesis rejected

Removing only the first-audio Color coefficient snap from the frozen c6f processor makes the first-frame comparison worse in49 of70 cases and improves none. The proposed H1 is rejected as a candidate. H0, the unchanged v0.2.6 processor, remains in place. This experiment does not recover exact Color coefficients or a complete update law.

H1 differs from H0 by deleting exactly:

```cpp
if(newActivation && n==0)
    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
```

All other source bytes, current-setting targets, double Color interpolation/sample arithmetic, exact measured HP kernels, control smoothing, global phase and processing order remain unchanged. `H1.patch` and the independently checked sources preserve this fact. No bandwidth, target formula, lookup, output gain, history rule or product source was fitted or changed.

## Prior evidence and freeze

The earlier v3 activation search changed float coefficient math, coefficient ramps and zero/nonzero activation rules together, before the exact HP kernels were established. The v6 joint-HP float Color state/ramp trials explicitly retained the first-wake snap. The searched records did not contain this unchanged c6f versus two-line-removal comparison. Those relevant declarations and integration notes are pinned with this study.

`FROZEN-BEFORE.json` pins both complete model sources and compiled native binaries, bridge/header dependencies, all inputs/plans, frozen universal host, every actual v0.2.6 bundle file and the public reference binary hash before any audio output. Native H0/H1 predictions for all cases were published first in `NATIVE-PREDICTIONS.json`. Next, all70 actual ARM VST3 recordings matched H0 native raw audio bit for bit. `PREDICTIONS-LOCK.json` pins those predictions and the parity proof before any reference rendering. Reference audio therefore did not select the model change or native prediction values.

An initial parser failure from an extra closing parenthesis happened before preparation, model compilation, freezing or audio. `PREPARATION-ATTEMPT1.json` preserves that failed attempt. The successful frozen runner is unchanged after its lock.

## Fixed public-audio matrix

There are35 cases per rate at48/96kHz, block128 and zero warmup: five static Colors0/.04/.11/.5/1 with Fatness0/Gain0, each using seven new inputs. Left input is zero or a signed binary impulse2^-10,2^-6,2^-3 at frame0. Every file has the same continuous right signal `.003*sin(2*pi*997*n/rate)+.001`, positive .001 at frame0. Each recording lasts4113 frames, less than .1 seconds, and starts a new plugin instance. FATSTACK uses its exact nominal Output0 anchor. Both models and products use their independently mapped public parameters.

Complete raw stereo errors are measured over frame0, frames0–63 and all4113frames. Every input sample and output sample is included in the complete comparison. There is no alignment, gain fitting, latency correction or startup removal. Native first-frame predictions were H1 identity Color feedthrough at frame0 versus H0's first smoothed coefficient target; neither was assumed correct before reference audio.

## Raw model comparison

The table includes all35 recordings at each rate, including zero-left controls with the active right signal. Mean RMS is the arithmetic mean of complete stereo recording RMS errors in the specified window.

| Rate | Window | H0 mean RMS | H1 mean RMS | H0 largest raw error | H1 largest raw error | H1 RMS better / worse |
|---:|---|---:|---:|---:|---:|---:|
| 48,000 | Frame0 | 2.758116192525083e-9 | 8.859481438492309e-8 | 1.4901161193847656e-8 | 1.296401023864746e-6 | 0 / 28 |
| 48,000 | First64 | 5.040681116654457e-8 | 2.410989101586359e-7 | 5.02739567309618e-7 | 2.6330817490816116e-6 | 0 / 28 |
| 48,000 | Complete | 9.136285895129259e-7 | 9.280372919863931e-7 | 1.1363565192823444e-5 | 1.1300832738925237e-5 | 4 / 24 |
| 96,000 | Frame0 | 2.071586650928612e-9 | 1.9228969671141884e-8 | 1.4901161193847656e-8 | 2.8312206268310547e-7 | 0 / 21 |
| 96,000 | First64 | 9.90917251245849e-8 | 1.7392094598220556e-7 | 8.15198291093111e-7 | 8.260831236839294e-7 | 9 / 19 |
| 96,000 | Complete | 1.0616148261283902e-5 | 1.0607344691006188e-5 | 8.042226545512676e-5 | 8.05805902928114e-5 | 14 / 20 |

The small96kHz complete-window mean improvement and some individual later-window wins do not override the direct first-frame failure,48kHz mean regression and96kHz complete maximum regression. No production candidate or broad regression run is warranted by this discriminator.

Reference colored/C0 frame0 differential ratios exceed1 for the nonzero controls. For Color1 they are approximately1.0000093959604 at48kHz and1.00000202372573 at96kHz, consistently across the six signed/amplitude probes. H1 predicts exactly1 at both rates. H0 predicts approximately1.0000093959594 and1.00000202372573. These are descriptive ratios of separately rounded complete-plugin outputs. They favor retaining the existing first-sample response for this comparison; they are not an exact isolated b0 recovery or proof of the hidden implementation.

## Failed strict linearity controls retained

All finite-output, actual/native parity, right-channel independence, activity and headroom checks pass. Reference right64-frame peaks remain above .00303FS, far above the activity boundary, and maximum output is .1399013996FS, below the fixed .5FS limit. The recording duration also prevents an ordinary one-second idle timeout.

The preregistered strict sign/power-of-two differential tolerance was2e-17FS over each complete recording. All10 reference rate/Color groups fail it: maximum signed-even residue reaches1.044327357153177e-9FS, and maximum known-scale residue reaches1.4606511297114851e-8FS. Both own native hypotheses pass those controls. The reference failures prevent assuming an exactly linear isolated coefficient experiment. They remain in `RESULTS.json`; the guard, tolerance and model were not retuned. They do not erase the direct raw whole-plugin model comparison, which already rejects H1, but they limit causal coefficient interpretations.

`RESULTS.json` retains every model/window error, strict regression, gate and descriptive first-frame ratio. `MODEL-COMPARISONS.csv` contains all420 model/window rows. `INDEPENDENT-AUDIT.json` rechecks every frozen dependency, prediction/output hash, H1's exact two-line mutation, all70 actual/native byte comparisons and all420 error windows from WAVs. No product, Git, installation or device state changed. The evidence is a bounded rejected hypothesis, not whole-plugin sample accuracy or a perceptual test.

Recheck existing audio without new rendering:

```sh
../mpc-plugin-builder-sdk/.sdk-tools/zigenv/bin/python measurements/refinement-v7-2026-12-15/first-color-wake/audit.py
```
