"""Encode the continuous player walk, using the original gameplay frames."""
import itertools,math,json,subprocess,os,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def stamp(i):
    seconds,ms=divmod(round(i*1000/30.),1000)
    return f'00:{seconds//60:02d}:{seconds%60:02d},{ms:03d}'
def main():
    log=(root/'Saved/dock-play.log').read_text('utf8').splitlines()
    assert log[-1]=='closed' and log[-2].startswith('PASSED '),log[-4:]
    folder=Path(log[0])
    trace=json.loads((folder/'trace.json').read_text('utf8'))
    count=len(trace)
    assert len(list(folder.glob('*.png')))==count==int(log[-2].split()[1])
    assert trace[0]['position'][:2]==[-328.,998.] and -2225.<trace[-1]['position'][1]<-2160.
    assert sum(r['view']!=s['view'] for r,s in zip(trace,trace[1:]))==1
    assert max(abs(r['driver']-r['truck']) for r in trace)<.001
    assert max(math.dist(r['position'],s['position']) for r,s in zip(trace,trace[1:]))<12
    assert abs(trace[-1]['t']-trace[0]['t']-(count-1)/30.)<.005
    groups=dict((k,next(it)['i']) for k,it in itertools.groupby(trace,lambda r:r['part']))
    assert list(groups)==['start','aisle','right','cross','door','view','enter','watch','out']
    actions=[('start','정면 통로','W + Shift로 정면 통로 끝까지 달립니다.'),
             ('right','물류동 방향','지게차 작업장 표지에서 오른쪽으로 돕니다.'),
             ('door','열린 셔터','왼쪽의 열린 셔터를 바라봅니다.'),
             ('view','1인칭 전환','V로 1인칭 시점으로 바꾸고 난간까지 걷습니다.'),
             ('watch','FL-01 운전 관찰','마우스 오른쪽 버튼을 누르면 운전석이 확대됩니다.')]
    markers=[groups[k] for k,*rest in actions]+[count]
    metadata=[';FFMETADATA1','title=Safe Factory  /  출발 지점에서 지게차 작업장까지','language=kor']
    captions=[]
    for j,(_,name,caption) in enumerate(actions):
        a,b=markers[j:j+2]
        metadata+=['[CHAPTER]','TIMEBASE=1/30',f'START={a}',f'END={b}','title='+name]
        captions+=[str(j+1),stamp(a)+' --> '+stamp(min(a+121,b)-1),caption,'']
    meta=folder/'Route.ffmeta'
    meta.write_text('\n'.join(metadata)+'\n','utf8')
    sub=folder/'FL01-Route.ko.srt'
    sub.write_text('\n'.join(captions)+'\n','utf8')
    ff=root/'Saved/MediaTools/ffmpeg.exe'
    if not ff.exists():ff=shutil.which('ffmpeg')
    def run(*args):
        r=subprocess.run([str(ff),'-hide_banner','-nostdin','-y','-loglevel','error',*map(str,args)],
            capture_output=True,text=True,encoding='utf-8',errors='replace')
        if r.returncode:raise RuntimeError(r.stderr[-530:])
        return r.stdout
    movie=folder/'FL01-Route.mp4'
    run('-threads',2,'-framerate',30,'-i',folder/'%04d.png','-i',meta,'-i',sub,'-map','0:v','-map','2:s:0',
        '-map_metadata',1,'-map_chapters',1,'-c:s','mov_text','-metadata:s:s:0','language=kor',
        '-disposition:s:0','default','-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264',
        '-pix_fmt','yuv420p','-threads',2,'-crf',17,'-preset','fast','-movflags','+faststart',
        '-force_key_frames',','.join(str(round(t/30.,6)) for t in markers[:-1]),movie)
    report=run('-xerror','-threads',2,'-i',movie,'-map','0:v','-progress','pipe:1','-nostats','-f','null','-')
    assert 'frame='+str(count) in report.splitlines() and 'progress=end' in report.splitlines()
    tags=run('-i',movie,'-f','ffmetadata','-')
    subs=run('-i',movie,'-map','0:s:0','-f','srt','-')
    assert tags.count('[CHAPTER]')==len(actions)
    assert all(k in tags and txt in subs for _,k,txt in actions)
    dest=root/'Review'
    run('-ss',(groups['watch']+80)/30,'-i',movie,'-frames:v',1,'-q:v',2,dest/'FL01-Route.jpg')
    os.replace(movie,dest/movie.name)
    info=dict(seconds=count/30,frames=count,sequence=groups,spawn=trace[0]['position'],
        last=trace[-1]['position'],maxSpeedCmS=max(r['speed'] for r in trace),viewSwitches=1,
        observed=[trace[groups['watch']]['truck'],trace[-1]['truck']],captions='ko',audio=False)
    (dest/'dock-route.json').write_text(json.dumps(info,indent=1),'utf8')
    print(movie.name,info)
if __name__=='__main__':main()
