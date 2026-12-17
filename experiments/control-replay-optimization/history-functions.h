#include <cstdint>
#include <cstring>
#include <limits>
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
