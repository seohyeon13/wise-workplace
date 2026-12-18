"""Package the recorded shift and seekable chapter marks, including a local gallery index."""
from pathlib import Path
from worker_cuts import chapters
import json,os,re,shutil,subprocess
root=Path(__file__).resolve().parents[1]
dst=root/'Review'
def encode():
    logs=(root/'Saved/worker-reel.log').read_text('utf8').splitlines()
    assert logs[-1].startswith('PASSED '),logs[-3:]
    folder=Path(logs[0])
    ff=root/'Saved/MediaTools/ffmpeg.exe'
    if not ff.exists():ff=shutil.which('ffmpeg')
    assert ff
    def run(*args):
        return subprocess.run([str(ff),'-hide_banner','-loglevel','error','-nostdin',*map(str,args)],
            capture_output=True,encoding='utf8',errors='replace',check=True).stdout
    trace=json.loads((folder/'trace.json').read_text('utf8'))
    bound=json.loads((folder/'models.json').read_text('utf8'))
    spec=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))
    assert all(bound[k]==s['mesh'] for k,s in spec['roles'].items())
    frames=len(trace)
    assert len(list(folder.glob('*.png')))==frames==int(logs[-1].split()[1])
    assert all(r['i']==i and r['view'] for i,r in enumerate(trace))
    marks=[';FFMETADATA1','title=Safe Factory  /  프레스 라인과 지게차 작업','language=kor']
    i=0
    listing=[]
    for role,title,cuts in chapters:
        first=i
        places=[]
        for name,t,length,*_ in cuts:
            sample=trace[i:i+length]
            assert all(s['scene']==name for s in sample),name
            assert abs(sample[0]['shift']-t)<.046,(name,sample[0]['shift'],t)
            assert abs(sample[-1]['shift']-sample[0]['shift']-(length-1)/30)<.01,name
            places.append(dict(scene=name,first=i,frames=length,shift=t))
            i+=length
        marks.extend(['[CHAPTER]','TIMEBASE=1/30','START='+str(first),'END='+str(i),'title='+role+'  '+title])
        listing.append(dict(id=role,title=title,first=first,frames=i-first,scenes=places))
    assert i==frames
    if any(c['id']=='FL-01' for c in listing):
        from dock_film import make
        chapter,=[c for c in listing if c['id']=='FL-01']
        assert chapter['frames']==1800
        make(ff,folder,chapter['first'])
    meta=folder/'chapters.ffmeta'
    meta.write_text('\n'.join(marks)+'\n','utf8')
    movie=folder/'Factory-Shift.mp4'
    run('-threads',2,'-framerate',30,'-i',folder/'%04d.png','-i',meta,'-map','0:v','-map_metadata',1,'-map_chapters',1,
        '-frames:v',frames,'-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-c:v','libx264','-pix_fmt','yuv420p',
        '-threads',3,'-crf',17,'-preset','fast','-movflags','+faststart','-an','-force_key_frames',
        ','.join(str(round(c['first']/30.,7)) for c in listing),'-y',movie)
    report=run('-xerror','-threads',2,'-i',movie,'-progress','pipe:1','-nostats','-f','null','-')
    assert 'frame='+str(frames) in report.splitlines()
    raw=run('-i',movie,'-f','ffmetadata','-')
    assert raw.count('[CHAPTER]')==len(chapters) and all(c['title'] in raw for c in listing),raw
    run('-ss',1.4,'-i',movie,'-frames:v',1,'-q:v',2,'-y',dst/'Factory-Shift.jpg')
    # Use the same frame range for a standalone cut of the second press.
    # Encode directly from the game captures to avoid a second generation.
    p06,=[c for c in listing if c['id']=='P-06']
    clip=folder/'HP60-Delivery.mp4'
    run('-threads',2,'-framerate',30,'-start_number',p06['first'],'-i',folder/'%04d.png',
        '-frames:v',p06['frames'],'-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2',
        '-metadata','title=HP-60  /  '+p06['title'],'-c:v','libx264','-pix_fmt','yuv420p',
        '-threads',3,'-crf',16,'-preset','fast','-movflags','+faststart','-an','-y',clip)
    report=run('-xerror','-threads',2,'-i',clip,'-progress','pipe:1','-nostats','-f','null','-')
    assert 'frame='+str(p06['frames']) in report.splitlines()
    lift=next(scene for scene in p06['scenes'] if scene['scene']=='hydroLift')
    at=(lift['first']-p06['first'])/30.+39.16-lift['shift']
    run('-ss',at,'-i',clip,'-frames:v',1,'-q:v',2,'-y',dst/'HP60-Delivery.jpg')
    os.replace(clip,dst/clip.name)
    os.replace(movie,dst/movie.name)
    index=dict(fps=30,frames=frames,durationSeconds=round(frames/30,3),audio=False,
               revision=spec['castRevision'],chapters=listing)
    if any(c['id']=='FL-01' for c in listing):
        dock=json.loads((root/'SourceArt/Press/Crew/dock.json').read_text('utf8'))
        index.update(dockRevision=dock['version'],drivers=[dock['driver']['station']])
    (dst/'worker-reel.json').write_text(json.dumps(index,indent=1,ensure_ascii=False),'utf8')
    page=dst/'Workcells.html'
    cues=json.dumps([[c[k] for k in ('id','title','first','frames')] for c in listing],ensure_ascii=False)
    txt,n=re.subn(r'(<script id="marks" type="application/json">).*?(</script>)',
                  lambda m:m[1]+cues+m[2],page.read_text('utf8'))
    assert n==1
    page.write_text(txt,'utf8',newline='\n')
    print('Verified',frames,'frames and',len(chapters),'chapters,',(dst/movie.name).stat().st_size,'bytes')
if __name__=='__main__':
    try:encode()
    except subprocess.CalledProcessError as e:
        print(e.stderr)
        raise
