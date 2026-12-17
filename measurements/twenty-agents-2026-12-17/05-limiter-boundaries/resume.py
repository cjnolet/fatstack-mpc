from pathlib import Path
p=Path(__file__).resolve().parent/'run.py'
s=p.read_text()
start=s.index('build=[]\n')
prefix=s[:s.index('baseline=(S/')]
context="records=json.loads((O/'RECORDS.json').read_text())\n"
exec(compile(prefix+context+s[start:],str(p),'exec'))
