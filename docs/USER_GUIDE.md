# FATSTACK user guide

FATSTACK is an original stereo saturation and dynamics effect intended for MPC standalone. It combines soft clipping, envelope-dependent compression and tonal shaping to add density, perceived loudness and harmonic character. It is inspired by Sausage Fattener's workflow, not a verified sonic clone. Native installation and hardware validation status are described in [BUILD.md](BUILD.md).

## Quick start

Once a validated native package is available, insert FATSTACK on a track or bus, start with Fatness 15–25%, Color 50%, Gain and Output at unity, Mix 100%, Auto Gain off and 2x oversampling. Increase Fatness until the sound has the desired density, adjust Color, then level-match with Output. Compare with host bypass at matched loudness. Use Mix for parallel processing. These are suggested settings, not measured presets or a change to the software default.

## Controls

| Control | Effect on sound | CPU implications |
|---|---|---|
| Fatness (0–100%) | Increases drive, soft clipping, compression and wet saturation contribution. Higher values can reduce punch and increase harmonics. | Approximately constant cost; the same DSP runs at low and high settings. |
| Color (0–100%) | Below midpoint reduces high-frequency emphasis before saturation; above midpoint adds brightness and bite. Effect scales with Fatness. | Approximately constant cost. |
| Gain (dB) | Input drive into the wet processing path; higher gain can increase compression and distortion. | Approximately constant cost. |
| Output (dB) | Final gain after dry/wet blending. Use to level-match and avoid downstream clipping. | Negligible incremental cost. |
| Mix (0–100%) | Blends original dry signal with processed signal; 0% is dry apart from Output gain. Useful for preserving transients. | Does not skip DSP at 0%; use host bypass if it suspends processing. |
| Auto Gain | Estimates wet/input power and smooths compensation, limited to 0.25–4x gain. Can help level-match but may change perceived dynamics; not a loudness standard or limiter. | Adds a square root and division per channel per sample when enabled; power tracking runs even when disabled. |
| Oversampling (1x/2x/4x) | Raises the internal nonlinear processing rate and filters the result to reduce aliasing. Higher settings may change tone, phase and parallel blend. | Main quality/cost tradeoff; see below. |
| Input/output meters | Display signal peaks; monitor clipping and level matching. | Peak tracking and host UI refresh consume some resources; actual UI overhead unmeasured. |

Gain and Output ranges depend on the host parameter definitions; consult the displayed units. The core does not provide a brick-wall limiter. Dry and wet paths are not explicitly latency-aligned, so partial Mix at higher oversampling may alter frequency response.

## Oversampling and CPU

At a 44.1 kHz host rate, 1x, 2x and 4x run the nonlinear stage at 44.1, 88.2 and 176.4 kHz respectively. Saturation creates harmonics above Nyquist that can fold into the audible range. Oversampling reduces this effect, but does not guarantee zero aliasing.

| Setting | Sound | CPU | Suggested use |
|---|---|---|---|
| 1x | Most potential aliasing; no oversampled reconstruction filter | Lowest expected | Many instances, intentional grit |
| 2x | Reduced aliasing, filtered wet path | Higher | Everyday production |
| 4x | Greater potential alias suppression | Highest expected | Aggressive saturation, exposed vocals, final buses |

The current implementation oversamples only the nonlinear stage, using linear interpolation and a 33-tap reconstruction filter at 2x/4x. Envelope, tone, mix and meters run at the host rate. Therefore total CPU does not necessarily double from 2x to 4x; both use the same number of reconstruction taps per output sample. No actual MPC CPU percentages or ratios have been measured. Changing quality clears filter history and may cause a transient; change while stopped. 8x is not implemented.

## Mixing examples

| Source | Fatness | Color | Mix | Quality |
|---|---:|---:|---:|---|
| Kick | 20% | 45% | 70% | 2x |
| Bass | 30% | 40% | 80% | 2x |
| Synth chords | 25% | 60% | 70% | 2x |
| Drum bus | 20% | 50% | 50% | 2x |
| Vocal | 10% | 55% | 60% | 4x |
| Mix bus | 5–10% | 50% | 50% | 4x |

Start at unity gain and adjust to taste. For dense house drops, use parallel saturation on drums or synths before adding it to the master. These examples are unvalidated starting points.

## Managing MPC CPU

Compare the same project at each quality setting, with identical routing and buffer settings. Record host CPU, instance count, sample rate, firmware and any audio dropouts. Test both stopped and playing, including dense sections. Use 1x or 2x on less exposed tracks, reserve 4x for critical buses, and bounce tracks if needed. Bypass behavior depends on the host. See [COMPARISON.md](COMPARISON.md) for matching the reference's alias fingerprint; the lowest-alias setting is not necessarily the closest sonic match.
