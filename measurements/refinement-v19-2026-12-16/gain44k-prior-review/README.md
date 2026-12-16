# Gain control prior review at 44.1 kHz

This is a source and already-closed-evidence review only. It creates no input,
prediction, processor build, render, fit, candidate, or promotion. No current
`sleep-target-snap` result, audio, or log was opened. Production, Git, UI and device
state are untouched. Root retains design/freeze/execution authority.

## Finding

The actual/plugin **bit-exact quiet Gain automation** proof from V9 covers
**48 and 96 kHz only**. It must not be described as an all-three-rate proof.
There nevertheless is direct, older **44.1 kHz Gain-only transition evidence**:
the existing `sample-accuracy-2026-12-14/gain` study uses a measured reference
linear-path baseline and explicit Gain predictors. It strongly supports the
current float dB-state recurrence and public fastapprox dB conversion in the
recorded quiet event windows. It does not uniquely identify that recurrence,
its decay bits, or all callback/dormancy semantics for Gain at 44.1 kHz.

## Direct 44.1 kHz evidence

`tools/research_sample_gain.py` uses reference F0/C50/G0 recordings as the
linear audio baseline and compares the recorded reference Gain-only case
F50/C50/G0 with Gain events 0 -> -18 -> +18 -> 0 dB. The normalized reference
requests are .5 -> .25 -> .75 -> .5. The explicit helper advances float Gain
dB state every sample, before applying its gain after the linear baseline and
before detector processing. It does not inspect reference code or binaries.

The recorded 44.1 kHz metadata says SausageFattener 1.4.1.0, JUCE 8.0.12,
block128, warmup0, no latency compensation. Gain changes occur at frames
33088, 66176 and 99200; these are the generator's 64-aligned event schedule.
The script scores only each event's first .2 seconds, not the complete raw
recording. Its report says the quiet event windows stay below compression.
Initial cold-start behavior is therefore not established by those scores.

Existing stored 44.1 kHz scores, copied without recomputation:

| Predictor | First event max / RMS FS | Second event max / RMS FS | Third event max / RMS FS |
|---|---:|---:|---:|
| Float dB FMA/snap, public fast dB | 5.1902704248200926e-11 / 2.9076921850409243e-12 | 9.55764615888366e-10 / 1.2098084223594891e-10 | 4.2271971470095315e-10 / 2.2386506744714928e-11 |
| Same float dB smoother, ordinary pow dB | 2.1583981311284767e-8 / 1.0620563488465426e-9 | 2.265550561163926e-7 / 2.07903459693869e-8 | 1.489464013931796e-7 / 7.887156625067455e-9 |
| Double nominal10ms dB smoother, ordinary pow dB | 1.1474594245104329e-7 / 7.28937886305325e-9 | 1.3646167287299435e-6 / 1.5540591705616818e-7 | 7.017929360268217e-7 / 5.5961580880685844e-8 |

The analogous direct reconstruction study also contains 96 kHz, but no
48 kHz scoring loop. Its README's combined maximum 9.93411970739988e-10 FS
must not be mistaken for a 44.1 kHz-only maximum or complete-record exactness.
The near-roundoff reconstruction is evidence for compatibility of the complete
chosen predictor with these windows, rather than direct access to its hidden
Gain state. The linear baseline comes from a separately rounded reference
recording; this is not actual/native parity.

## What was actually varied

The eight historical Gain predictors compare float vs double dB state,
ordinary vs public fast dB conversion, combined Gain/Fatness targets, detector
placement, and threshold formulations. They **do not contain a Gain
linear-amplitude state smoother**. They also do not independently vary the
Gain decay or compare a bounded Gain-specific decay neighborhood. The helper
borrows .99773406982421875 (0x3f7f6b80) from the separate Fatness-makeup
identification. This borrowed value performs very well on the direct Gain
recordings, but the Gain study is not an independent identification of every
decay bit. A source comment saying all anchors were recovered independently
from quiet automation does not establish that every control was identified
independently.

The separate makeup study does compare smoothing domains, operation order,
stagnation behavior, and quantized decay neighbors. Those experiments measure
**Fatness makeup**, not Gain. Likewise Color frequency/gain-state evidence is
not a substitute for the public Gain control's own response.

## Stronger 48/96 kHz evidence and its boundary

V9 `gain-audit` fixes `RATES=[48000,96000]`, block128. Its quiet conditions
are F0/C0, thirteen Gain events, including off-grid float words/ULP neighbors
and source-declared event offsets1/31/63/65/17. H2's exact desktop inverse
fix gives two native complete recordings bit-identical to unchanged reference
recordings, then actual ARM and Intel H2 reproduce those goldens exactly.
The full raw startup, events and tails are included. This directly constrains
the complete public Gain processing on those particular 48/96 kHz histories.
It does not prove a private control-node law, all callback schedules, or 44.1 kHz.

V9 fresh Gain inverse confirmation **does** include 44.1/48/96 kHz, but Gain
is fixed before an eight-second silent prefix; there are no Gain transitions.
All42 held windows match exactly and39/42 live suffixes match exactly. Its
remaining 44.1 kHz +36 dB/full-input startup failure is retained. This supports
static mapping and settled endpoints, not transient decay or control-block
timing. Complete raw accuracy remains41/42 within1e-6, and0/42 complete
recordings bitwise exact because the reference floor/tails are retained.

## Callback and control-clock bounds

The accepted raw209 source updates Gain dB once for every processed sample,
before the audio-stage loops, including silent/asleep samples. Gain state
starts at0dB. It uses float FMA with stagnation snap, the 44.1/48/96 decay
anchors, and public fast dB, with a separate Gain own-stage gate. Targets are
sampled at each process call, and internal stage chunks contain at most64frames.
That is the current implementation, not proof of the reference implementation.

The owned host's event loop cuts the current process callback at the next event,
calls the requested public setters, then restarts processing from that event.
It applies only properties actually in that event's parameter object; the old
44.1 Gain plan requests only public Gain at its three events. Current and V9
archived host source are retained for source-level inspection; the exact V9
archived host SHA is pinned in V9's freeze. Historical 44.1 manifests establish
block128 and the three recorded events, but the old Gain report does not pin a
historical host source/executable hash. Current source alone cannot repair that
provenance gap.

No Gain-specific 44.1 comparison of callback lengths1/31/63, odd-block
processing, alternative control-block clocks, silent target loading, or
own-stage dormant target tracking was identified in this bounded review.
Joint-automation broad cohorts and HP own-wake results are not an isolated
Gain control-law discriminator. The failed broad joint case must retain its
complete raw scores and must not be explained solely by the strength of the
quiet conditional Gain evidence.

## Handoff

Use the prior 44.1 Gain evidence as a strong conditional constraint, not a
license to declare Gain identical or replace the current law. A future
Gain-specific 44.1 hypothesis diagnostic should retain H0, public setters,
complete raw scores and actual/native parity, explicitly distinguish controls
from audio gating/callback lookahead, and freeze its small hypothesis set and
predictions before reference acquisition. This document neither designs nor
authorizes that experiment. Root owns the separate stage-trace work.

The earlier Gain-dormancy probe proposal was stopped before its directory or
inputs were created. No such proposal or acquisition is active.

`EVIDENCE.json` copies the relevant already-stored Gain rows and enumerates
scope limits. `CLOSED-STATIC-LOOKUP.json` separately copies Root's requested
six fixed F50/C25/G0 error rows across all three rates, without PCM reduction;
those static rows must not be conflated with Gain automation. `SOURCES.json`
pins every source/closed-evidence file used in this report by SHA-256. No
producer module was imported and no WAV/NPZ/model was loaded.
