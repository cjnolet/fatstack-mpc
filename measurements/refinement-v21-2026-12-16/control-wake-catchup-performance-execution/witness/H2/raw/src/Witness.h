#pragma once
// Diagnostics only. Timed release binaries never include this header.
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>

namespace fatstackPerf {
struct Row {
    uint64_t quiet=0, expiry=0, executed=0;
    uint32_t event=0, stage=0, kind=0, seed=0, target=0, final=0;
};
inline std::array<Row,128> rows{};
inline size_t size=0;
inline bool overflow=false;
inline uint32_t bits(float value) { uint32_t result=0;std::memcpy(&result,&value,4);return result; }
inline void append(Row row) {
    if(size<rows.size()) rows[size++]=row;
    else overflow=true;
}
inline void wake(uint32_t stage,uint64_t quiet,uint64_t expiry) {
    Row row;row.event=0;row.stage=stage;row.quiet=quiet;row.expiry=expiry;append(row);
}
inline void replay(uint32_t stage,uint32_t kind,uint64_t quiet,uint64_t expiry,
                   uint64_t executed,float seed,float target,float final) {
    Row row;row.event=1;row.stage=stage;row.kind=kind;row.quiet=quiet;
    row.expiry=expiry;row.executed=executed;row.seed=bits(seed);
    row.target=bits(target);row.final=bits(final);append(row);
}
}

extern "C" __attribute__((visibility("default"))) void fatstack_perf_witness_reset() {
    fatstackPerf::size=0;fatstackPerf::overflow=false;
}
extern "C" __attribute__((visibility("default"))) const char* fatstack_perf_witness_report() {
    // Called by the harness only after all processing, outside the timer.
    static std::string text;
    text="{\"overflow\":"+std::string(fatstackPerf::overflow?"true":"false")+",\"rows\":[";
    for(size_t i=0;i<fatstackPerf::size;++i) {
        const auto& r=fatstackPerf::rows[i];char line[640];
        std::snprintf(line,sizeof(line),
            "%s{\"event\":%u,\"stage\":%u,\"kind\":%u,\"quiet\":%llu,\"expiry\":%llu,\"short\":%s,\"executed\":%llu,\"seed_word\":%u,\"target_word\":%u,\"final_word\":%u,\"absorbed\":%s}",
            i?",":"",r.event,r.stage,r.kind,
            static_cast<unsigned long long>(r.quiet),static_cast<unsigned long long>(r.expiry),
            r.quiet<r.expiry?"true":"false",static_cast<unsigned long long>(r.executed),
            r.seed,r.target,r.final,r.event==1&&r.target==r.final?"true":"false");
        text+=line;
    }
    text+="]}";return text.c_str();
}
