"""Compare a trusted source folder with a zip without extracting it."""
import argparse, hashlib, os, stat, zipfile
from pathlib import Path

def compare(root,archive):
    if root.is_symlink() or os.path.isjunction(root) or not root.is_dir():
        raise ValueError('源目录无效')
    files={}
    for d,dirs,names in os.walk(root,onerror=lambda e:fail()):
        for name in dirs+names:
            path=Path(d)/name
            if path.is_symlink() or os.path.isjunction(path) or path.is_mount():
                fail()
        for name in names:
            path=Path(d)/name
            if not path.is_file():fail()
            files[path.relative_to(root.parent).as_posix()]=path
    if not files or len(set(k.casefold() for k in files))!=len(files):fail()
    with zipfile.ZipFile(archive) as z:
        if len(z.namelist())!=len(files) or set(z.namelist())!=set(files):fail()
        for item in z.infolist():
            src=files[item.filename]
            if stat.S_ISLNK(item.external_attr>>16) or item.file_size!=src.stat().st_size:fail()
            with src.open('rb') as a,z.open(item) as b:
                if hashlib.file_digest(a,'sha256').digest()!=hashlib.file_digest(b,'sha256').digest():fail()
    return len(files)

def fail():
    raise ValueError('清单不一致、文件不可读或检测到链接')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('archive',type=Path)
    a=p.parse_args()
    print('Verified files:',compare(a.root,a.archive))
