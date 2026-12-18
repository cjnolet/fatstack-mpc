// This header must provide its own standard-library dependencies.
#include "../src/ColorFilter.h"
int main() { return fatstackColor::peaking(48000.,1000.f,2.f,.71f)[0]>0.f?0:1; }
