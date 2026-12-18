"""Make a synchronized comparison from the two uncut gameplay recordings."""
from pathlib import Path
import os, sys, shutil, subprocess, json
root=Path(__file__).resolve().parents[1]
review=root/'Review'
old=root/'Saved/FlowBackup/workers004614/Review/Operator-Motion.mp4'
new=review/'Operator-Motion.mp4'
preview='--preview' in sys.argv
out=root/'Saved/FlowData/compare-test.mp4' if preview else review/'Operator-Compare.mp4'
ffmpeg=root/'Saved/MediaTools/ffmpeg.exe'
if not ffmpeg.is_file():ffmpeg=Path(shutil.which('ffmpeg'))
fonts=Path(os.environ['WINDIR'])/'Fonts'
assert (fonts/'malgunbd.ttf').is_file()
# The two runs use the same input frames, player positions and orbits up to V.
info=json.loads((review/'operator-reel.json').read_text('utf-8-sig'))
assert [r['first'] for r in info['scenes'][:4]]==[0,77,161,289]
if not preview:assert info['frames']>570
def half(source,name,label,color):
    return (f'[{source}:v]trim=end_frame=289,setpts=PTS-STARTPTS,scale=1016:552,crop=550:552:164:0,'
            'pad=550:600:0:48:color=0x101815,'
            f'drawtext=fontfile=malgunbd.ttf:text={label}:x=22:y=13:fontsize=21:fontcolor={color}[{name}]')
graph=';'.join([half(0,'old','이전','0xa9bbb4'),half(1,'new','변경 후','0x7de4c7'),
        '[old][new]hstack=inputs=2,drawbox=x=549:y=0:w=2:h=ih:c=0x101815:t=fill[out]'])
def run(*args):
    return subprocess.run([ffmpeg,'-hide_banner','-loglevel','error',*args],
                check=True,cwd=fonts,stdout=subprocess.PIPE,text=True).stdout
run('-i',old,'-i',new,'-filter_complex_threads','2','-filter_complex',graph,'-map','[out]',
    '-an','-threads','3','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','16',
    '-movflags','+faststart','-y',out)
text=run('-xerror','-i',out,'-progress','pipe:1','-nostats','-f','null','-')
assert 'frame=289' in text.splitlines()
print(out.name,'289 paired game frames verified')
if preview:run('-ss','3.2','-i',out,'-frames:v','1','-y',out.with_suffix('.png'))
else:run('-ss','0.96','-i',out,'-frames:v','1','-q:v','2','-y',out.with_suffix('.jpg'))

