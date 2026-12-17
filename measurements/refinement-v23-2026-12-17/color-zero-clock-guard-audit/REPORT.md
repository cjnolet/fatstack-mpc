# Independent clock/guard and period256 audit

PASS. The independent auditor imported no producer module, model, library or plugin. Source, completed metadata and declared runtime were pinned before its first PCM read. One numeric audit attempt completed in about12seconds. All original raw scores and null/non-null observations remain descriptive; no promotion, private clock or forcing recovery is inferred.

Coverage verified:36 complete raw outputs,2 inputs and12 oldA cache files; all12 actual/native fullword pairs;18 repeat pairs;12 complete primary score rows;36 full stereo/channel/window context contrasts and LEFT first-difference rows;36 records ×24 fixed window/lag pairs including exact sign-bit negation;87,840 main phase rows and36,864 phase256 rows. All file/raw-word hashes and every audited metric agree exactly. Full original windows and tails remain, with no alignment, gain fit, trim, normalization or correction.

Reference LEFT findings reproduce the producer: B−A is word-exact for all four Color/repeat records. C−B and C−A first word and numeric differences occur at frame64 in every corresponding record. RIGHT guard-edge and callback interventions do not uniquely identify a private source or placement.

| Reference C−B, repeat A | LEFT peak difference | LEFT RMS difference |
|---|---:|---:|
| c000 | 6.54486476476e-18 | 1.60411784249e-18 |
| c025 | 6.82930901636e-18 | 1.64638427763e-18 |

All12 A cache controls pass, with A jobs preceding every B/C attempt. The pinned acquisition source checks each A immediately and requires all four cache-word controls before launching B/C; ordered successful attempts and exact cache rows agree. The independent audit checks these source/receipt relationships, rather than claiming wall-clock timestamps absent from the receipts. All five stage GO/authorization/prerequisite/freeze/runtime chains and the additive result/runtime links agree. All24 plugin manifest latencies are0, without compensation.

The metadata pin helper initially stopped before any PCM or SOURCE-BEFORE because it expected the older canonical_file_modes field. Its source/failure are retained; the corrected helper uses this packet’s full canonical_modes values. Numeric audit source and scientific formulas did not change after the source pin. The declared Python identity/package file set and all58 canonical hashes/full modes passed before execution. Producer runtime guards were checked through immutable successful receipts rather than imported or re-executed.
