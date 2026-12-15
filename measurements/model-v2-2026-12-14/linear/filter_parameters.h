// Independently measured black-box filter approximations; see filter_parameters.json.
#pragma once
namespace fatstack_linear_fit {
struct HighPassFit { double sampleRate, f1, q1, f2, q2, gainDb; };
inline constexpr HighPassFit nominal{44100.0,19.52900643,0.64804732,29.15547897,0.65506374,0.99971431};
inline constexpr HighPassFit perRate[] = {
    nominal,
    {48000.0,20.30013566,0.66095368,29.54860867,0.67167765,0.99936164},
    {96000.0,17.7753621,0.50593149,29.25008099,0.76024463,1.02735395}
};
inline constexpr double colorFrequencyOffset=40.0781314;
inline constexpr double colorFrequencyScale=6679.16488;
inline constexpr double colorFrequencyExponent=3.21940381;
inline constexpr double colorBandwidthOctaves=1.893;
inline constexpr double colorPeakDb=8.0;
} // namespace fatstack_linear_fit
