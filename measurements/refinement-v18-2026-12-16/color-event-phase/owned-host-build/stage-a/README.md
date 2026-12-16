# Stage A preconfigure pins — complete for Root review

Root authorized metadata collection only under the arm64-only amended plan.
No output directory, CMake configure, compilation, host execution, audio
input, model prediction, experiment executor, Git change or device action occurred.
Only version/path queries and source/toolchain file inventories were executed.

Each of these inventories matched two independent file-content and metadata
passes: owned host source (3 entries), public JUCE source (4963), the selected
macOS SDK (52603), CLT usr compiler/resource/toolchain (4612), and CMake executable,
module and data tree (4379). The JUCE file contents match the prior source-plan
inventory exactly. Selected tool executables also matched repeated hashes. All
queried tool versions succeeded; relevant inherited and future explicit build
environments and exact planned argv hashes are recorded locally.

All 8489 observed symlinks retain literal targets and resolved file hashes or
directory content-tree hashes. Seven CLT diagnostic/Python links remain explicit:
six resolve to Apple Python files outside CLT usr, whose file hashes are retained;
crashlog is dangling. Root bounded these extras outside the required command
inputs because planned compiler/CMake/Ninja commands do not call them. They were
not resolved, omitted or used to claim complete operating-system closure. No new
Apple Python/system hierarchy was scanned. No required-scope or permission blocker
was observed. This assessment does not authorize configuration or compilation.

A derived directory-target table initially truncated five descendant ranges when
a sibling filename sorted before the slash-prefixed descendants. Its exact old
table remains preserved; an independent exact-target-plus-descendant-prefix check
corrected those five rows. The twice-verified raw source inventories were unchanged.
DIRECTORY-TARGET-RANGE-VERIFICATION.json records this correction explicitly.

These pins cover the agreed source/compiler/resource/linker/SDK/CMake/tool scope.
They do not snapshot every operating-system dynamic runtime library or possible
external program. Root must review this receipt before a separate configure GO.
Generated build inputs cannot be pinned until authorized configure completes;
they must receive their own receipt and review before host-target compilation.
