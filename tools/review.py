"""Screen only the supplied elastic compression example."""
from __future__ import print_function
import csv, math, re, sys

def require(ok, message):
    if not ok:
        raise ValueError(message)

def check(rows, sta, dat, msg):
    require('THE ANALYSIS HAS COMPLETED SUCCESSFULLY' in sta.upper(), 'STA incomplete')
    require(not re.search(r'\*{3}\s*(ERROR|FATAL)|HAS BEEN TRUNCATED|EXTRA ITEMS ARE DELETED|NUMERICAL SINGULARITY|ZERO PIVOT', (dat+'\n'+msg).upper()), 'Inspect DAT/MSG')
    require(len(rows)>=3, 'Too few frames')
    x = [[float(r[k]) for k in ('time','u3','top_rf3','bot_rf3','allwk')] for r in rows]
    require(all(not math.isnan(z) and not math.isinf(z) for r in x for z in r), 'Invalid number')
    require(max(map(abs,x[0]))<1.e-6 and abs(x[-1][0]-1)<1.e-6, 'Wrong time range or start')
    work = 0.
    for a,b in zip(x,x[1:]):
        require(b[0]>a[0] and b[1]<=a[1], 'Time or loading order')
        require(abs(b[2]+b[3])<=3.456, 'Unbalanced forces')
        require(abs(b[2]-288000*b[1])<=3.456, 'Unexpected stiffness')
        work += (b[1]-a[1])*(a[2]+b[2])/2.
    require(abs(x[-1][1]+.012)<1.e-6,'Wrong displacement')
    require(abs(work-20.736)<.021 and abs(work-x[-1][4])<.021,'Work mismatch')
    return {'screen':'SCREEN_OK','top_N':x[-1][2],'work_mJ':work}

if __name__=='__main__':
    job,trace=sys.argv[1:]
    with open(trace) as f:
        rows=list(csv.DictReader(f))
    def log(ext):
        with open(job+'.'+ext,'rb') as f:
            return f.read().decode('latin1')
    print(check(rows,log('sta'),log('dat'),log('msg')))
