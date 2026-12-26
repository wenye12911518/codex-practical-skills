"""Python 3.12+. Local staging, reviewed manifest and reproducible ZIP."""
import argparse, hashlib, json, re, sys, zipfile
from pathlib import Path
from check import check

def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inspect(root):
    result = check(root)
    if result['review']:
        for _, line, rule in result['review']:
            print('review', rule, line, file=sys.stderr)
        raise ValueError('存在未审项目，停止打包')
    files = result['files']
    require(files and len({k.casefold() for k in files}) == len(files), '空目录或重名')
    for rel in files:
        for part in rel.split('/'):
            require(not re.search(r'[\\:*?"<>|\x00-\x1f]|[ .]$', part)
                    and not Path(part).is_reserved(), '不兼容的文件名')
            require(part.casefold() not in {'.chatgpt_work','内部资料','项目说明.md',
                    '安全审计报告.md','发布准备清单.md','private','.venv','.git'},
                    '含内部资料或保留路径')
    return files

def pack(root, name, approved, out):
    require(re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,79}',name) and not Path(name).is_reserved(),
            '使用小写项目短名')
    require(not out.resolve().is_relative_to(root.resolve()),'输出目录必须独立')
    files = inspect(root)
    require(approved == files, '文件或内容已变化，请重新审查')
    out.mkdir(parents=True, exist_ok=False)
    temp=out/'archive.partial'
    with zipfile.ZipFile(temp,'x') as archive:
        for rel in sorted(files):
            src=root/rel
            require(src.resolve().is_relative_to(root.resolve()) and not src.is_symlink(),'路径改变')
            data=src.read_bytes()
            require(digest(data)==files[rel],'文件已改变')
            archive.writestr(zipfile.ZipInfo(name+'/'+rel),data,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(temp) as archive:
        require(archive.namelist()==[name+'/'+r for r in sorted(files)],'归档路径不符')
        for rel in files:
            target=out/'verify'/name/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            data=archive.read(name+'/'+rel)
            require(digest(data)==files[rel],'内容不符')
            target.write_bytes(data)
    require(inspect(out/'verify'/name)==files,'解包复扫失败')
    dest=out/(name+'.zip')
    checksum=digest(temp.read_bytes())
    (out/'SHA256SUMS.txt').write_text(checksum+'  '+dest.name+'\n',encoding='utf8')
    temp.rename(dest)
    print('ZIP verified:',len(files),'files. Functional tests pending.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['inventory','pack'])
    p.add_argument('stage',type=Path)
    p.add_argument('manifest',type=Path)
    p.add_argument('--name')
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    try:
        require(not a.manifest.resolve().is_relative_to(a.stage.resolve()),'清单须在副本外')
        if a.mode=='inventory':
            files=inspect(a.stage)
            with a.manifest.open('x',encoding='utf8') as f:
                json.dump(files,f,ensure_ascii=False,indent=2)
            print('Review required:',len(files),'files')
        else:
            require(a.out and a.name,'缺少 --name 或 --out')
            pack(a.stage,a.name,json.loads(a.manifest.read_text('utf-8-sig')),a.out)
    except (ValueError,OSError,zipfile.BadZipFile) as err:
        sys.exit(str(err) if type(err) is ValueError else type(err).__name__)
