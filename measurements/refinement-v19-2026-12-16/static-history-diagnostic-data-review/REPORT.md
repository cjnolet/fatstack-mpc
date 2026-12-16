# Static-history diagnostic: independent completed-data review

All20 primary pairs and all fixed raw windows were recomputed; 20/20 retain their original1e-6FS raw failure. All144 contrast families,864 contrast windows and every16421x2 archived Float64 tail match. Metric/source-word mismatches: 0.

| Role / Gain | Positive-full LEFT onset cold → silent | Background B peak FS | History ΔD positive-full peak FS |
| --- | --- | ---: | ---: |
| actual_h0 / quarter | `0x36002898` → `0x36002898` | 0.01326645026 | 0 |
| actual_h0 / eighth | `0x35802898` → `0x35802898` | 0.01526365243 | 0 |
| reference / quarter | `0x36002884` → `0x36002894` | 0.01326857507 | 2.383092612e-10 |
| reference / eighth | `0x35802884` → `0x35802894` | 0.01526526152 | 1.191546306e-10 |

The reference has a small stored history-conditioned matched-zero response difference beyond the changed raw background under these fixed probes; H0 onset equality does not establish complete-tail equality. Sign/half/gain observations and all extra-tail samples remain in the unfiltered outputs.

These are public output diagnostics from one stored acquisition per history. Output rounding, state/forcing and process/acquisition context remain possible mechanisms; there is no exact-cell/private-model decision, fitted response, normalization, corrected audio or new algorithm selected. All full raw failures remain failures.
