# Independent raw Float output-division audit

**Audit PASS; candidate remains REJECTED.** All six fresh baseline buffers match every accepted H2 cache word and every original metric. Independently recomputed candidate/baseline full-stereo, both channels, prefix, first100ms and complete post100ms/tail metric dictionaries match the producer exactly. All WAV/raw hashes and unchanged gate booleans agree; no metric dictionary difference was found.

The fixed screen fails exactly the three Color100 full-RMS nonregression gates. Every Color25 gate passes, and all six complete peak errors improve. No threshold was relaxed.

| Record | H2 peak FS | Candidate peak FS | H2 RMS FS | Candidate RMS FS | Result |
| --- | ---: | ---: | ---: | ---: | --- |
| grid_F0_C1_G4 | 0.055833697319 | 0.00275465846062 | 0.00764697889029 | 0.000400922563438 | PASS |
| grid_F2_C1_G4 | 0.088911652565 | 0.0147675275803 | 0.0105267171705 | 0.000682632841764 | PASS |
| grid_F4_C1_G4 | 0.116742864251 | 0.0406739115715 | 0.0142405064409 | 0.00119584441245 | PASS |
| grid_F0_C4_G4 | 0.000101149082184 | 0.000100195407867 | 1.71035318645e-05 | 1.71115799385e-05 | RMS regression |
| grid_F2_C4_G4 | 6.75916671753e-05 | 5.68032264709e-05 | 4.18706423265e-06 | 5.01228916007e-06 | RMS regression |
| grid_F4_C4_G4 | 0.000102818012238 | 9.54866409302e-05 | 5.61533575407e-06 | 6.41460314691e-06 | RMS regression |

Coverage: all six known 96kHz/immediate/block128 selection records, twelve complete output buffers (14,976,000 Float32 words), six references, six accepted caches and the shared original input; 25 unique PCM files were hashed. Original stereo levels and all 624,000 frames per record remain intact. No alignment, gain fitting, normalization, delay correction, trimming, producer import, DSP/reference render or library load occurred.

Thirteen independent receipt-link/disposition checks pass. Fresh baseline and both build stages have successful audits; candidate failure is the expected scientific-screen assertion, while its final source/runtime audit passes. All six completed failure rows/output hashes are preserved. No false scientific pass or latent receipt-verification failure was found. Full runtime/package guards were not rerun by this auditor; their existing receipt status and hashes were checked. This is known-data verification, not sonic identity or promotion.

Root reviewed the independent auditor source before execution. Source/input/runtime metadata were pinned before any audit PCM read. The original interrupted attempt remains separate and was not adopted. Accepted production DSP is unchanged.

- Auditor source SHA-256: `87a426251fa4db0d94d567f5a50e3e2da8b952456c1ea174c3bb0cc404c004e1`
- Source-before SHA-256: `644bff7adad779893051aad48cfa17075b12a15c7e4c0d224425ea9af6897b37`
- Full audit results SHA-256: `aba030017316967fe06454e30f02665e426a6b46fb9e26bc5c3a9deba9c6acf2`
- Metadata consistency SHA-256: `2c7a35c1657e41c81e90b86024ad5966f6be1b5ea49107751729abbb8074eea4`
