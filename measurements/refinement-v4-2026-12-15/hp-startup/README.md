# Causal HP startup refinement v4

Locked beta0.25 passes both predeclared selection criteria and new seed2026121511 aggregate validation. Proceed to actual VST3/full-suite verification before production adoption; no exact-match claim. Warm maximum regresses on the new suite despite improved warm mean.

The canonical baseline is pinned to source `c9f234b0`; subsequent production experiments cannot change these results. The native baseline helper matches the frozen VST3 exactly on all77fresh probes; original-matrix differences are at most denormal noise1.18e-38.

## Measurements and split

Thirty-two new .0002 impulses and three quiet broadband probes isolate the F0/C0 startup path without compression or limiting. Four impulse onsets(0,1,3,7) and noise0 train bounded models. Other onsets/noise are held out. A distinct77-file set contains .01 impulses, new quiet noises, and louder noises at new onsets, each rendered atF0/F100. Every file includes its complete causal history; no alignment or fitted output normalization is applied to acceptance metrics.

Impulse feedthrough grows quadratically during the32-frame coefficient ramp and reaches its endpoint at sample32. Merely converting interpolation/state arithmetic to float does not match the reference. A bounded48-seed float-ramp/endpoint/lattice search also remains above1e-6.

| Model | Original44.1k audio cases | Raw max | Mean RMS | Post500ms mean RMS |
|---|---:|---:|---:|---:|
| baseline | 279 | 0.0632516742 | 0.000273136394 | 0.000100940902 |
| beta_0125 | 279 | 0.0561998487 | 0.000246450918 | 9.85357307e-05 |
| beta_0250 | 279 | 0.0491411686 | 0.000221077575 | 9.79564412e-05 |
| beta_0500 | 279 | 0.0350363851 | 0.000176069547 | 0.000102229358 |
| beta_0750 | 279 | 0.0306588411 | 0.000143774691 | 0.000111626978 |
| hybrid_32 | 279 | 0.0633285642 | 0.00027348855 | 0.000100940902 |
| initial_only | 279 | 0.0880893469 | 0.000376348391 | 0.000100940902 |
| physical_fit | 279 | 0.0323787928 | 0.000147095736 | 0.000134960457 |
| physical_fixed_gain | 279 | 0.031996429 | 0.000136232184 | 0.000124254987 |
| separate_initial | 279 | 0.103925571 | 0.000427668744 | 0.000100940901 |

There are31separate named silence controls per model, excluded above. The original worst is F100/C25 loud_multitone_imd at44.1k/128. The gain-fixed physical fit reduces that case0.0632517→0.0155192FS and the global raw max to0.0319964FS; it nevertheless worsens settled mean RMS23.1%. Its fresh F100/C0 validation max improves0.0648009→0.00534505FS. These are approximation tradeoffs, not an exact coefficient discovery.

## Locked beta 0.25 and independent validation

The four predeclared blends interpolate physical frequency/Q parameters, including the initial near-Nyquist filter; gain remains canonical. Beta 0.125 and 0.25 pass selection. Beta 0.25 dominates 0.125: original raw maximum 0.0632517→0.0491412 FS, mean RMS 0.000273136→0.000221078 (−19.06%), and post-500ms mean RMS 0.000100941→0.0000979564 (−2.96%). Beta 0.5 and 0.75 fail the settled-mean requirement. All 77 earlier files and 279 original audio cases are now selection/regression data.

After freezing beta 0.25 source SHA-256 `3f6764d89ad1ee27c7dfb003ff1fce79144b5e7ad908fdde091e561404e91b61`, a new suite used seed 2026121511, seven new audio files, four control pairs, and three block sizes. Its 84 audio comparisons reduce raw maximum 0.03265375→0.02468443 FS, mean RMS 0.000350782→0.000280269 (−20.1%), and post-500ms mean RMS 0.0000371144→0.0000368798 (−0.63%). Post-500ms maximum regresses 0.00117099→0.00132686 FS. All rows and twelve separate silence controls are retained. No new data was fitted.

The intended 0.0037 impulse at onset 12 unexpectedly clips because of the startup transient; it remains in the suite. The 0.027 impulse at onset 64 is unclipped. A separately frozen supplementary 0.0037 impulse at onset 256 is also unclipped (peak 0.0289121 FS), and improves max residual 1.53254e-5→1.30609e-5 FS at every tested block size. This supplement changes neither model nor the original aggregate. See heldout-beta025-seed2026121511/ and heldout-beta025-unclipped0037-supplement/.

The bounded 32-frame hybrid is rejected: it uses the fitted initial and startup target only for phases 0..31, then snaps to the unchanged canonical target at phase 32. Original raw max regresses 0.063251674→0.063328564 FS and mean RMS 0.0002731364→0.0002734885, while post-500ms mean RMS agrees to approximately 8e-14. The small fresh-probe gain does not generalize. See hybrid-32-verdict.json.

## Precision discriminator

The same-onset .01 and .0002 reference impulses fail linear amplitude superposition even when both full outputs stay below0.88FS. At onset17 the exact input-ratio compensated mismatch is0.00043398FS; other unclipped onsets differ by2e-5..1.5e-4FS. A single double linear time-varying model therefore cannot explain both amplitudes. Float sample-state/evaluation effects, potentially including the nominally transparent C0 EQ, remain material. This experiment alone does not locate the rounding in one particular section.

All bounded physical double realizations pass strict Jury/pole checks across the recorded rate grid through3.072MHz and all33interpolation steps. This stability result does not excuse their measured settled-audio regressions.

## Reproduction and artifacts

`tools/research_hp_startup_v4.py` provides generate/render/quiet/fit/fit-free/fit-initial/fit-variants/lattice/validate/report commands. Existing probe directories are frozen; use a fresh output root when regenerating. `c9f-baseline.cpp` and the helper header pin the baseline. `physical-prototype.cpp` and `physical_fixed_gain-prototype.cpp` are full self-contained local research source snapshots, requiring the SDK framework; no production source was changed. Metrics, manifests, and raw render checksums accompany them.
