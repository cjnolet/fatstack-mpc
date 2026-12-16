# Earlier time-varying Color TDFII prototype

An additional source-only review confirms `tools/research_sample_color_schedule.py` mode4 is an earlier Color TDFII trial. Its source executes `z=b0*v+f[0]; f[0]=(b1*v-a1*z)+f[1]; f[1]=b2*v-a2*z`, with Float operands and `-ffp-contract=off`, `-fno-fast-math` compiler flags. The audio graph contains no explicit FMAs. The parameter smoother separately uses explicit FMA.

This 96kHz C.86→C.04 prototype starts at zero, retains formula-selected time-varying coefficients and bandwidth, and uses separately rounded C0 reference output as its input. Its mixed RMS/maximum residuals remain unfavorable evidence about that complete prototype. They do not establish a rejection of the proposed explicit-FMA, five-independent-Float TDF2 family under genuine causal Color isolation.

The old results are left unchanged. No arithmetic execution, build, plugin run or audio read was performed in this review.
