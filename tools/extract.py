"""Only for examples/block.inp. Read ODB fields without modifying the database."""
from __future__ import print_function
import sys, os
from odbAccess import openOdb

def values(frame, region, field, label):
    obj = frame.fieldOutputs[field]
    idx = list(obj.componentLabels).index(label)
    vals = obj.getSubset(region=region).values
    if len(vals) != 4 or len(set((v.instance.name, v.nodeLabel) for v in vals)) != 4:
        raise ValueError('Expected four unique nodes on a face')
    return [float(v.data[idx]) for v in vals]

def run(src, dest):
    db = openOdb(path=src, readOnly=True)
    try:
        top, bot = [db.rootAssembly.nodeSets[k] for k in ('TOP','BOT')]
        step = db.steps['LOAD']
        data = ['time,u3,top_rf3,bot_rf3,allwk']
        hist = [r.historyOutputs['ALLWK'].data for r in step.historyRegions.values()
                if 'ALLWK' in r.historyOutputs]
        if len(hist) != 1:
            raise ValueError('Need one model ALLWK')
        for frame in step.frames:
            t = frame.frameValue
            work = [w for tm,w in hist[0] if abs(tm-t)<1e-7]
            if len(work) != 1:
                raise ValueError('Missing or ambiguous work at frame')
            u = values(frame,top,'U','U3')
            if max(u)-min(u)>1e-7:
                raise ValueError('Top displacement not uniform')
            row = (t,sum(u)/4,sum(values(frame,top,'RF','RF3')),
                   sum(values(frame,bot,'RF','RF3')),work[0])
            data.append(','.join('%.12g'%v for v in row))
    finally:
        db.close()
    with os.fdopen(os.open(dest, os.O_CREAT|os.O_EXCL|os.O_WRONLY), 'w') as out:
        out.write(chr(10).join(data)+chr(10))
    print('Rows:',len(data)-1)

if __name__ == '__main__':
    run(*sys.argv[1:])
