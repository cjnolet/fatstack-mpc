# Gain mapping correction, December 18, 2026

The unreleased correction fixes a normalized Gain mismatch in main. The reference exposes normalized values; its measured response matches FATSTACK’s internal 72 dB span, while main used 48 dB. This does not calibrate the reference’s displayed dB labels or fix Color.

| Complete C0 comparison | Before, 48 span | Corrected, 72 span |
| --- | ---: | ---: |
| Full timelines within 1e−6 FS peak | 6/42 | 41/42 |
| Worst full peak error | .7191163003 FS | .0000618696 FS |
| Worst held peak error | .1863773093 FS | 2.98023224e−8 FS |

The corrected column is confirmed in the actual locally built ARM64 Mac VST3, across 44.1/48/96 kHz and full/half input levels. Complete prefix, live, wake, held and tail windows and both channels are retained locally. No alignment, latency fit, normalization, gain fit, DC removal or trimming is applied. All 221,298 dynamic public latency observations are zero. A 44.1 kHz maximum Gain wake transient remains above the 1e−6 gate. The held window is 1.25–2.25 seconds after live input begins. These finite tests do not establish complete sample identity.

Gain uses an explicit Float decode and a nearby-preimage inverse so plain targets survive normalized transport. The MPC wrapper forwards normalized Gain directly to each core. A bounded local observer repairs old 48-span v2 chunks before cached-control publication; the unchanged SDK remains the state loader. New v2 normalized states remain exact. Saved plain-value XML/chunks retain their level within Float precision. Existing external normalized automation and host-normalized parameter snapshots change meaning outside the center; their old range cannot be inferred automatically. Other desktop parameter mappings are retained.

The native and ASan/UBSan MPC regressions each pass 101,237 checks, including 541 legacy v1 states, 541 legacy v2 states, 13,336 new normalized states and 45 adversarial cases. The actual CMake desktop test passes 593,388 checks: 1,094 legacy XML states, 20,000 Gain controls, 60,000 non-Gain transports and 430,080 canonical/adapter audio words. Independently, the old and corrected JUCE adapters match 3,886,376 words at matched physical Gain 0, covering non-Gain controls and audio.

Native/ARM32/ARM64 SDK validation reports zero errors/warnings. The meter-aware SDK simulator reports 18 passes and zero warnings/failures. Shared-core parity passes 2,293,095 samples with maximum error zero; feature, Auto Gain, clipping and skin checks pass. Native and matching sanitizer hosts pass presets, Output preservation, cached UI/state publication, popup lifecycle and meters. The MPC wrapper’s existing 32-frame processing latency is kept separate from the raw VST3/reference’s zero latency. Internal parity is not a reference-identity certificate.

The approved Gain–Fatness–Color layout is reconciled from 07839e2, with the −5 dB preview position changed to 31/72. No new device installation, app restart, release tag or formal release is included. The original active checkout/index and Git signing configuration remain unchanged.

RESULT.json contains compact metrics and source pins. Full local evidence is in the third Color investigation, especially workers 005, 007, 012 and ROOT-INTEGRATION. Commercial audio/binaries and diagnostic Color coefficient tuples are excluded. The contraction-disabled native binding and CMake VST3 are not bit-identical; the actual plugin has its own complete reference scores above.
