# Gain state migration: working primitive, host integration blocked

The private native prototype preserves 39 legacy state/audio cases exactly, including every sample during normalized automation. Fresh instances expose ±36 dB. Ten additional migrations into the actual wide36 graph at the same physical Gain also produce exact audio in this bounded test, with zero failed 2e-5 dB or 1e-6 FS gates. This does **not** establish a compatibility-safe drop-in release: mode selection must happen before the host enumerates the parameter range, and the current JUCE/SDK integration has no such restore protocol.

## General strategy actually implemented

`candidate.patch` changes only the Fatstack constructor and Gain parameter declaration. An explicit constructor argument chooses legacy24 or wide36; the default for new instances is wide36. The entire current c655 DSP, including both silence fixes, remains unchanged. Legacy instances retain the old physical range and original arithmetic rather than scaling the incoming lane. All parameter IDs/order, plugin identity, seven programs and their values are unchanged by the patch. Program 0 is still Init; all factory Gain values remain zero.

`run.py` compiles current H0 and candidate H1 against the read-only SDK. It calls the actual SDK `internalSaveState` and `internalLoadState`, then processes complete stereo input with the actual Fatstack graph. State parsing/construction occurs before audio; the process implementation has no new allocations, locks or I/O. Offline harness vectors are outside process.

The strict outer state envelope has schema `FATSTACK-Gain-State`, version 1, explicit `gain_mode`, payload format and complete actual SDK payload. Both modes resave to this explicit envelope. Recognized old SDK v1/v2 requires independently supplied pinned legacy24 provenance. Bare MPCP version alone does **not** identify ±24 versus ±36, so both untagged old and wide chunks are rejected without provenance. Unknown versions and unknown formats are rejected. No threshold-based guessing from Gain values is used.

The desktop fixtures contain the recognized old `FATSTACK` XML schema with plain dB attributes. They are newly synthesized from actual old native parameter values and the pinned old wrapper schema; the prototype parses and restores them before serializing to actual SDK state. This is an actual XML serialization/restore test, but **not** a JUCE binary-component state or actual hosted desktop-plugin test. A wrapper-provenance requirement prevents unknown unversioned XML from being silently labeled legacy.

## Frozen tests and results

`FROZEN-BEFORE.json` pins the source, complete deterministic input generator, fixture descriptions, protocol, harness and SDK header before compilation/output. The follow-up has its own independent `FOLLOWUP-FROZEN-BEFORE.json`. These are prospective tests of the migration mechanism; there are no new licensed-reference measurements or new reference-accuracy claims.

| Test | Count | Result |
| --- | ---: | --- |
| Old SDK v1, ten Gain positions | 10 | Exact restored Gain and complete audio |
| Old SDK v2, ten Gain positions | 10 | Exact restored Gain and complete audio |
| Recognized old plain XML, ten Gain positions | 10 | Exact restored Gain and complete audio |
| Legacy normalized automation, 44.1/48/96 kHz × blocks 32/127/512 | 9 | Exact complete audio |
| Fresh versioned wide36 states, including ±36 | 5 | Finite audio; exact native state control recall; no old-DSP comparison claimed |
| Actual wide36 graph from old physical Gain + generally converted lane | 10 | Exact complete audio; zero dB delta |
| Five native SDK load/save repeats of each wide migrated state | 10 | Binary stable and zero dB drift |
| Ambiguous or unsupported state formats | 4 | All rejected |

The ten positions include ±24, off-grid decimal positions, ±0.0001 and zero. Automation includes normalized .75, .5000021 and .00123456. Legacy .75 retains +12 dB; fresh .75 means +18 dB. The additional direct-wide test converts the old lane through one general old-physical/new-normalized formula; it does not claim to alter a host's external lane automatically. Both old and wide graph outputs are retained, including initial silence, an internal silence interval, automation and tails. No fitting, scaling, alignment or trimming is used.

`RESULTS.json`, `SUMMARY.json`, `FOLLOWUP-RESULTS.json` and both audio indexes retain every result. The original prototype performs an envelope round trip; the five actual native SDK save/load repeats are performed separately in `followup.py`. Complete arrays are in `audio/`; `.state` files are in `statefixtures/`.

## Concrete failure retained

An unchanged wide SDK loader restoring an actual old +0.00009918212890625 dB state produces +0.000148773193359375 dB: +0.000049591064453125 dB error, failing the declared 2e-5 dB bound. `FOLLOWUP-RESULTS.json` preserves this failure. It reproduces the previously documented SDK v2 tolerance ambiguity; successful explicit legacy mode does not erase it.

## Why this cannot ship unchanged

The old JUCE wrapper creates `AudioParameterFloat` once with a fixed `NormalisableRange`, before `setStateInformation`. The SDK's internal loader likewise chooses normalized-versus-plain decoding against the already-constructed parameter metadata, then loads extra state afterward. A marker in saveExtraState therefore arrives too late to select the correct range, and neither a plain-dB chunk migration nor a small float tolerance preserves external host automation semantics.

The prototype avoids that ambiguity by reading the envelope first, constructing the correct mode, and only then restoring actual SDK state. It reports actual native ranges [-24,24] and [-36,36] for the two modes. The real host currently constructs first and loads state later. A production implementation needs a documented host-supported per-instance range rebind with parameter metadata notification, an explicit versioned/legacy parameter or plugin identity, or a migration operation that can also rewrite the host's lane. The present unchanged UID/parameter metadata/loader contract cannot provide those guarantees. Without trustworthy source-range metadata, untagged MPCP cannot even distinguish old24 from prior wide36 state, and must remain unsupported rather than guessed.

No shared sources, SDKs, Git state, packages, device, deployment or reference plugin were changed. Shared159 current-golden regression was not run: this is a targeted state/automation native prototype, not a replacement whole-plugin certification. The former strict seven tiny-RMS failures from the original range experiment remain historical failures; this study does not revise their gate or claim broader equivalence.

Reproduce with the project's Python environment: run `run.py`, then `followup.py`. These scripts rewrite private output only; preserve the frozen result set before rerunning. Exact compiler commands and binary hashes are in `BUILD.json` and `FOLLOWUP-BUILD.json`.
