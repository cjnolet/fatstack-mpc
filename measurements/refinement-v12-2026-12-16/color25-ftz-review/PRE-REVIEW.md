# Independent FTZ observer review checklist

Scope: source/mathematical audit only, before actual/reference C25 output. No coefficient search, kernel execution, target algebra, output inspection or production mutation. The original failed physical-study receipt remains immutable.

Owned SDK source: `mpc-plugin-builder-sdk/framework/mpc_plugin.h` lines73–110 sets ARM/AArch64 FZ bit24 and x86 FTZ|DAZ0x8040, saving/restoring the prior register. It does not prove the reference plugin's private arithmetic, intermediate precision, or underflow policy.

The successor must preserve all16384+37 tail frames and raw zero signs. A passed inverse is necessary scalar-coordinate compatibility only, with real/non-Float alternatives and FTZ/DAZ ambiguity retained. It does not establish Float state, LTI, a stationary kernel, zero state, or absence/location of forcing. The old V11 extraction false and original native study failure stay false.

Checks when proposal/code is frozen:

- Define input DAZ and output flush exactly, including whether tininess is detected before or after RNE. Address the normal/subnormal midpoint. A union of modes remains a necessary observer only; never claim a unique private mode from per-sample union feasibility.
- Preserve sign when DAZ/FTZ maps a finite negative operand/result to zero. +0 and -0 are distinct words; the same positive scalar preserves that sign. Opposite zero signs between scalar observations cannot be common-Float-compatible under a single sign-preserving scalar map.
- Represent full inverse sets as exact ordered-Float rank intervals with cardinalities and endpoint words; no representative truncation/enumeration. Explicitly retain large zero plateaus and subnormal alternatives.
- Normal/normal observations must reproduce the old exact inverse, not widen to arbitrary extra words. Gradual mode guards must reproduce old arithmetic.
- Exact boundary/control expectations must be derived with rational RNE, not selected from native target data. Both signs, signed zeros, smallest/largest subnormals, normal boundaries, midpoint/tie neighbors, and mixed zero/nonzero pairs require controls.
- Joint compatibility must retain one scalar graph/policy interpretation consistently. Empty intersections remain failures. A feasible common real cell does not imply a common Float word.
- Every gate/result must retain counts, indices, mode alternatives, empty/unresolved sets and full raw scores; no tail omission, norm/gain fit or recorded-zero addition.
