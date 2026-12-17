# Research archive check-in

This is the completed five-agent research archive described in [the report](README.md). Its source/text evidence is copied byte-for-byte from the original local experiment folders. `ARCHIVE-MANIFEST.json` records every copied hash; `RETAINED-LOCAL.json` records the generated payloads kept locally. No audio, compiled library, executable or numerical array is committed.

These experiments tested accepted H2 at checkpoint `e5ca2137289f1c07e018ded9d94fc9cdd44d66e1`, raw source SHA256 `677e45b706936d68c1b422796b3e2656cdaa491eb0a1277d6c6347b493c9e8d6`. The check-in branch starts from newer remote main `83ead838`. It adds research evidence only and preserves the newer main DSP, UI, defaults and CPU work. Reports use “accepted” or “current” relative to their frozen experimental baseline; they do not assert that H2 is the current main implementation.

None of the five experiments is promoted to runtime code. The accelerator's gain at an extreme internal rate does not cancel its ordinary-rate regressions. The compressor's isolated numerical improvement does not establish audible improvement and retains all wider regressions.

Scripts and frozen records retain original absolute local paths so historical hashes remain valid. Reproduction requires the recorded local data/dependencies or an explicitly documented path remapping; this is not a self-contained audio corpus. Paths named in historical manifests are evidence, not permission to modify another checkout.

Archived `session.py` and its original preservation audit refer to the pre-check-in repository state; subsequent Git operations for this authorized check-in intentionally change repository refs. No production source is modified by this archive.

Frozen unified patches retain literal whitespace in their context lines. The scoped `.gitattributes` disables whitespace warnings for these patch evidence files so their locked hashes remain unchanged. Source and report whitespace checks remain enabled.
