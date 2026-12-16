# Measured spectrum comparisons

These are post-hoc charts of the completed, hash-pinned V14 measurements, using the accepted raw/Desktop 0.2.9 core and Sausage Fattener 1.4.1.0. No new plugin/model/audio render, fit, normalization, gain correction, alignment or delay compensation is introduced. Original spectral tables and complete-record scores remain exact.

The full set covers **20 Hz–20 kHz at 96 measured tones**, Color 0/12.5/25/50/75/100%, 44.1/48/96 kHz, immediate/silent startup, and full/half quiet probe levels: 72 setting combinations. Fatness is fixed at zero and public Gain at the measured quarter setting (about −12.04 dB); FATSTACK Output is nominal 0 dB. These plots do not establish performance at every Fatness/Gain/drive setting.

## Reading the charts

The main pages show the measured output/input magnitude of the complete plugin. Teal is Sausage Fattener, dashed purple is FATSTACK. The small lower panels show **FATSTACK minus reference in dB**, with one shared vertical scale across every page; positive means FATSTACK has more gain at that measured frequency. Both two-second analysis periods are retained: bold is the second, faint is the first. Plots use channel zero; the export keeps both channels and periods.

Orange crosses retain a failed between-period stability test in either product. They are not missing bins and are not a sonic-match pass/fail threshold. All 400 original role-specific failures remain retained, including the 96 kHz bins at 20–34.5 Hz. Every plotted response bin is defined. Lines connect measured tones; no response curve is fitted.

The Color-EQ overview is explicitly a secondary Color/matched-Color-zero ratio within each plugin. Color zero is therefore flat by definition there. The absolute pages and phase-mismatch page keep whole-plugin comparison separate. A zero spectral difference in a displayed window does not prove sample identity of the entire recording, including its tail.

## Chart gallery

| Sample rate | Immediate, full | Silent start, full | Immediate, half | Silent start, half |
| --- | --- | --- | --- | --- |
| 44.1 kHz | [SVG](readable/figures/spectrum-44100-immediate-full.svg) | [SVG](readable/figures/spectrum-44100-silent-first-full.svg) | [SVG](readable/figures/spectrum-44100-immediate-half.svg) | [SVG](readable/figures/spectrum-44100-silent-first-half.svg) |
| 48 kHz | [SVG](readable/figures/spectrum-48000-immediate-full.svg) | [SVG](readable/figures/spectrum-48000-silent-first-full.svg) | [SVG](readable/figures/spectrum-48000-immediate-half.svg) | [SVG](readable/figures/spectrum-48000-silent-first-half.svg) |
| 96 kHz | [SVG](readable/figures/spectrum-96000-immediate-full.svg) | [SVG](readable/figures/spectrum-96000-silent-first-full.svg) | [SVG](readable/figures/spectrum-96000-immediate-half.svg) | [SVG](readable/figures/spectrum-96000-silent-first-half.svg) |

- [Color EQ shapes across all rates and histories](readable/figures/color-eq-shapes-all-rates.svg)
- [Phase mismatch across all rates and histories](readable/figures/phase-mismatch-all-rates.svg)
- [All-setting error summary and complete raw recording errors](readable/settings-summary.csv)

Local PNGs and the 14-page `readable/FATSTACK-versus-Sausage-Fattener-spectra.pdf` provide convenient previews/export. Their exact hashes are in [the final chart receipt](readable/CHARTS-COMPLETE.json); binaries remain local, while standalone SVGs and generation sources are retained. The large all-bin CSV is preserved losslessly by the iteration archive helper with its original path alias.

The largest measured magnitude mismatch in this set is 0.25798239925455135 dB; the largest phase mismatch is 1.5161202522170711 degrees. They occur in the immediate-start 96 kHz/Color 25% neighborhood. The silent-start Color-25 maximum is about 0.01015 dB. These are spectral diagnostics, not a similarity percentage or proof of audibility/inaudibility. All 84 complete V14 recordings remain non-identical, including high-drive controls outside these quiet-probe pages.

The original layout's crowded footer is preserved alongside its source and artifacts. [The readable-layout patch](READABLE-LAYOUT.patch) changes only output location and layout spacing; both numerical CSV exports remain byte-identical. Independent data/plot review is retained in `../spectrum-data-review/`.
