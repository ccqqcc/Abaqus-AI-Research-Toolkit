"""Offline release integrity and heuristic privacy checks. Never uploads files."""
import hashlib
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    'absolute path':r'(?i)(?:(?<![a-z0-9_])[a-z]:[\\/]|/(?:home|Users|mnt|private|Volumes)/|\\\\[a-z0-9_-]+\\)',
    'email': r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
    'ipv4': r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
    'credential':r'(?i)-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|github_pat_[a-z0-9_]{20,}|gh[pousr]_[a-z0-9]{20,}|sk-[a-z0-9_-]{25,}|AKIA[A-Z0-9]{16}',
    'mobile':r'(?<!\d)1[3-9]\d{9}(?!\d)',
    'unsafe svg':r'(?i)<script\b|<foreignObject\b|(?:xlink:)?href\s*=|onload\s*='
}


def inspect(name, data):
    if len(data)>512000 or b'\0' in data:
        raise ValueError('Binary or oversized: '+name)
    text = data.decode('utf-8')
    if '\r' in text:
        raise ValueError('Use LF: '+name)
    for label,pat in PATTERNS.items():
        if label == 'unsafe svg' and not name.endswith(('.svg','.md')):
            continue
        if re.search(pat,text):
            raise ValueError(label+' in '+name)
    return text


def main():
    record = ROOT/'SHA256SUMS.txt'
    entries = {}
    for line in record.read_text(encoding='ascii').splitlines():
        digest,name = line.split('  ',1)
        if (not re.fullmatch('[0-9a-f]{64}',digest) or not re.fullmatch(r'[A-Za-z0-9_./-]+',name)
            or '..' in name or name.startswith('/') or name in entries or name=='SHA256SUMS.txt'):
            raise ValueError('Invalid release list')
        entries[name] = digest
    if not entries:
        raise ValueError('Empty release')
    allowed = set(entries)|{'SHA256SUMS.txt'}
    for name,digest in entries.items():
        f = ROOT/name
        if f.is_symlink() or ROOT not in f.resolve().parents or not f.is_file():
            raise ValueError('Missing or linked '+name)
        data = f.read_bytes()
        if hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError('Digest mismatch: '+name)
        text = inspect(name,data)
        if name.endswith('.md'):
            for link in re.findall(r'\]\(([^)]+)\)',text):
                if '://' not in link and (f.parent/link).resolve().relative_to(ROOT).as_posix() not in allowed:
                    raise ValueError('Unknown link: '+link)
        if name.endswith('.py'):
            compile(text,name,'exec')
    if '--strict' in sys.argv:
        for f in ROOT.rglob('*'):
            rel = f.relative_to(ROOT)
            if rel.parts[0]=='.git':
                continue
            if f.is_symlink() or (f.is_file() and rel.as_posix() not in allowed):
                raise ValueError('Unexpected file: '+str(rel))
    if '--zip' in sys.argv:
        path = Path(sys.argv[sys.argv.index('--zip')+1])
        with zipfile.ZipFile(path) as z:
            if z.testzip() or z.comment or len(z.namelist())!=len(allowed):
                raise ValueError('Unexpected archive')
            for name in allowed:
                info=z.getinfo('Abaqus-AI-Research-Toolkit/'+name)
                if info.extra or info.comment or z.read(info)!=(ROOT/name).read_bytes():
                    raise ValueError('Zip member mismatch: '+name)
    print('PASS:',len(allowed),'files incl. checksum list; manual review still required')


if __name__ == '__main__':
    main()
