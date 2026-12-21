"""Read a specified single reference point history. No automatic peak claim."""
from __future__ import print_function
import math, os, sys

def pair(u, rf, direction):
    if direction not in (1,-1) or len(u)!=len(rf) or len(u)<3:
        raise ValueError('Need sign +/-1 and equally sampled histories')
    out = []
    for (t,v),(rt,f) in zip(u,rf):
        if any(math.isnan(x) or math.isinf(x) for x in (t,v,rt,f)):
            raise ValueError('Non-finite value')
        if abs(t-rt)>1e-8*max(1.,abs(t)):
            raise ValueError('History times differ')
        if out and (t<=out[-1][0] or direction*v<out[-1][1]):
            raise ValueError('Non-monotonic time or stroke')
        if min(t,direction*v,direction*f)<0:
            raise ValueError('Unexpected sign; inspect the raw data')
        out.append((t,direction*v,direction*f,v,f))
    return out

def run(source,step,region,axis,sign,dest):
    from odbAccess import openOdb
    if axis not in ('1','2','3'):
        raise ValueError('Axis must be 1, 2 or 3')
    db=openOdb(path=source,readOnly=True)
    try:
        hist=db.steps[step].historyRegions[region].historyOutputs
        rows=pair(hist['U'+axis].data,hist['RF'+axis].data,int(sign))
    finally:
        db.close()
    with os.fdopen(os.open(dest,os.O_CREAT|os.O_EXCL|os.O_WRONLY),'w') as out:
        out.write('time,stroke_mm,load_N,U_raw_mm,RF_raw_N'+chr(10))
        for r in rows:
            out.write(','.join('%.15g'%x for x in r)+chr(10))
    print('Rows:',len(rows))

if __name__=='__main__':
    run(*sys.argv[1:])
