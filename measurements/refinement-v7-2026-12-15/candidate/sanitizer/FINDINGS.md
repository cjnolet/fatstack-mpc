# Frozen 0.2.7 candidate native sanitizer validation

The actual frozen metadata-207 source passes AddressSanitizer and UndefinedBehaviorSanitizer at O1 and O3. Every established assertion and all v6 block-edge, own-wake and frozen public-fixture assertions are retained. No sanitizer diagnostic occurred.

Candidate SHA-256: `ced2fbc53d2e99fdeddacf2992fad0de21e7e36ca637c7840bc34cf210213857`.

Unchanged `FastApproxMath.h` SHA-256: `045045860b5fbb610c57577b8781e4450ddf5c80eace18657dce2f45b2df6ed4`.

## Coverage and results

Each optimization build passes 3,726,800 finite/bounded stress sample checks and 304,920 separate/in-place comparisons. Maximum alias error is zero. The unchanged suite covers fixed float math golden values, lookup boundaries, the Color-dependent limiter, nonfinite audio/parameters/rates, reset and negative input-gain settling. Peak stress output is 1.972420692443848, below the existing 2.0 limit.

The O3 extension additionally passes:

| Check | Count/result |
| --- | ---: |
| Rate/I-O combinations | 44 |
| Edge frames | 5,050,660 |
| Edge output comparisons | 7,575,990 |
| Buffer-canary checks | 2,829,312 |
| Zero-frame null-buffer calls | 484 |
| Mono-to-stereo comparisons | 1,262,665 |
| Edge in-place maximum error | 0 |
| Delayed own-wake cases | 9 |
| First-wake sample checks | 18, exact |
| Own-wake reset/alias checks | 1,920, exact |
| Strict idle-gate contracts | 35 |
| Frozen public-audio fixtures | 32 |
| Complete fixture sample checks | 734,476 |
| Numerically exact fixture samples | 728,064 |
| Fixture maximum error | 1.000000045813705e-18 FS |
| Fixture alias comparisons | 367,238, exact |

The edge sequence includes 0, 1, 31, 63, 64, 65, odd block sizes and sizes above the prepared block. Mono/stereo, inactive output preservation, in-place use, moving controls, reset and one-second idle timeout/reentry assertions pass. Delayed HP2 wake is tested at delays 1/7/31/32/33/63/64/65/79; zero-frame calls must preserve state. Idle contracts include strict threshold equality, the next float above it, hot final partial-block samples, independent gates and output tails.

The same 32 previously frozen independent public-audio fixtures are replayed at their original rates, blocks and warmups, then repeated in-place after reset. Every complete sample is checked. The maximum fixture error is the existing 44.1 kHz preactivation floor, within its previously declared 2e-18 allowance; 48/96 kHz fixtures require zero error. No masks, trimming, alignment, gain fitting or new reference render is used. These counts and numerical errors reproduce the v6 sanitizer results.

## Provenance and limits

`results/DECLARATION.json` pins the actual candidate, unchanged header, model lock and all reused harness files before compilation. `results/FIXTURES.json` pins all input/reference files. The baseline C++ body is reused unchanged from `tools/test_model_v2.py`; the extended body adds the unchanged v5 edge and v6 helper/own-wake/fixture text. Only the source include and fixture path literals are substituted. The final audit independently checks that the generated C++ bodies equal the previous v6 bodies after normalizing the source include path.

Both builds use `-ffp-contract=off`, `-fno-fast-math`, `-fsanitize=address,undefined` and `-fno-sanitize-recover=all`. Exact source/header snapshots, generated harnesses, compiler commands, optimization levels, binary hashes, exit codes and complete stdout/stderr are retained locally. macOS ASan leak detection is disabled; address and undefined-behavior checks remain active and stop on the first finding.

All pinned source, header, model-lock, harness and fixture files remain unchanged. This runtime regression does not establish Sausage Fattener equivalence or replace the actual VST audio/architecture validations. No candidate/root product, SDK, UI, Git, device or deployment writes were performed. The checkpoint manifest includes source/text evidence; compiled executables and dSYM files remain local.
