// This header must provide its own standard-library dependencies.
#include "../src/ColorRamp.h"
static_assert(sizeof(fatstackColor::Coefficients)==5*sizeof(float));
int main() { fatstackColor::CoefficientRamp ramp;return ramp.remaining(); }
