#include "mpc_plugin.h"
#include "build/H1/FloatGainMapping.h"
extern "C" float oldDecoded(float n) { mpc::Param p;p.min=-24;p.max=24;return p.toPlain(p.toNormalised(std::fma(48.f,n,-24.f))); }
extern "C" float newDecoded(float n) {return fatstackParameters::gainPlain(fatstackParameters::gainNormalised(std::fma(72.f,n,-36.f)));}
extern "C" float inverseRoundtrip(float n) {return fatstackParameters::gainPlain(fatstackParameters::gainNormalised(fatstackParameters::gainPlain(n)));}
