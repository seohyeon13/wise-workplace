"""Build a self-contained x64 launcher from a verified SafeFactory Web ZIP."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

def build(archive, exe):
    archive, exe = archive.resolve(), exe.resolve()
    if exe.exists() or exe.suffix.lower() != '.exe':
        raise ValueError('Choose a new .exe output filename')
    csc = Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    source = Path(__file__).with_name('OneClick.cs').resolve()
    with tempfile.TemporaryDirectory() as folder:
        stamp = Path(folder)/'release.sha256'
        with archive.open('rb') as stream:
            stamp.write_text(hashlib.file_digest(stream,'sha256').hexdigest().upper(),encoding='ascii')
        subprocess.run([str(csc),'/nologo','/target:winexe','/platform:x64','/optimize+','/codepage:65001',
                        '/reference:System.IO.Compression.dll','/reference:System.Windows.Forms.dll',
                        '/reference:System.Drawing.dll',f'/resource:{stamp},release.sha256',
                        f'/resource:{archive},SafeFactory.zip',f'/out:{exe}',str(source)],check=True)
    print(exe,exe.stat().st_size,flush=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('exe',type=Path)
    args = parser.parse_args()
    build(args.archive,args.exe)
