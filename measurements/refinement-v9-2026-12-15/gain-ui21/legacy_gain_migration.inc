// Old MPCP v2 states contain both dB and normalized Gain. The SDK's ordinary
// near-zero tolerance can retain an old-range normalized word after widening
// the range. Recognize that old mapping exactly and repair only this control.
// This parser observes bytes only; the SDK remains the state loader.
namespace fatstackState {
struct GainRepair { bool apply = false; float plain = 0; };

float unfusedGainPlain(float span, float normalised) {
    volatile float product = span * normalised;
    return product - span * .5f;
}

GainRepair legacyGainRepair(const void* data, VstIntPtr size) {
    GainRepair result;
    if (!data || size < 12) return result;
    const auto* bytes = static_cast<const uint8_t*>(data);
    const auto length = static_cast<size_t>(size);
    if (std::memcmp(bytes, "MPCP", 4) != 0) return result;
    size_t cursor = 4;
    auto readU32 = [&](uint32_t& word) {
        if (length - cursor < 4) return false;
        word = 0;
        for (int i = 0; i < 4; ++i) word |= uint32_t(bytes[cursor++]) << (8 * i);
        return true;
    };
    uint32_t version = 0, count = 0;
    if (!readU32(version) || version != 2 || !readU32(count)
        || count > (length - cursor) / 9) return {};
    for (uint32_t parameter = 0; parameter < count; ++parameter) {
        if (cursor == length) return {};
        const auto idLength = static_cast<size_t>(bytes[cursor++]);
        if (idLength > length - cursor) return {};
        const bool gain = idLength == 4 && std::memcmp(bytes + cursor, "gain", 4) == 0;
        cursor += idLength;
        uint32_t plainWord = 0, normalisedWord = 0;
        if (!readU32(plainWord) || !readU32(normalisedWord)) return {};
        if (!gain) continue;
        // The SDK processes duplicate IDs in order. Every later Gain entry,
        // including an invalid/nonfinite one, cancels any earlier repair.
        result = {};
        float plain = 0, normalised = 0;
        std::memcpy(&plain, &plainWord, sizeof plain);
        std::memcpy(&normalised, &normalisedWord, sizeof normalised);
        if (!std::isfinite(plain) || !std::isfinite(normalised)
            || normalised < 0.f || normalised > 1.f) continue;
        const bool oldMapping = plain == std::fma(48.f, normalised, -24.f)
            || plain == unfusedGainPlain(48.f, normalised);
        const bool newMapping = plain == fatstackParameters::gainPlain(normalised)
            || plain == unfusedGainPlain(72.f, normalised);
        if (oldMapping && !newMapping) result = {true, plain};
    }
    uint32_t extraLength = 0;
    if (!readU32(extraLength) || extraLength > length - cursor) return {};
    return result;
}
} // namespace fatstackState
