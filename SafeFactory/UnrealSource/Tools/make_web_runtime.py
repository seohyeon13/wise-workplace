"""Rebuild only the private Python runtime for the self-contained Windows copy."""
from pathlib import Path
import hashlib,os,subprocess,sys,zipfile
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'Web'
if not (BASE/'requirements.txt').is_file() and (ROOT.parent/'Web/requirements.txt').is_file():
    BASE=ROOT.parent/'Web'
CACHE=BASE/'runtime/portable'
VER='3.14.11'
DIGEST='52b9775fe08eb7344068fb2ea161482cd78fdccbbe921603271cd60aaaec5964'

def get_runtime():
    dst=CACHE/f'python-{VER}-embed-amd64.zip'
    url=f'https://www.python.org/ftp/python/{VER}/{dst.name}'
    CACHE.mkdir(exist_ok=True,parents=True)
    if not dst.exists():
        with urlopen(url,timeout=60) as response:
            blob=response.read(16*1024*1024)
        if hashlib.sha256(blob).hexdigest()!=DIGEST:
            raise ValueError('Python download digest mismatch')
        dst.write_bytes(blob)
    if hashlib.sha256(dst.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Python archive digest mismatch')
    home=CACHE/'Python'
    with zipfile.ZipFile(dst) as f:
        f.extractall(home)
    print('Verified CPython',VER,flush=True)
    (home/'python314._pth').write_text('python314.zip\n.\npackages\n../Web\n',encoding='ascii')
    return home

def install(home):
    target=home/'packages'
    if not (target/'django/__init__.py').is_file():
        subprocess.run([sys.executable,'-m','pip','install','--no-compile','--disable-pip-version-check',
            '--target',str(target),'--only-binary=:all:','--python-version','3.14','--implementation','cp',
            '--abi','cp314','--platform','win_amd64','-r',str(BASE/'requirements.txt')],check=True)
    subprocess.run([str(home/'python.exe'),'-B','-c',
                  'import django, httpx, websockets, waitress, whitenoise, ssl, sqlite3; '
                  'print(django.get_version(),websockets.__version__,sqlite3.sqlite_version)'],check=True)
if __name__=='__main__':
    install(get_runtime())
