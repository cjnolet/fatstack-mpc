# One Float raw-six output-division source candidate

SOURCE ONLY. Candidate `02347bd1…` is based on rejected `94eb111a…`. It changes the identified-rate Color audio realization to one Float MUL, four Float FMAs, and one Float output division by raw `a0`. `RAW-DOT-OUTPUT-DIVISION.patch` and the reversible edit audit show the complete delta. The raw control law and every other audio path are preserved.

Accepted H2 remains raw `677e45b7…`, checkpoint `e5ca2137289f1c07e018ded9d94fc9cdd44d66e1`. All five prior V22 graphs remain rejected. The prior raw-six Double-normalized graph's failed six and 84-record outcomes remain pinned.

No builds, numerical checks, PCM reads or library loads have occurred in this packet. Root owns independent source review, final `SOURCE-FROZEN.json`, four stage GOs and execution. The new executor independently checks the fresh e5 HEAD, all 58 protected hashes/modes, locked sources, compiler metadata and Python runtime; it never imports or calls the old d546-bound executor.

Freeze contract: Root creates `SOURCE-FROZEN.json` with `source_lock_sha256` plus `independent_review: {path, sha256}`. The pinned review must contain `all_required_source_controls_pass: true`, `source_lock_sha256` and `protocol_sha256`. Each `ROOT-GO-<stage>.json` must bind `authorized: true`, `stage`, `source_freeze_sha256`, `source_lock_sha256`, and `protocol_sha256`; the existing compile/parity fields remain required by the stage. Stages are `build-baseline`, `baseline`, `build-candidate`, `candidate` with no automatic retries. The strict gates and data are identical to the inherited fixed six-record screen.

A passing screen requires later public C1/loop checks and broader validation; it does not authorize promotion, release or deployment. Source/prior scope and limitations are in `PRIOR-REVIEW.md`.
