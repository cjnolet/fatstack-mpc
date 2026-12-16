# Read-only V12 closeout review

The accepted checkout was clean at 5aad707bcce05f116f78dc4a8e0ceaee29ea62e1.
All 57 protected runtime files match that commit's full Git blob bytes and modes.
Canonical raw source is SHA256
094ab6adf4a71f3d5a1e1dfc22bfb137eb2d880c4c1735dfb26636ef736d7b5b.
The check read Git only from the authoritative worktree and did not use staging's
old source. See RUNTIME-BASELINE-READONLY.json.

PROVISIONAL-INVENTORY.json records the completed source/text paths and local-only
artifact exclusions before new closeout scripts were prepared. Its 302 selected
text paths total 3.275 GB. The active color25-kernel subtree was deliberately
skipped entirely: no active output was read. It is not a final selection and must
not be mistaken for a kernel completion receipt.

The source adaptations in ../closeout retain the proven V11 streaming compressor,
round-trip checks, hash sink, path aliases, strict transfer refusal and staged blob
audit. Changes are V12 paths/base/readiness aliases, explicit binary word-array
suffixes, and compression of large JSONL alongside JSON. Do not run unchanged V11
scripts: their old base, prefix, readiness aliases and actual destination refusal
are intentionally fixed to V11.

Before root finalizes: finish the kernel disposition and independent review,
update the V12 README's stale In progress claims, keep the original underflow,
serialization and failed compiler attempts, pin final reports in ROOT-READY, then
freeze the source tree. Do not rewrite hashes or absolute paths in old freezes.
Do not edit docs/REFERENCE-MATCHING-POLICY.md, which current freezes bind. No isolated
conditional success establishes whole-plugin identity, and raw/full/tail failures
remain failures. Full kernel tie lists and partial stop logs must remain selected.

Provenance risks: compressed aliases must restore exact original paths; per-file
JSON records must not be summarized away; stdout/stderr/build failures and copied
licenses belong in the evidence. Existing source hashes include original whitespace,
so preserve it with named exceptions instead of formatting it. A new README and
closeout tools get no such exception. Excluded WAV/array/library bytes remain local;
keep their existing immutable path/hash receipts. Reserve final self metadata from
self hashes. The copied index audit must verify actual staged Git blobs, not merely
worktree contents. Commit with task-only unsigned flags; global signing stays true.
