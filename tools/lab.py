"""Offline tools, Python 3.9+. No solver, network or shell calls."""
import sys
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for b in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def screen(path):
    """Small self-contained decks only. Never a substitute for datacheck."""
    key, issues, keys = '', [], []
    for i, line in enumerate(path.read_bytes().split(b'\n'), 1):
        line = line.rstrip(b'\r')
        raw = line.strip()
        if not raw or raw.startswith(b'**'):
            continue
        if len(line) > 256:
            issues.append([i, 'over 256 bytes'])
        if not raw.isascii():
            issues.append([i, 'non-ASCII data: inspect encoding'])
        if raw.startswith(b'*'):
            key = raw.split(b',')[0].upper().strip()
            keys.append(key)
            if key == b'*INCLUDE':
                issues.append([i, 'external include: audit separately'])
        elif key in (b'*ELSET', b'*NSET') and len(raw.rstrip(b',').split(b',')) > 16:
            issues.append([i, 'over 16 set entries'])
    for k in (b'*NODE', b'*ELEMENT', b'*STEP', b'*END STEP'):
        if k not in keys:
            issues.append([0, 'missing '+k.decode()])
    if keys.count(b'*STEP') != keys.count(b'*END STEP'):
        issues.append([0, 'step count mismatch'])
    return issues


def make(folder):
    template = (ROOT/'examples/block.inp').read_text(encoding='ascii')
    assert template.count('24000.,0.20') == 1
    folder.mkdir(parents=True)
    with (folder/'plan.csv').open('x', newline='', encoding='utf8') as out:
        w = csv.writer(out)
        w.writerow(['case','E_MPa','analytical_abs_RF_N','analytical_work_mJ','inp_sha256','status'])
        for e in (18000, 24000, 30000):
            sub = folder/('E%d' % e)
            sub.mkdir()
            path = sub/'block.inp'
            path.write_bytes(template.replace('24000.,0.20',str(e)+'.,0.20').encode('ascii'))
            if screen(path):
                raise ValueError('Static screen failed')
            w.writerow([sub.name,e,round(.144*e,6),round(.000864*e,6),sha(path),'NOT_SUBMITTED'])


def analyse(rows):
    if len(rows) < 3:
        raise ValueError('Need at least three records')
    pts = [(float(r['time']),float(r['stroke_mm']),float(r['load_N'])) for r in rows]
    if any(not math.isfinite(v) or v < 0 for row in pts for v in row):
        raise ValueError('Require finite nonnegative magnitudes')
    if any(b[0]<=a[0] or b[1]<a[1] for a,b in zip(pts,pts[1:])):
        raise ValueError('Single step, monotone stroke only')
    y = [p[2] for p in pts]
    if max(y)<=0:
        raise ValueError('Zero load')
    j = y.index(max(y))
    crossings = []
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        if i>=j and a[2]>.8*y[j]>=b[2]:
            crossings.append([i,i+1])
    work = sum((a[2]+b[2])*(b[1]-a[1])/2 for a,b in zip(pts,pts[1:]))
    return dict(max_record_N=y[j],first_max_row0=j,stroke_at_max_mm=pts[j][1],
                terminal_is_max=y[-1]==y[j],end_drop_pct=100*(1-y[-1]/y[j]),
                post80_intervals_row0=crossings,stroke_force_integral_mJ=work,
                strict_local_max_rows0=[i for i in range(1,len(y)-1) if y[i-1]<y[i]>y[i+1]])


def report(path, folder, label):
    with path.open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    data = analyse(rows)
    data.update(source_sha256=sha(path),source_kind=label)
    xmax = max(float(r['stroke_mm']) for r in rows)
    if xmax<=0:
        raise ValueError('No stroke')
    ymax = data['max_record_N']
    points = ' '.join('%.3f,%.3f'%(80+560*float(r['stroke_mm'])/xmax,
                                    320-245*float(r['load_N'])/ymax) for r in rows)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="400" viewBox="0 0 720 400">
<rect width="720" height="400" fill="white"/>
<g font-family="sans-serif" font-size="15" fill="#163453">
<text x="80" y="30" font-weight="bold">{label} | maximum recorded load {ymax:.5g} N</text>
<text x="10" y="58">Load (N)</text><text x="72" y="80" text-anchor="end">{ymax:.4g}</text>
<path d="M80 75 V320 H640" stroke="#163453" fill="none"/>
<polyline points="{points}" stroke="#05736e" fill="none" stroke-width="3"/>
<text x="65" y="340">0</text><text x="640" y="340" text-anchor="middle">{xmax:.5g}</text>
<text x="360" y="358" text-anchor="middle">Stroke (mm)</text>
<text x="80" y="386">Maximum at endpoint: {data['terminal_is_max']} | Review before interpretation</text>
</g></svg>"""
    folder.mkdir(parents=True)
    (folder/'review.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    (folder/'curve.svg').write_bytes(svg.encode('utf8'))
    print(json.dumps(data,indent=2))


def logs(folder, job, phase):
    if not re.fullmatch('[a-zA-Z][a-zA-Z0-9_]*',job):
        raise ValueError('Use a simple job name')
    if (folder/(job+'.lck')).exists():
        raise ValueError('Lock present: check process; never delete automatically')
    def load(ext):
        b = (folder/(job+'.'+ext)).read_bytes()
        if not b.strip():
            raise ValueError('Empty '+ext)
        return b.decode('latin1').upper()
    dat = load('dat')
    text = dat
    if phase=='solve':
        sta = load('sta')
        text += '\n'+sta+'\n'+load('msg')
        if 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' not in sta or (folder/(job+'.odb')).stat().st_size==0:
            raise ValueError('No successful STA or empty ODB')
    elif 'ANALYSIS DATACHECK COMPLETE' not in dat:
        raise ValueError('No matching datacheck banner; inspect DAT manually')
    if re.search(r'\*{3}\s*(ERROR|FATAL)|HAS BEEN TRUNCATED|EXTRA ITEMS ARE DELETED|ZERO PIVOT|NUMERICAL SINGULARITY|ANALYSIS HAS NOT BEEN COMPLETED',text):
        raise ValueError('Inspect error, truncation or instability')
    return {'state':'TEXT_SCREEN_ONLY','warning_lines':len(re.findall(r'\*{3}\s*WARNING',text)),
            'next':'Review warnings, actual exit status, input hash and ODB independently'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest='cmd',required=True)
    subs.add_parser('demo').add_argument('out',type=Path)
    subs.add_parser('plan').add_argument('out',type=Path)
    subs.add_parser('lint').add_argument('inp',type=Path)
    c = subs.add_parser('curve')
    c.add_argument('csv',type=Path)
    c.add_argument('out',type=Path)
    g = subs.add_parser('logs')
    g.add_argument('phase',choices=['dc','solve'])
    g.add_argument('directory',type=Path)
    g.add_argument('job')
    a = p.parse_args()
    if a.cmd=='demo':
        report(ROOT/'demo/teaching.csv',a.out,'SYNTHETIC - NOT A SIMULATION')
    elif a.cmd=='curve':
        report(a.csv,a.out,'USER CSV - UNVERIFIED')
    elif a.cmd=='plan':
        make(a.out)
    elif a.cmd=='logs':
        print(logs(a.directory,a.job,a.phase))
    else:
        found = screen(a.inp)
        print(json.dumps({'sha256':sha(a.inp),'issues':found}))
        sys.exit(int(bool(found)))
