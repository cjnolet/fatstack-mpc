# Direct Color response with independent scalar controls

The new gate/scalar evidence supports measuring the Color path without a
measured-C0 input proxy. It does not establish exact coefficient bits or a
general Color algorithm. Frozen direct-response models predict fresh C1 audio
closely; Color .04 and the history-specific C0 control retain larger residuals.
No production change is proposed.

This is a separately declared study following the failed DC-unity preflight.
That preflight and its 45-ULP failure remain unchanged. The new criteria retain
its seven successful gate/order checks and explicitly leave Color DC gain as
an unknown filter/scalar property. No output gain is fitted.

The 96 kHz right guard primes Color1 for .25 seconds, then stays at raw 9.8e-6
and 6720 Hz. Its input is below the HP activity boundary while Color output
keeps Color/Gain active. Exact public quarter/eighth Gain bins reduce output
below the downstream activity boundary. Left zero/±2^-17/±2^-18 probes arrive
at 2.5 seconds. At 4 seconds Color changes to .04 and the guard changes to
40 Hz; the next left probe is at 4.25 seconds. All 16384 response samples finish
.420667 seconds after the control step, before an unrefreshed one-second timer.

A matched final Color0 control uses the identical Color1 prime and probe timing.
It was added before any new reference audio or coefficient selection, with the
initial preparation archived in C0-AMENDMENT.json. Four scalar/control cases
times five pulse/zero files make 20 training reference WAVs.

Every new gate/scalar check passes. Quarter/eighth right output has exact audio
bit equality after power-of-two rescaling. All signed/full/half left
pulse-minus-zero responses also agree exactly after multiplication by 4/8.
During measurement windows, quarter output peaks stay below the downstream
activity boundary. The earlier
DC-unity condition is not silently relaxed; it is preserved as a rejected
assumption in the separate preflight.

Direct first feedthrough and conditional impulse integrals are:

| History at probe | Direct first feedthrough | Sum of measured first8192 impulse samples |
|---|---:|---:|
| Color1 after guard prime | 1.2481098175 | 1.0000052699 |
| Color1→.04, 250 ms later | 1.0000667572 | .8154699201 |
| Color1→0, 250 ms later | 1.0000019073 | 1.1130323195 |

These are known-input, known-scalar measurements. The integral is not a proof
of stationary DC gain or original coefficient values. In particular, the C0
control is not transparent under this history: its first feedthrough is about
16 float ULP above unity, and its subsequent response is measurable. This does
not assert that a static/cold C0 path has the same endpoint.

A declared AR2 tail solve estimates denominators; the first three impulse
samples determine numerator values. Its windows are samples3:256 for C1 and
3:4096 for .04/C0. No external gain parameter is optimized. Measured FIR,
direct-double AR2, nearest-float-coefficient/double-recurrence AR2 and identity
controls are all retained. All estimated endpoints are strictly stable; the
low-frequency estimates remain sensitive to rounding and possible control
evolution. These are conditional research measurements, not a production
endpoint lookup.

MODEL-LOCK.json froze every model before seed2026121567 generated new
multisine/noise, signed sparse impulses and multilevel binary steps. Sixteen
fresh WAVs include matched zeros and both final Color controls. Predictions use
known quarter/eighth scalars and the fixed training-zero trace; no fresh data
adjusts a coefficient, scalar, timing or bias. All fresh gate/scalar checks pass.
See REPORT.md and fresh-results.json for every result.

The strongest C1 models have worst raw errors around 3.6–4.3e-13 FS, but none
matches all audio bits. The .04 models retain 1.2–2.0e-9 and C0 models
3.8–7.8e-9 worst errors. Identity already passes the raw1e-6 criterion at these
quiet levels, so such passes do not establish sample accuracy. No exact-bit or
general-law claim follows, and no model was chosen or refitted after validation.

The original analyzer stopped on a NumPy boolean JSON flag before writing a
model lock. SERIALIZATION-RECOVERY.json preserves that failure; the separate
corrected runner only converts rank to a Python integer before comparison.
Original source, audio, mathematical estimates and criteria are unchanged.

run-serialization-corrected.py renders/identifies and performs fresh validation;
summarize.py checks the frozen lock and emits the report. Frozen input/model/
source/output manifests and provenance.json preserve reproducibility. No
production/core/UI, Git, installation or device operation occurred.
