#!/usr/bin/env python3
"""Build FATSTACK in an isolated SDK project staging directory."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def run(*args, cwd=None):
    print("+", *map(str,args), flush=True)
    subprocess.run([str(x) for x in args], cwd=cwd, check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sdk",type=Path,default=ROOT.parent/"mpc-plugin-builder-sdk")
    p.add_argument("--artwork",type=Path,default=ROOT/"plugins/Fatstack/assets/final-approved.png")
    p.add_argument("--basic-skin",action="store_true",help="Explicitly use SDK fallback UI")
    a=p.parse_args()
    sdk=a.sdk.resolve()
    if not (sdk/"tools/build.py").is_file(): p.error("SDK checkout missing: "+str(sdk))
    if not a.basic_skin and not a.artwork.is_file(): p.error("Upload final-approved.png or explicitly use --basic-skin")
    # Never overwrite an existing SDK project; use a dedicated staging folder.
    stage=sdk/"plugins/Fatstack-build"
    if stage.exists(): p.error("Staging directory already exists; move it aside before rebuilding: "+str(stage))
    shutil.copytree(ROOT/"plugins/Fatstack",stage,ignore=shutil.ignore_patterns("build","skins","__pycache__"))
    if not a.basic_skin:
        run(sys.executable,stage/"make_custom_skin.py",a.artwork.resolve(),sdk)
        for name in ("TUI.json","Q-Links.json","background.png","knob0.png","knob1.png","knob2.png","meter.png","meter_off.png","meter_on.png","auto_on.png","auto_off.png","mix.png"):
            if not (stage/"skins"/name).is_file(): raise RuntimeError("Missing generated skin asset: "+name)
    run(sys.executable,sdk/"tools/build.py",stage,cwd=sdk)
    run(sys.executable,sdk/"tools/validate.py",stage,cwd=sdk)
    ext=".dylib" if sys.platform=="darwin" else ".dll" if sys.platform=="win32" else ".so"
    host=sdk/".sdk-tools"/("host_sim.exe" if sys.platform=="win32" else "host_sim")
    run(host,stage/"build/native"/("fatstack"+ext),"test","--seconds","3","--wav",stage/"build/test.wav",cwd=sdk)
    print("Build output:",stage/"build")
    print("No device installation performed.")
if __name__=="__main__": main()
