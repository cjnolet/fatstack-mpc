# Actual signed ARM64 Mac VST3 qualification

The newly built, manually ad-hoc-signed Fatstack.vst3 passes strict/deep code
signature verification before and after normal public-plugin loading. Its
executable SHA256 is
`3db27a275afc072706b912321795945f4e1058277471c711b43a96279c836ae3`.
The frozen ColorTransitionRender host SHA is verified against its existing
source/build provenance. Canonical source, complete bundle resources, host,
plans, inputs and archived references are pinned and reverified afterward.
No reference binary inspection or commercial-plugin execution occurs here.

## Actual12-case Color focus

Twelve independent host processes each load the actual Mac VST3 and render one
original complete timeline. They retain original event/sample positions,
callback cuts, startup, tails and both channels. Every input is a symlink to its
original probe; no input modification, output normalization, gain fitting,
alignment or intentional delay is introduced.

The historical48-span Gain requests are converted through their exact Float
plain dB target into the new72-span normalized public interface, using the same
analytic nearby-preimage rule as the compiled native bridge. All initial/event
plain targets are exactly representable here: **zero target-word or dB error**.
The actual plugin's public parameter report confirms the initial decoded word.
All actual manifests, automation positions, process-block counts and latency
query counts match their frozen plans.

Every one of the12 complete actual-VST3 raw hashes equals the final-v3 native
render hash. ACTUAL-NATIVE-PARITY records both source manifests and all12 joins;
the original result's nine broad-manifest comparators are extended by the three
weak-manifest comparators without changing any waveform or original result.

|Full-timeline peak FS|44.1kHz|48kHz|96kHz|
|---|---:|---:|---:|
|F100/C25/G0|6.818771e-5|1.960993e-5|2.193451e-5|
|Combined automation|4.452467e-5|4.029274e-5|4.005432e-5|

All three weak cases have exact prime/Color-transition/late windows against the
reference. Their complete timelines retain startup/tail differences no greater
than2.713746e-12FS. The C0 broad cases peak at5.960464e-8FS. These findings agree
with native qualification; they are not a claim that every complete reference
timeline is sample-identical.

The12 actual Color captures contain **44,529 public latency queries, all zero**,
with no reported latency changes. Every sample is compared at its original
index. No latency compensation or fitted delay is applied. This checks the
plugin's reported latency in this host, not every DAW's external transport path.

## Actual42-case Gain regression

The sibling actual-vst3-gain phase renders the original42 C0 Gain timelines in
three fresh rate processes using unchanged calibrated Gain plans. Full peak
error≤1e-6FS passes41/42; every held window passes42/42 with maximum2.980232e-8FS.
The existing44.1kHz maximum-Gain wake discrepancy remains6.186962e-5FS; no Gain
identity claim hides it. Its221,298 public latency queries are all zero.

Together these phases render54 complete actual-plugin timelines and observe
**265,827 zero-valued public latency queries**. Retained output/metadata occupy
about260MiB, within the500MiB budget. Existing product/install files and earlier
test artifacts are unchanged; parent owns Git/source integration.

## Technical metadata correction

The first Color scoring attempt compared JSON double text directly. JUCE's
JSON writer shortens decimal representations by roughly1e-16 while preserving
the exact Float32 parameter word. The assertion stopped after three successful
fresh-process audio captures; it did not identify a DSP or audio failure.
The original run.py, failed run.log, PREPARED and FROZEN-BEFORE remain unchanged.
score_and_resume validates parameter **Float32 words**, exact key sets and event
positions, pins the three existing outputs, and runs the remaining nine fresh
processes with unchanged plans/bundle. No successful waveform is rerendered or
selected to resolve that serialization issue. All original/new pins verify.

This actual-artifact check complements the243 native timelines and SDK/device
wrapper checks. It does not establish every setting/rate/oversampling mode or
formal sample identity; broader known residuals remain documented separately.
