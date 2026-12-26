"""Offline triage. Report only rule names and positions, never matching values."""
import argparse, hashlib, json, os, re
from pathlib import Path

RULES={
 'session':r'(?:cookie|session[_-]?id|authorization|client[_-]?secret|webhook[_-]?secret)["\x27 ]*[:=]\s*\S{5,}|(?:sk_live_|xox[baprs]-)[\w-]{8,}',
 'network':r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])|https?://(?:local[h]ost|[\w.-]+\.(?:local|internal))\b',
 'private-key':r'-----BEGIN [A-Z ]*PRIVATE KEY-----',
 'contact':r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|(?<!\d)1[3-9]\d{9}(?!\d)',
 'credential':r'(?:gh[pousr]_|github_pat_|sk-|AKIA|AIza)[\w-]{16,}|-----BEGIN (?:\w+ )*PRIVATE KEY-----|(?:password|secret|token|api[_-]?key)["\x27 ]*[:=]\s*["\x27]?[\w./+-]{8,}|Bearer\s+[\w.-]{12,}',
 'path':r'\b[a-z]:[\\/]|/(?:home|Users)/[^/\s]+/|(?:192\.168|10\.\d+)\.\d+\.\d+',
 'url':r'https?://[^/\s]+:[^/\s]+@|[?&](?:key|token|signature|access_token)=',
 'opaque':r'[a-z0-9_+=-]{48,}'}

def check(base):
    if base.is_symlink() or not base.is_dir() or os.path.isjunction(base):
        raise ValueError('需要真实目录')
    files,issues={},[]
    def visit(folder):
        for p in sorted(folder.iterdir()):
            rel=p.relative_to(base).as_posix()
            if p.is_symlink() or os.path.isjunction(p) or p.is_mount():
                issues.append([rel,0,'link'])
                continue
            if p.name.lower() in {'.git','.ssh','.aws','__pycache__','node_modules'} or (
                p.name.lower().startswith('.env') and p.name!='.env.example') or p.suffix.lower() in {
                '.log','.pem','.pfx','.key','.bak','.db','.sqlite','.zip','.p12','.crt','.cer','.der','.kdbx','.7z','.rar','.gz'}:
                issues.append([rel,0,'excluded'])
                continue
            if p.is_dir():
                visit(p)
                continue
            if not p.is_file() or p.stat().st_size>4_000_000:
                issues.append([rel,0,'unreviewed'])
                continue
            data=p.read_bytes()
            files[rel]=hashlib.sha256(data).hexdigest()
            try:
                text=data.decode('utf-8-sig')
            except UnicodeError:
                issues.append([rel,0,'binary'])
                continue
            if '\0' in text:
                issues.append([rel,0,'binary'])
                continue
            for i,line in enumerate([rel]+text.splitlines()):
                for tag,rule in RULES.items():
                    if re.search(rule,line,re.I):
                        issues.append([rel,i,tag])
    visit(base)
    return {'files':files,'review':issues}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--show-paths',action='store_true')
    args=parser.parse_args()
    result=check(args.folder)
    if not args.show_paths:
        print(json.dumps({'count':len(result['files']),
                          'review':[[line,tag] for _,line,tag in result['review']]},indent=2))
    else:
        print(json.dumps(result,indent=2))
    raise SystemExit(int(bool(result['review']) or not result['files']))

