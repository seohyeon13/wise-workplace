"""Take matching menu images directly from the finished in-game motions."""
import subprocess,os,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
media=root/'Web'/'media'
dest=media/'tools'
dest.mkdir(exist_ok=True)
ffmpeg=os.environ.get('SF_FFMPEG',str(root/'Saved/MediaTools/ffmpeg.exe'))
for path in sorted(media.glob('S??-??.mp4')):
    if not re.fullmatch('S[0-9]{2}-[0-9]{2}',path.stem):continue
    for key,where in [('',('-ss','0.12')),('-done',('-sseof','-0.13'))]:
        image=dest/(path.stem+key+'.jpg')
        if image.exists() and image.stat().st_mtime>=path.stat().st_mtime:continue
        subprocess.run([ffmpeg,'-nostdin','-hide_banner','-loglevel','error','-y',
             '-threads','1',*where,'-i',path,'-frames:v','1','-threads','1','-q:v','2',image],check=True)
        assert image.stat().st_size>1500
print('Posters',len(list(dest.glob('S*.jpg'))))
