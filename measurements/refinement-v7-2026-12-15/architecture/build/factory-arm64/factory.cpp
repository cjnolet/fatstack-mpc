#include "mpc_plugin.h"
#undef MPC_PLUGIN_ENTRY
#define MPC_PLUGIN_ENTRY(PluginClass)
#include "Fatstack.cpp"
#include <fstream>

int main(int argc,char** argv) {
    if (argc!=2) return 2;
    Fatstack factory;
    std::ofstream output(argv[1],std::ios::binary);
    for(int program=0;program<factory.numPrograms();++program) {
        factory.setProgram(program);
        for(int parameter=0;parameter<factory.numParams();++parameter) {
            const auto& p=factory.param(parameter);
            float normalized=factory.getNormalised(parameter);
            float row[]={normalized,factory.get(parameter),std::fma(p.max-p.min,normalized,p.min)};
            output.write(reinterpret_cast<char*>(row),sizeof(row));
        }
    }
    return !output;
}
