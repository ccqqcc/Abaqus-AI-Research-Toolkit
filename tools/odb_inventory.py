"""abaqus python odb_inventory.py model.odb inventory.json (read only)."""
from __future__ import print_function
import json, os, sys
from odbAccess import openOdb

def inventory(db):
    result = {'steps': [], 'assembly_sets': sorted(db.rootAssembly.nodeSets.keys()),
              'instances': sorted(db.rootAssembly.instances.keys())}
    for key in db.steps.keys():
        step = db.steps[key]
        entry = {'step': key, 'frames': len(step.frames), 'last_frame_value': None,
                 'last_fields': {}, 'history': {}}
        if len(step.frames):
            frame = step.frames[-1]
            entry['last_frame_value'] = frame.frameValue
            for name in frame.fieldOutputs.keys():
                field = frame.fieldOutputs[name]
                entry['last_fields'][name] = {'labels':list(field.componentLabels),
                    'positions':[str(loc.position) for loc in field.locations]}
        for name in step.historyRegions.keys():
            entry['history'][name] = sorted(step.historyRegions[name].historyOutputs.keys())
        result['steps'].append(entry)
    return result

if __name__ == '__main__':
    src,dest = sys.argv[-2:]
    db = openOdb(path=src,readOnly=True)
    try:
        data = inventory(db)
    finally:
        db.close()
    with os.fdopen(os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL),'w') as out:
        json.dump(data,out,indent=2,ensure_ascii=True)
    print('Steps:',len(data['steps']))
