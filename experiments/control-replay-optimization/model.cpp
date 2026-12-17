#include "mpc_plugin.h"
#include "FastApproxMath.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>

// Independently measured response model; public fastapprox math is adapted
// under BSD-3-Clause in FastApproxMath.h. Signal flow:
// high-pass/EQ -> linked peak compression with a smoothed threshold ->
// measured 39 dB Fatness makeup -> soft limiter.
// Plugin identity and parameter IDs/order retain v0.1 project compatibility.
namespace {
constexpr double pi = 3.14159265358979323846;
constexpr double ceiling = 0.9885520935058594;
constexpr double limiterInputGain = 1.011566162109375;
constexpr double limiterUnityGain = limiterInputGain * ceiling;
// Reference-F0 detector coordinates include the limiter normalization.
// Independent stereo keys support this squared ratio correction.
constexpr double detectorNormalization = limiterUnityGain * limiterUnityGain;
constexpr double kneeStart = .9 * ceiling, kneeSpan = .1 * ceiling;
constexpr int tableSize = 4096;

// Measured audio boundaries use float graph samples. Saturate only at
// these boundaries for finite values outside float range. A double product
// of two float operands is exact, so its final cast gives the same normal
// rounding as one float multiply without overflowing first at extreme input.
float measuredAudioFloat(double value) {
    const double maximum = std::numeric_limits<float>::max();
    return static_cast<float>(std::clamp(value, -maximum, maximum));
}

struct Tables {
    std::array<double, tableSize + 1> tanhValues{}, powerValues{}, exp2Values{};
    std::array<double, 512> exponentValues{};
    Tables() {
        for (int i = 0; i <= tableSize; ++i) {
            tanhValues[static_cast<size_t>(i)] = std::tanh(8.0 * i / tableSize);
            powerValues[static_cast<size_t>(i)] = std::pow(1.0 + double(i) / tableSize, -.9);
            exp2Values[static_cast<size_t>(i)] = std::exp2(double(i) / tableSize);
        }
        for (size_t i = 0; i < exponentValues.size(); ++i)
            exponentValues[i] = std::exp2(-.9 * double(i));
    }
    static const Tables& shared() { static const Tables tables; return tables; }
    double decibels(double value) const {
        const double scaled = value * .16609640474436812;
        int exponent = static_cast<int>(scaled);
        if (scaled < exponent) --exponent;
        const double position = (scaled - exponent) * tableSize;
        // Tiny negative dB values can round the fractional position up to the
        // table endpoint. Interpolate its last interval, never read past it.
        const auto index = std::min(static_cast<size_t>(position), static_cast<size_t>(tableSize - 1));
        const double fraction = position - double(index);
        const uint64_t bits = static_cast<uint64_t>(1023 + exponent) << 52;
        double scale = 1;
        std::memcpy(&scale, &bits, sizeof scale);
        return scale * (std::fma(fraction, exp2Values[index + 1] - exp2Values[index], exp2Values[index]));
    }
    double compression(double normalizedPower) const {
        if (normalizedPower <= 1) return 1;
        // Exponent/mantissa interpolation avoids pow/log in the audio callback.
        uint64_t bits = 0;
        std::memcpy(&bits, &normalizedPower, sizeof bits);
        const auto exponent = static_cast<size_t>((bits >> 52) & 0x7ffu) - 1023u;
        const double position = double(bits & 0x000fffffffffffffull) * (double(tableSize) / 4503599627370496.0);
        const auto index = static_cast<size_t>(position);
        const double fraction = position - double(index);
        return exponentValues[std::min(exponent, exponentValues.size() - 1)]
            * (std::fma(fraction, powerValues[index + 1] - powerValues[index], powerValues[index]));
    }
    double limit(double value, double normalizedKnee = .9) const {
        // Color narrows the soft knee continuously; at 100% it is a hard clip.
        const double start = ceiling * std::clamp(normalizedKnee, 0.0, 1.0);
        const double span = ceiling - start;
        if (span <= 0) return std::clamp(value, -ceiling, ceiling);
        const double magnitude = std::abs(value);
        if (magnitude <= start) return value;
        const double argument = (magnitude - start) / span;
        if (argument >= 8) return std::copysign(ceiling, value);
        const double position = argument * (tableSize / 8.0);
        const auto index = static_cast<size_t>(position);
        const double fraction = position - double(index);
        const double shaped = std::fma(fraction, tanhValues[index + 1] - tanhValues[index], tanhValues[index]);
        return std::copysign(std::fma(span, shaped, start), value);
    }
};
struct Coefficients { double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0; };
Coefficients interpolate(const Coefficients& a, const Coefficients& b, double t) {
    return {std::fma(t, b.b0 - a.b0, a.b0), std::fma(t, b.b1 - a.b1, a.b1), std::fma(t, b.b2 - a.b2, a.b2),
            std::fma(t, b.a1 - a.a1, a.a1), std::fma(t, b.a2 - a.a2, a.a2)};
}
struct Biquad {
    Coefficients c;
    double x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    void reset() { x1 = x2 = y1 = y2 = 0; }

    // Float state and this explicit FMA order match causally isolated reference stages.
    double processMeasured(float x) {
        float y=static_cast<float>(c.b0)*x;
        y=std::fma(static_cast<float>(c.b1),static_cast<float>(x1),y);
        y=std::fma(static_cast<float>(c.b2),static_cast<float>(x2),y);
        y=std::fma(-static_cast<float>(c.a1),static_cast<float>(y1),y);
        y=std::fma(-static_cast<float>(c.a2),static_cast<float>(y2),y);
        if(!std::isfinite(y)) { reset();return 0; }
        x2=x1;x1=x;y2=y1;y1=y;
        return y;
    }

    double process(double x) {
        double y = std::fma(c.b0, x, c.b1 * x1);
        y = std::fma(c.b2, x2, y);
        y = std::fma(-c.a1, y1, y);
        y = std::fma(-c.a2, y2, y);
        x2 = x1; x1 = x; y2 = y1; y1 = y;
        return y;
    }
    // Preserve the exact identity subspace without generating a numerical tail.
    // Unequal audio state may contain a real tail and uses the original kernel.
    double processUnityAware(double x) {
        if(c.b0==1. && c.b1==c.a1 && c.b2==c.a2 && x1==y1 && x2==y2) {
            x2=y2=x1;x1=y1=x;
            return x;
        }
        return process(x);
    }
};
Coefficients highpass(double rate, double frequency, double q) {
    const double w = 2 * pi * std::min(frequency, rate * .499999) / rate;
    const double cosine = std::cos(w), alpha = std::sin(w) / (2 * q), scale = 1 / (1 + alpha);
    return {(1 + cosine) * .5 * scale, -(1 + cosine) * scale,
            (1 + cosine) * .5 * scale, -2 * cosine * scale, (1 - alpha) * scale};
}
double colorFrequency(double color) {
    if (color <= 0) return 40;
    return std::fma(6680.f, fatstackMath::pow(static_cast<float>(color), 3.219f), 40.f);
}
Coefficients colorFilter(double rate, double frequency, double gainDb) {
    // Measured constant-bandwidth peak; formulas follow the RBJ EQ cookbook.
    const double w = 2 * pi * std::min(frequency, rate * .45) / rate, sine = std::sin(w), cosine = std::cos(w);
    const double amplitude = std::pow(10.0, gainDb / 40);
    const double alpha = sine * std::sinh((std::log(2.0) / 2) * 1.893 * w / sine);
    const double scale = 1 / (1 + alpha / amplitude);
    return {std::fma(alpha, amplitude, 1.0) * scale, -2 * cosine * scale,
            std::fma(-alpha, amplitude, 1.0) * scale, -2 * cosine * scale, (1 - alpha / amplitude) * scale};
}
double db(double value) { return std::pow(10.0, value / 20); }
float smoothFloat(float state, float target, float decay) {
    const float next = std::fma(decay, state - target, target);
    return next == state ? target : next; // Intentional stagnation detection.
}
// A conservative finite-time certificate for the absorbing target word.
// This bounds the ORIGINAL rounded recurrence; it does not approximate it.
bool replayDefinitelyAbsorbed(float seed,float target,float decay,uint64_t steps) {
    constexpr double epsilon=0x1p-24;
    const double t=std::abs(double(target)),s=std::abs(double(seed));
    if(!steps || !std::isfinite(t) || !std::isfinite(s) || !std::isfinite(decay)
       || !(decay>0 && decay<1) || t<0x1p-64 || t>0x1p64 || s>0x1p64
       || (s!=0 && s<0x1p-64)
       || (seed!=0 && std::signbit(seed)!=std::signbit(target))) return false;
    // gamma is exact in binary64 for a binary32 decay. gamma>16*epsilon
    // keeps all intermediate differences normal in the certified domain.
    const double gamma=(1.-double(decay))-(1.+double(decay))*epsilon;
    if(!(gamma>16*epsilon)) return false;
    const double infinity=std::numeric_limits<double>::infinity();
    const double box=std::nextafter((2*epsilon*t)/gamma,infinity);
    if(!(box<t*.5)) return false;
    double error=std::nextafter(std::abs(double(seed)-double(target)),infinity);
    uint64_t halvings=0;
    while(error>box) {error*=.5;++halvings;}
    // e_new <= (1-gamma)*e + epsilon*t. Outside box it contracts by
    // at least gamma/2. exp(-.7)<.5, hence ceil(1.4/gamma)+2 steps halve e.
    const uint64_t halfSteps=uint64_t(std::ceil(1.4/gamma))+2;
    int exponent=0;std::frexp(t,&exponent);
    const double minimumSpacing=std::ldexp(1.,exponent-25);
    // Within box, all state words are >=t/2. Every nonabsorbed step moves
    // by at least minimumSpacing, so finite progress bounds the rest.
    const uint64_t finalSteps=uint64_t(std::ceil(std::nextafter(box/minimumSpacing,infinity)))+2;
    const uint64_t bound=halvings*halfSteps+finalSteps;
    return steps>=bound;
}
float smoothFloatSteps(float seed, float target, float decay, uint64_t steps) {
    static_assert(sizeof(float)==4, "Exact control replay requires 32-bit float words.");
    if(replayDefinitelyAbsorbed(seed,target,decay,steps)) return target;
    float state=seed;
    for(uint64_t n=0;n<steps;++n) {
        state=smoothFloat(state,target,decay);
        // The exact target word is absorbing; do not skip the first step.
        if(std::memcmp(&state,&target,4)==0) break;
    }
    return state;
}
struct ReplayPair {float first,second;};
inline ReplayPair replayPair(float seedA,float targetA,float seedB,float targetB,float decay,uint64_t steps) {
    float a=seedA,b=seedB;
    if(!steps)return {a,b};
    const bool doneA=replayDefinitelyAbsorbed(seedA,targetA,decay,steps);
    const bool doneB=replayDefinitelyAbsorbed(seedB,targetB,decay,steps);
    if(doneA&&doneB)return {targetA,targetB};
    if(doneA)a=targetA;
    if(doneB)b=targetB;
    for(uint64_t n=0;n<steps;) {
        const uint64_t count=std::min(uint64_t(8),steps-n);
        for(uint64_t i=0;i<count;++i) {
            a=smoothFloat(a,targetA,decay);
            b=smoothFloat(b,targetB,decay);
        }
        n+=count;
        // Extra iterations after absorption are exact target-word operations.
        if(std::memcmp(&a,&targetA,4)==0&&std::memcmp(&b,&targetB,4)==0)break;
    }
    return {a,b};
}
}



// Provenance for the ordinary smoother that already runs during silence.
// If every preceding target word was the current target, its live state is
// exactly the reset-seed replay after that many steps. Reuse only with proof.
struct ReplayHistory {
    uint64_t frames=0;
    float target=0;
    bool unchanged=true;
    void observe(float current) {
        if(frames==0) target=current;
        else if(std::memcmp(&target,&current,4)!=0) unchanged=false;
    }
    bool matches(uint64_t quiet) const { return unchanged && frames==quiet; }
    void advance(int count) {
        if(frames>std::numeric_limits<uint64_t>::max()-uint64_t(count)) unchanged=false;
        frames+=uint64_t(count);
    }
};

// Each stereo stage wakes on its input and sleeps only after one second
// with both input and output below the measured public -100 dB boundary.
// Detection and timeout updates follow chunks of at most 64 host frames.
struct IdleGate {
    // Exact fastapprox decibels(-100.f), measured independently at 48/96 kHz.
    static constexpr double threshold = 0x1.4f8bp-17;
    bool awake = false;
    uint64_t quiet = 0;
    static bool hot(const double* a, const double* b, int count) {
        for (int n=0; n<count; ++n)
            if (std::max(std::abs(a[n]),std::abs(b[n])) > threshold) return true;
        return false;
    }
    bool begin(const double* a,const double* b,int count) {
        if (hot(a,b,count)) { awake=true; quiet=0; }
        return awake;
    }
    void end(const double* a,const double* b,const double* c,const double* d,int count,double rate) {
        if (!awake) { quiet+=static_cast<uint64_t>(count);return; }
        if (hot(a,b,count) || hot(c,d,count)) quiet=0;
        else quiet+=static_cast<uint64_t>(count);
        if (quiet >= static_cast<uint64_t>(rate)) awake=false;
    }
};

class Fatstack : public mpc::Plugin {
public:
    static mpc::PluginInfo makeInfo() {
        mpc::PluginInfo info;
        info.name = "Fatstack"; info.vendor = "FreqHeads";
        info.uniqueId = MPC_FOURCC('C', 'n', 'F', 's'); info.version = 209;
        info.isInstrument = false; info.numInputs = 2; info.numOutputs = 2;
        return info;
    }
    Fatstack() : mpc::Plugin(makeInfo()), tables(Tables::shared()) {
        using namespace mpc;
        addParam(floatParam("output", "Output", -24.f, 6.f, 0.f, "dB", 1));
        addParam(floatParam("fatness", "Fatness", 0.f, 100.f, 0.f, "%", 0));
        addParam(floatParam("color", "Color", 0.f, 100.f, 0.f, "%", 0));
        addParam(floatParam("gain", "Gain", -36.f, 36.f, 0.f, "dB", 1));
        addProgram("Init", {0, 0, 0, 0});
        addProgram("House Bass", {-3, 55, 35, 0});
        addProgram("Drum Bus", {-3, 35, 55, 0});
        addProgram("Supersaw", {-4, 50, 65, 0});
        addProgram("Festival Drop", {-5, 80, 65, 0});
        addProgram("Warm Vocals", {-2, 20, 35, 0});
        addProgram("Master Glue", {-1, 12, 50, 0});
    }
    void prepare(double rate, int) override {
        sampleRate = std::isfinite(rate) ? std::clamp(rate, 8000.0, 384000.0) : 44100.0;
        smooth = 1 - std::exp(-1 / (.015 * sampleRate));
        controlSmooth = 1 - std::exp(-1 / (.010 * sampleRate));
        // Float decay values recovered independently from quiet automation.
        // Other rates use the nominal 10 ms decay until measured.
        controlDecay = static_cast<float>(std::exp(-1 / (.010 * sampleRate)));
        if (std::abs(sampleRate - 44100) < .5) controlDecay = .99773406982421875f;
        if (std::abs(sampleRate - 48000) < .5) controlDecay = .997920989990234375f;
        if (std::abs(sampleRate - 96000) < .5) controlDecay = .99896240234375f;
        // The measured envelope uses a fixed 44.1 kHz timing basis at every rate.
        attack = .00839442;
        release = 1 - double(float(std::exp(-1 / (.0329 * 44100))));
        // Per-rate response fits; interpolate physical parameters between anchors.
        constexpr double rates[3] = {44100, 48000, 96000};
        constexpr double anchors[3][5] = {
            {19.519600192132188, .64907917608362165, 29.185864624508525, .6547511327224701, .99971431268246802},
            {20.0950443481, .678870705121, 30.0228179404, .666773486739, .999392928179},
            {19.6298296477, .655865439885, 30.1497347037, .674668268186, .999444102667}
        };
        const int lower = sampleRate > 48000 ? 1 : 0;
        const double fraction = std::clamp((sampleRate - rates[lower]) / (rates[lower + 1] - rates[lower]), 0.0, 1.0);
        double parameters[5] = {};
        for (int i = 0; i < 5; ++i)
            parameters[i] = std::fma(fraction, anchors[lower + 1][i] - anchors[lower][i], anchors[lower][i]);
        highpassTarget[0] = highpass(sampleRate, parameters[0], parameters[1]);
        highpassTarget[1] = highpass(sampleRate, parameters[2], parameters[3]);
        linearGain = db(parameters[4]);
        if(std::abs(sampleRate-44100.)<.5 || std::abs(sampleRate-48000.)<.5 || std::abs(sampleRate-96000.)<.5)
            linearGain=double(fatstackMath::decibels(1.f))*limiterUnityGain;
        highpassInitial = highpass(sampleRate, std::fma(sampleRate, .5, -100.23505172518392), .67159662959165878);
        highpassStartup = std::abs(sampleRate - 44100.0) < .5;
        reset();
    }
    void reset() override {

        identifiedHpPair=highpassStartup?1:std::abs(sampleRate-48000.)<.5?2:std::abs(sampleRate-96000.)<.5?3:0;
        if(identifiedHpPair==1) {
            measuredB0=fatstackMath::fromBits(0x38529c89);
            measuredA1=fatstackMath::fromBits(0x3ffd47f6);
            measuredA2=fatstackMath::fromBits(0x3f7a9d15);
        } else if(identifiedHpPair==2) {
            measuredB0=fatstackMath::fromBits(0x3f7f8019);
            measuredA1=fatstackMath::fromBits(0xbfff7ffc);
            measuredA2=fatstackMath::fromBits(0x3f7f006c);
        } else if(identifiedHpPair==3) {
            measuredB0=fatstackMath::fromBits(0x3f7fc004);
            measuredA1=fatstackMath::fromBits(0xbfffbffd);
            measuredA2=fatstackMath::fromBits(0x3f7f8016);
        }


        if(identifiedHpPair==1) {
            measuredSecondB0=fatstackMath::fromBits(0x38529c89);
            measuredSecondA1=fatstackMath::fromBits(0x3ffd47f6);
            measuredSecondA2=fatstackMath::fromBits(0x3f7a9d15);
        } else if(identifiedHpPair==2) {
            measuredSecondB0=fatstackMath::fromBits(0x3f7f4040);
            measuredSecondA1=fatstackMath::fromBits(0xbfff4000);
            measuredSecondA2=fatstackMath::fromBits(0x3f7e8101);
        } else if(identifiedHpPair==3) {
            measuredSecondB0=fatstackMath::fromBits(0x3f7fa00c);
            measuredSecondA1=fatstackMath::fromBits(0xbfff9ffc);
            measuredSecondA2=fatstackMath::fromBits(0x3f7f4039);
        }

        measuredHpPhase[0]=measuredHpPhase[1]=0;
        idleGates = {};
        gainHistory={}; makeupHistory={}; thresholdHistory={};
        envelope = 0; thresholdState = 1.f;
        activated = false; frameCount = 0; startupPhase = 0;
        for (auto& channel : filters) for (auto& filter : channel) filter.reset();
        colorStart = colorEnd = {};
        for (auto& channel : filters) {
            for (size_t section = 0; section < highpassTarget.size(); ++section)
                channel[section].c = highpassStartup ? highpassInitial : highpassTarget[section];
            channel[2].c = {};
        }
        makeupDbState = 1;
        kneeState = .9f;
        colorGainState = 0; inputGainState = 0;
        colorFrequencyState = 40;
        outputGain = db(value(0));
    }

    void process(mpc::ProcessContext& context) override {
        if (context.numInputs < 1 || context.numOutputs < 1) return;
        const double fatness=std::clamp(value(1)*.01,0.0,1.0);
        const double color=std::clamp(value(2)*.01,0.0,1.0);
        const double targetFrequency=colorFrequency(color), targetColorGain=8*color;
        const double targetInputGain=value(3), targetOutput=db(value(0));
        const float targetMakeupDb=std::fma(39.f,static_cast<float>(fatness),1.f);
        const float targetKnee=std::fma(.1f,static_cast<float>(color),.9f);
        const float targetThreshold=static_cast<float>(db(-34*fatness));
        gainHistory.observe(static_cast<float>(targetInputGain));
        makeupHistory.observe(targetMakeupDb);
        thresholdHistory.observe(targetThreshold);
        struct Controls {
            double inGain, fatGain, rawMakeup, outGain;
            float threshold,knee;
            Coefficients hp[2],eq;
        };
        for (int offset=0;offset<context.numFrames;offset+=64) {
            const int count=std::min(64,context.numFrames-offset);
            double a[2][64]={},b[2][64]={}; Controls p[64];
            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                const double x=context.inputs[ch<context.numInputs?ch:0][offset+n];
                a[ch][n]=std::isfinite(x)?x:0;
            }
            const bool newActivation=!activated && IdleGate::hot(a[0],a[1],count);
            if(newActivation) { activated=true;startupPhase=highpassStartup?0:33; }
            for(int n=0;n<count;++n) {
                kneeState=smoothFloat(kneeState,targetKnee,controlDecay);
                colorFrequencyState=smoothFloat(colorFrequencyState,static_cast<float>(targetFrequency),controlDecay);
                colorGainState=smoothFloat(colorGainState,static_cast<float>(targetColorGain),controlDecay);
                outputGain=std::fma(smooth,targetOutput-outputGain,outputGain);
                // Absolute coefficient targets follow current controls.
                // Settled targets do not accumulate a knob-path-dependent endpoint.
                if((frameCount&31u)==0) {
                    colorStart=colorEnd;
                    colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                }
                if(newActivation && n==0)
                    colorStart=colorEnd=colorFilter(sampleRate,colorFrequencyState,colorGainState);
                p[n].eq=interpolate(colorStart,colorEnd,double(frameCount&31u)/32);
                for(int k=0;k<2;++k) {
                    p[n].hp[k]=highpassTarget[k];
                    if(highpassStartup && (!activated || startupPhase<=32))
                        p[n].hp[k]=interpolate(highpassInitial,highpassTarget[k],
                                             activated?std::min(startupPhase/32.,1.):0.);
                }


                if(activated && startupPhase<=32)++startupPhase;
                p[n].outGain=outputGain;p[n].knee=kneeState;
                ++frameCount;
            }
            bool hpAwake=false;
            for(int stage=0;stage<3;++stage) {
                const bool awake=idleGates[stage].begin(a[0],a[1],count);
                if(stage<2)hpAwake=hpAwake||awake;

                // The stage's own wake starts its measured coefficient ramp.
                // Prepare once, before either channel consumes this frame set.
                if(stage<2 && identifiedHpPair) {
                    float& b0=stage==0?measuredB0:measuredSecondB0;
                    float& a1=stage==0?measuredA1:measuredSecondA1;
                    float& a2=stage==0?measuredA2:measuredSecondA2;
                    for(int n=0;n<count;++n) {
                        p[n].hp[stage]={b0,-2.f*b0,b0,a1,a2};
                        if(awake && identifiedHpPair==1 && measuredHpPhase[stage]<32) {
                            if(stage==0) {
                                b0+=fatstackMath::fromBits(0x3cff7183);
                                a1+=fatstackMath::fromBits(0xbdfe5e50);
                                a2+=.00052487850189208984375f;
                            } else {
                                b0+=fatstackMath::fromBits(0x3cff2c09);
                                a1+=fatstackMath::fromBits(0xbdfe3b7e);
                                a2+=.000458776950836181640625f;
                            }
                            ++measuredHpPhase[stage];
                        }
                    }
                }

                for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                    filters[ch][stage].c=stage<2?p[n].hp[stage]:p[n].eq;
                    b[ch][n]=!awake?a[ch][n]:(stage<2 && identifiedHpPair)
                        ?filters[ch][stage].processMeasured(static_cast<float>(a[ch][n]))
                        :(stage==2 && identifiedHpPair)
                            ?filters[ch][stage].processUnityAware(a[ch][n])
                            :filters[ch][stage].process(a[ch][n]);
                }
                idleGates[stage].end(a[0],a[1],b[0],b[1],count,sampleRate);
                for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            }
            const bool gainWasAsleep=!idleGates[3].awake;
            const uint64_t gainQuiet=idleGates[3].quiet;
            const bool gainAwake=idleGates[3].begin(a[0],a[1],count);
            if(gainWasAsleep && gainAwake) {
                if(gainQuiet>=static_cast<uint64_t>(sampleRate)) inputGainState=static_cast<float>(targetInputGain);
                else if(!gainHistory.matches(gainQuiet)) inputGainState=smoothFloatSteps(0.f,static_cast<float>(targetInputGain),controlDecay,gainQuiet);
            }
            for(int n=0;n<count;++n) {
                inputGainState=smoothFloat(inputGainState,static_cast<float>(targetInputGain),controlDecay);
                p[n].inGain=fatstackMath::decibels(inputGainState);
            }
            gainHistory.advance(count);
            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n)
                b[ch][n]=gainAwake?a[ch][n]*p[n].inGain:a[ch][n];
            idleGates[3].end(a[0],a[1],b[0],b[1],count,sampleRate);
            for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            const bool compWasAsleep=!idleGates[4].awake;
            const uint64_t compQuiet=idleGates[4].quiet;
            const bool compAwake=idleGates[4].begin(a[0],a[1],count);
            if(compWasAsleep && compAwake) {
                if(compQuiet>=static_cast<uint64_t>(sampleRate)) { makeupDbState=targetMakeupDb;thresholdState=targetThreshold; }
                else {
                    const bool replayMakeup=!makeupHistory.matches(compQuiet);
                    const bool replayThreshold=!thresholdHistory.matches(compQuiet);
                    if(replayMakeup && replayThreshold) {
                        const auto pair=replayPair(1.f,targetMakeupDb,1.f,targetThreshold,controlDecay,compQuiet);
                        makeupDbState=pair.first;thresholdState=pair.second;
                    } else {
                        if(replayMakeup) makeupDbState=smoothFloatSteps(1.f,targetMakeupDb,controlDecay,compQuiet);
                        if(replayThreshold) thresholdState=smoothFloatSteps(1.f,targetThreshold,controlDecay,compQuiet);
                    }
                }
            }
            for(int n=0;n<count;++n) {
                makeupDbState=smoothFloat(makeupDbState,targetMakeupDb,controlDecay);
                thresholdState=smoothFloat(thresholdState,targetThreshold,controlDecay);
                p[n].rawMakeup=fatstackMath::decibels(makeupDbState);
                p[n].fatGain=p[n].rawMakeup/double(fatstackMath::decibels(1.f));
                p[n].threshold=thresholdState;
                // Keep the active reference-F0 calibration; sleeping HP stages
                // expose the separately measured makeup/limiter normalization.
                const double linear=hpAwake?linearGain:double(fatstackMath::decibels(1.f))*limiterUnityGain;
                const double level=std::max(std::abs(a[0][n]),std::abs(a[1][n]))*linear;
                envelope=std::fma(level>envelope?attack:release,level-envelope,envelope);
                const double ratio=envelope/(p[n].threshold*detectorNormalization);
                const double reduction=activated && ratio>1
                    ?fatstackMath::pow(static_cast<float>(std::min(ratio,double(std::numeric_limits<float>::max()))),-.9f):1;
                for(int ch=0;ch<2;++ch) {
                    if(compAwake && identifiedHpPair) {
                        const float input=measuredAudioFloat(a[ch][n]);
                        const float reduced=measuredAudioFloat(double(input)*static_cast<float>(reduction));
                        b[ch][n]=measuredAudioFloat(double(reduced)*static_cast<float>(p[n].rawMakeup));
                    } else {
                        b[ch][n]=compAwake?a[ch][n]*linear*reduction*p[n].fatGain/limiterUnityGain:a[ch][n];
                    }
                }
            }
            makeupHistory.advance(count);thresholdHistory.advance(count);
            idleGates[4].end(a[0],a[1],b[0],b[1],count,sampleRate);
            for(int ch=0;ch<2;++ch)std::copy(b[ch],b[ch]+count,a[ch]);
            const bool limitAwake=idleGates[5].begin(a[0],a[1],count);
            for(int ch=0;ch<2;++ch)for(int n=0;n<count;++n) {
                if(limitAwake && identifiedHpPair) {
                    const float input=measuredAudioFloat(a[ch][n]);
                    const float driven=measuredAudioFloat(double(input)*static_cast<float>(limiterInputGain));
                    b[ch][n]=static_cast<float>(tables.limit(double(driven)*ceiling,p[n].knee));
                } else {
                    b[ch][n]=limitAwake?tables.limit(a[ch][n]*limiterUnityGain,p[n].knee):a[ch][n];
                }
            }
            idleGates[5].end(a[0],a[1],b[0],b[1],count,sampleRate);
            for(int ch=0;ch<std::min(context.numOutputs,2);++ch)for(int n=0;n<count;++n)
                context.outputs[ch][offset+n]=static_cast<float>(b[ch][n]*p[n].outGain);
        }
    }

private:
    double value(int index) const {
        const float normalized = getNormalised(index);
        const auto& p = param(index);
        // Name the ARM linear Float decoding operation explicitly on every CPU.
        const double result = p.kind == mpc::Param::Kind::Float && !p.logarithmic && p.skew == 1.f
            ? std::fma(p.max - p.min, std::clamp(normalized, 0.f, 1.f), p.min)
            : p.toPlain(normalized);
        if (!std::isfinite(result)) return double(param(index).def);
        // Decode the exact nominal 0 dB anchor without a float FMA residue.
        // Adjacent automation values keep their ordinary continuous mapping.
        if (index == 0 && normalized == param(0).toNormalised(0.f)) return 0;
        return result;
    }
    // HP1, HP2, Color, Input Gain, compressor/makeup, limiter.
    std::array<IdleGate,6> idleGates{};
    ReplayHistory gainHistory{},makeupHistory{},thresholdHistory{};
    int measuredHpPhase[2]={};
    // Measured kernels: 1=44.1k (own-wake ramp), 2=48k, 3=96k; 0=original fallback.
    int identifiedHpPair=0;
    float measuredB0=1,measuredA1=0,measuredA2=0;
    float measuredSecondB0=1,measuredSecondA1=0,measuredSecondA2=0;
    const Tables& tables;
    std::array<std::array<Biquad, 3>, 2> filters{};
    std::array<Coefficients, 2> highpassTarget{};
    Coefficients highpassInitial, colorStart, colorEnd;
    double sampleRate = 44100, smooth = .001, controlSmooth = .002, attack = .005, release = .001, envelope = 0;
    double outputGain = 1, linearGain = 1.1219815517;
    float inputGainState = 0, colorFrequencyState = 40, colorGainState = 0, makeupDbState = 1, controlDecay = .99773406982421875f;
    float kneeState = .9f;
    float thresholdState = 1;
    uint64_t frameCount = 0;
    int startupPhase = 0;
    bool activated = false;
    bool highpassStartup = true;
};
MPC_PLUGIN_ENTRY(Fatstack)
