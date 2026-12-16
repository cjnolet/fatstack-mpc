"""Owned generic microkernel adapter, not an SDK/plugin/audio renderer."""
from pathlib import Path
import ctypes,hashlib,json,subprocess
import numpy as np

HERE=Path(__file__).resolve().parent
MODELS=('gradual','fz_after_rne','fz_before_rne')
COMPILER='/Library/Developer/CommandLineTools/usr/bin/clang++'
FLAGS=['-std=c++17','-O2','-ffp-contract=off','-fno-fast-math','-fno-associative-math',
       '-shared','-dynamiclib','-nostdinc++','-isysroot',
       '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk','-isystem',
       '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1']
BUILD_DIR=HERE/'executor-build-sysroot'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify_source():
    lock=json.loads((HERE/'EXECUTOR-FROZEN-BEFORE.json').read_text())
    for path,digest in lock['files'].items():
        if sha(path)!=digest:raise RuntimeError('Frozen dependency changed: '+path)
    return lock
def require_go(path,kind):
    go=json.loads(Path(path).read_text());verify_source()
    if go.get('executor_freeze_sha256')!=sha(HERE/'EXECUTOR-FROZEN-BEFORE.json') or go.get(kind) is not True:
        raise RuntimeError('Missing explicit root GO for '+kind)
    return go
def build(go_path):
    require_go(go_path,'allow_owned_synthetic_build_math')
    out=BUILD_DIR;out.mkdir(exist_ok=False)
    library=out/'generic.dylib'
    command=[COMPILER,*FLAGS,str(HERE/'kernel.cpp'),'-o',str(library)]
    result=subprocess.run(command,capture_output=True,text=True)
    receipt=dict(command=command,returncode=result.returncode,stdout=result.stdout,stderr=result.stderr,
                 source_freeze_sha256=sha(HERE/'EXECUTOR-FROZEN-BEFORE.json'),
                 library_sha256=sha(library) if library.exists() else None)
    (out/'BUILD.json').write_text(json.dumps(receipt,indent=2)+'\n')
    if result.returncode:raise RuntimeError('Owned microkernel build failed; receipt retained')
    return receipt

class Kernel:
    def __init__(self,go_path,kind='allow_owned_synthetic_build_math'):
        require_go(go_path,kind)
        path=BUILD_DIR/'generic.dylib'
        receipt=json.loads((path.parent/'BUILD.json').read_text())
        if receipt['source_freeze_sha256']!=sha(HERE/'EXECUTOR-FROZEN-BEFORE.json'):
            raise RuntimeError('Microkernel build belongs to a different source freeze')
        expected=[COMPILER,*FLAGS,str(HERE/'kernel.cpp'),'-o',str(path)]
        if receipt.get('returncode')!=0 or receipt.get('command')!=expected:
            raise RuntimeError('Microkernel build command/status does not match frozen source')
        if receipt['library_sha256']!=sha(path):raise RuntimeError('Microkernel artifact changed')
        self.lib=ctypes.CDLL(str(path));self.environments=[]
        a=np.ctypeslib.ndpointer(dtype=np.uint32,flags='C_CONTIGUOUS')
        e=np.ctypeslib.ndpointer(dtype=np.uint64,flags='C_CONTIGUOUS')
        self.lib.render_words.argtypes=[ctypes.c_uint64,a,a,a,a,e];self.lib.render_words.restype=ctypes.c_int
        self.lib.scalar_words.argtypes=[ctypes.c_uint64,a,a,ctypes.c_uint32,ctypes.c_uint32,e];self.lib.scalar_words.restype=ctypes.c_int
        self.lib.fp_control_probe.argtypes=[e];self.lib.fp_control_probe.restype=ctypes.c_int
    def fp_probe(self):
        report=np.zeros(8,dtype=np.uint64);error=self.lib.fp_control_probe(report)
        if error:raise RuntimeError('Compiled FZ-on/gradual/restoration control failed '+str(error))
        return [int(x) for x in report]
    def render(self,c,inputs,state=(0,0)):
        x=np.ascontiguousarray(inputs,dtype=np.uint32);out=np.empty_like(x);env=np.zeros(3,dtype=np.uint64)
        if len(c)!=5 or len(state)!=2 or x.ndim!=1:raise RuntimeError('TDF2 requires five coefficients, two literal state words, one input stream')
        error=self.lib.render_words(len(x),x,out,np.array(c,dtype=np.uint32),np.array(state,dtype=np.uint32),env)
        self.environments.append([int(z) for z in env])
        if error:raise RuntimeError('Owned microkernel nonfinite/FP-environment stop '+str(error))
        return out
    def scalar(self,inputs,shift,model):
        x=np.ascontiguousarray(inputs,dtype=np.uint32);out=np.empty_like(x);env=np.zeros(3,dtype=np.uint64)
        error=self.lib.scalar_words(len(x),x,out,shift,MODELS.index(model),env)
        self.environments.append([int(z) for z in env])
        if error:raise RuntimeError('Owned scalar microkernel stop '+str(error))
        return out
