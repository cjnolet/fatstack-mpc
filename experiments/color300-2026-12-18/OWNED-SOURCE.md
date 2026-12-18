# Generic conditional Float kernel

`conditional_float_kernel.cpp` is byte-identical to the owned solver/replay kernel used by worker 014 and the numbered leaf workers. It contains no measured reference coefficients, audio or proprietary implementation. Its SHA-256 and the original source path are recorded in `SOURCE-DATA-PINS.json`.

The graph rounds `current + bias` to Float, multiplies by the first coefficient, then performs four explicit Float fused multiply-adds using clean input lags and output lags. `search` tests an explicitly bounded independent integer-word box; `search_coupled` tests a bounded invertible integer-coordinate box suitable only for the declared coefficient exponent spacings. Jury inequalities reject unstable stationary denominators. Search time/tuple caps return an incomplete result, not a global exclusion.

`replay` receives coefficients, input samples, two clean input lags, two output lags and a supplied bias sequence from its caller. Those supplied states are why exact replay is conditional. Nothing in this source infers a complete private controller or generates a Color algorithm from reset. Source-known recovery controls precede reference searches in the recorded study.

The local study built it using C++17, optimization, `-fno-fast-math` and `-ffp-contract=off`; explicit `std::fma` calls remain fused. A representative macOS compile command is:

```
clang++ -std=c++17 -O3 -fno-fast-math -ffp-contract=off -dynamiclib conditional_float_kernel.cpp -o /tmp/conditional_float_kernel.dylib
```

Compilation alone does not reproduce the study or validate a private reference. The input/state/diagnostic tuple data deliberately remain local and outside the product build. Do not use measured coefficient members as runtime lookup data.
