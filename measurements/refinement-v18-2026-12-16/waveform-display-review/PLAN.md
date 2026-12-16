# Full-waveform comparison display plan

This source-only display plan creates no audio, plot, model, prediction or build.
It reads no recordings or sealed data. Root owns case selection from the already
closed accepted-H0/reference 930-record metrics and any subsequent figures.
The candidate is not loaded. V17, other active V18 work, production and Git are
unchanged.

## Selection and original timeline

Choose a small declared set from the largest existing complete-record peak and
RMS errors, retaining both criteria and avoiding duplicate examples. Label them
“largest measured differences in this existing probe set,” not representative
listening results or new validation. Record the original case key, settings,
sample rate, sample count, source receipt/file hashes and selection criterion.
Use the accepted actual-H0/reference recordings, not proposed candidate output.

Verify both original files against the closed evidence pins before decoding.
Keep complete stereo Float32 data at original amplitudes and sample positions,
from frame 0 through the complete prefix, conditioning, events and final tail.
Require original matched rates/counts; do not align, trim, pad, normalize, fit a
gain, shift a channel, or remove quiet startup. Full-record axes run from the
original first frame through N/rate seconds; label sample/time coordinates.

## Complete-record panels

For each case show:

1. Complete LEFT and RIGHT output overlays, each with reference and FATSTACK
   on the same amplitude scale. Use one common FS scale across both products
   and channels, with enough extent to retain every sample. Colors/styles must
   remain distinguishable when envelopes overlap; do not offset the products.
2. Complete LEFT and RIGHT residuals, explicitly defined as FATSTACK-reference,
   with their own clearly printed FS axis. State if that display axis is
   expanded relative to the output panels. This is display magnification, not
   modified audio. Prefer a common residual axis across selected cases; if
   per-case axes are useful, print each range prominently and never imply equal
   visual height means equal error between pages.
3. Sample-exact zooms at original positions, with the selected intervals clearly
   marked on the complete panels. They supplement the full record; they never
   replace it.

Optional input panels retain the input's original amplitudes. Annotate actual
Fatness, Color, Gain and Output values from the saved plan/manifest; distinguish
normalized requests from displayed dB rather than guessing a mapping. Mark
public automation events at their actual frames. Use a compact event table if
labels overlap; silence prefixes and tails remain visible.

## Preserve peaks at overview resolution

A thin line made from every nth sample can miss large transients. For N frames
and P horizontal display bins, partition the complete frame range with edges
floor(i*N/P), i=0..P, and handle N<=P by plotting every sample. For each nonempty
bin and each channel/product, display its exact minimum and maximum FS values.
All original frames must belong to one bin; include the final partial bin and
check global envelope extrema equal the original extrema. Label the overview
as a min/max envelope; it does not preserve within-bin ordering or phase.

Compute the residual from the complete original samples in Float64 **before**
its min/max binning. Do not subtract min/max envelopes, averaged traces,
decimated signals or independently resampled waveforms. The result would not
be the original samplewise residual. Draw explicit global peak-error markers
at their exact frame/channel and show the signed residual there, even if a
single-pixel envelope stroke would otherwise be visually subtle.

## Fixed-window zoom rule

Declare a common duration once, for example 50 ms, and convert it to W frames at
each rate. A “worst RMS window” means the contiguous W-frame interval maximizing
the sum of squared full-resolution stereo residual samples, with earliest-frame
tie breaking. If N<W, use all N. Label the actual criterion and interval; do not
call a peak-centered window the worst-RMS window. A separate same-duration
peak-centered zoom can show an isolated global peak outside the RMS-selected
interval. Mark both on the full record and merge them if identical.

Plot every original sample in each zoom, with no interpolation or resampling.
Disable plotting-library path simplification and point dropping; preserve all
vertices in SVG/PDF and mark exact extrema. If a chosen window still has more
samples than pixels, the vector line retains them but cannot show every detail
on a screen: add an explicitly narrower sample-exact inset if needed. Never use
a smoothed line or a new audio delay to make the curves appear closer.

## Numerical captions and limits

Each case needs complete stereo peak error, RMS error, per-channel values,
maximum-error frame/channel/time, exact-word count and total words, all checked
against the closed raw metrics. Display peak and RMS both in FS and dBFS where
useful: 20 log10(value), with 1 FS as the amplitude reference. A zero error is -infinity
dBFS, not an undefined failure. Keep window metrics separate and label their
intervals; no zoom metric may be substituted for the complete-record result.

Use no “sonic similarity percentage.” A large samplewise residual, or its
expanded plot, does not by itself establish audibility. Audibility depends on
program level, masking, spectrum, duration and listening conditions. No
listening conclusion follows from this display plan. Any future playback must
make original versus deliberately amplified residual levels explicit and must
not describe an amplified residual as the untreated output difference.

Root can audit the overview by checking complete frame coverage and exact
global extrema, the residual against original sample subtraction, the zoom
against the unchanged source slices, and all captions against the closed
metrics. This plan changes only how existing evidence is displayed; it supplies
no model-selection or scientific gate change.
