import os,subprocess,sys,re
from pathlib import Path
root=Path(__file__).resolve().parent
def compilepdf(name):
    env=dict(os.environ)
    for i in range(2):
        proc=subprocess.run(['xelatex','-interaction=batchmode','-halt-on-error',name+'.tex'],env=env,cwd=root,capture_output=True)
        log=(root/(name+'.log')).read_text(errors='replace')
        if proc.returncode:
            print(proc.stdout.decode(errors='ignore')[-300:]);print(log[-1400:]);raise SystemExit(proc.returncode)
    warnings=re.findall(r'(Missing character:.*|Overfull .*|LaTeX Font Warning:.*)',log)
    print(name,len(warnings),warnings[:5])
    if any('Missing character' in w for w in warnings): raise ValueError(warnings[:10])
if __name__=='__main__':
    for path in sys.argv[1:]:compilepdf(path)
