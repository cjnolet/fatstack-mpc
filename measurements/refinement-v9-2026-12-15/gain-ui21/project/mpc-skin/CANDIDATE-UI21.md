# Local 0.2.21 candidate

This private source combines current UI20 with exact canonical raw209, the
approved Gain/Fatness/Color left-to-right layout and −36…+36 dB Gain. Q-Links
13–16 follow Gain/Fatness/Color/Output. All 17 parameter IDs/order, 4x default,
Auto Gain Off, Mix 100%, 32-frame latency, Output-preserving factory programs,
meters and popup worker remain intact.

Normalized Gain passes directly to the core during reset and processing. A
bounds-checked observer recognizes exact old-range MPCP v2 Gain values and
restores their saved dB value through the shared inverse before UI refresh.
SDK loading and other controls remain unchanged. V1 retains its plain-value
route; new-range v2 states retain their normalized words. External normalized
automation changes meaning with the expanded range.

sync_core.py copies FloatGainMapping byte-for-byte, along with the existing
math helper and notices. Generated raw209 DSP differs only by the reviewed
class/constructor rename, entry suppression and internal-rate cap for 8x.
No DSP process arithmetic is edited. Parity uses 1x/Auto Gain Off/Mix 100% and
accounts for the known 32-frame wrapper delay only in that internal test.

Local checks are pending at source freeze. This candidate has not been installed,
published or validated on hardware. Earlier UI20/older-release documentation
and device feedback describe their original versions; their passing checks do
not validate UI21. Parent ASSEMBLY.json records the nine-file layout provenance.
The enclosing research directory retains all new checks and prior failures.
