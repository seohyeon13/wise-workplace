"""Build a clean hand-off from a cooked Windows build, never from the workspace tree."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import zipfile

ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'Web'
RUNTIME=WEB/'runtime/portable/Python'
PUBLIC=ROOT/'Submission'
CLIENT=WEB/'client'
LIBRARIES=CLIENT/'node_modules'

def files(path):
    for p in sorted(path.rglob('*')):
        if p.is_file() and not p.is_symlink() and '__pycache__' not in p.parts:
            yield p

def safe_child(root, parent):
    path=root.resolve()
    if parent.resolve() not in path.parents or path == parent.resolve():
        raise ValueError(f'Expected a subfolder of {parent}')
    return path

def sha256(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def add(src,dst):
    if not src.is_file() or src.is_symlink():
        raise FileNotFoundError(src)
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(src,dst)

def names(folder,selected,dst):
    for name in selected.split():
        add(folder/name,dst/name)

def bundle_client(dst,dist):
    # Sources for the actual interface only. No unused photograph-based exercise.
    names(CLIENT,'index.html package-lock.json package.json vite.config.js NOTICE-PixelStreaming.txt',dst)
    names(CLIENT/'src',
        'main.js api.js frames.js viewport.js App.vue TitleScreen.vue LiveGame.vue Result.vue Report.vue Proof.vue Evidence.vue Icon.vue '
        'AuthScreen.vue ManagerPage.vue roles.css TitleHistory.vue VolumeControl.vue fieldPointer.js manager.css titleCatalog.css '
        'live.css base.css titleScreen.css typography.css report.css',dst/'src')
    names(CLIENT/'public','assembly-hall.mp4 assembly-hall.jpg mark.svg quality-preview.png',dst/'public')
    names(CLIENT/'tests','direct.mjs app.test.mjs viewport.test.mjs sites.mjs escape.mjs bench.mjs inspection.mjs qa-manager.mjs fieldPointer.test.mjs manager.mjs results.mjs',dst/'tests')
    if not (dist/'index.html').is_file():raise FileNotFoundError(dist)
    active=(CLIENT/'dist3d'/'index.html')
    if active.is_file() and sha256(active)!=sha256(dist/'index.html'):
        raise ValueError("The playable client differs from the requested build.")
    for entry in ('index','LiveGame','Result','Report','ManagerPage'):
        if len(list((dist/'assets').glob(entry+'-*.js')))!=1:
            raise ValueError('Use a clean Vue build directory.')
    for item in files(dist):
        if item.suffix not in {'.html','.mp4','.jpg','.png','.js','.css','.woff','.woff2','.svg'}:
            raise ValueError('Unknown dist asset: '+str(item))
        add(item,dst/'dist'/item.relative_to(dist))
    if not list((dst/'dist/assets').glob('LiveGame-*.js')):
        raise RuntimeError('Build the 3D client before packaging.')
    # Keep attribution next to the distributable JS/CSS.
    sections=[]
    pkg=json.loads((CLIENT/'package-lock.json').read_text('utf8'))['packages']
    for k,d in sorted(pkg.items()):
        if not k.startswith('node_modules/') or d.get('dev') or d.get('optional'):continue
        src=CLIENT/k
        if not src.is_dir():continue
        key=k.replace('node_modules/','')
        if key.startswith('@epicgames-ps/'):license_file=CLIENT/'NOTICE-PixelStreaming.txt'
        else:license_file=next((p for p in src.iterdir() if p.is_file()and p.stem.casefold() in {'license','licence','copyright','ofl'}),None)
        sections.append(key+' '+str(d.get('version',''))+'   '+str(d.get('license',''))+'\n'+
          (license_file.read_text('utf8',errors='replace') if license_file else 'https://www.npmjs.com/package/'+key))
    (dst/'NOTICE-Web.txt').write_text('\n\n'.join(sections),'utf8')

def bundle_server(dst,dist):
    names(WEB,'start.py manage.py requirements.txt .gitignore',dst)
    names(WEB/'portal','__init__.py settings.py urls.py wsgi.py',dst/'portal')
    names(WEB/'academy','__init__.py book.py bridge.py cast.py coach.py engine.py evidence.py models.py native.py test_evidence.py '
          'report_agent.py training.py tests.py test_native.py test_transport.py test_agents.py test_roles.py views.py data/book.json',
          dst/'academy')
    # Include every schema update so a clean copy can save exam policies.
    migrations=WEB/'academy/migrations'
    for script in sorted(migrations.glob('*.py')):
        add(script,dst/'academy/migrations'/script.name)
    for idx in range(1,25):
        name=f'media/stills/S{idx:02d}-1.webp'
        add(WEB/name,dst/name)
    bundle_client(dst/'client',dist)

def bundle_python(dst):
    for p in files(RUNTIME):
        rel=p.relative_to(RUNTIME)
        if p.suffix.lower() in {'.pyc','.pdb','.bat','.cmd','.ps1'} or rel.parts[0]=='Scripts':continue
        if p.name.lower() in {'pythonw.exe','pythonw.exe.license','direct_url.json'}:continue
        if rel.parts[:2]==('packages','bin'):continue
        add(p,dst/rel)
    assert (dst/'python314._pth').is_file() and (dst/'python.exe').is_file()

def bundle_game(src,dst):
    names(src,'SafeFactoryUE.exe NOTICES.txt',dst)
    names(src,'Field-Guide.html Field-References.md Field-Work.html',dst.parent/'Guide')
    for folder in ['Engine','SafeFactoryUE/Binaries','SafeFactoryUE/Content']:
        for p in files(src/folder):
            rel=p.relative_to(src)
            if p.suffix.lower() in {'.obj','.pdb','.log','.bak','.tmp','.cmd','.bat','.sh'}:continue
            if 'Saved' in rel.parts or 'GPUDumpViewer' in rel.parts:continue
            if p.name=='vc_redist.arm64.exe':continue
            add(p,dst/rel)
    add(ROOT/'SafeFactoryUE_Tech.html',dst.parent/'Guide/SafeFactoryUE_Tech.html')
    add(ROOT/'output/pdf/Report-Example.pdf',dst.parent/'Guide/Report-Example.pdf')
    add(ROOT/'output/pdf/Report-S20.pdf',dst.parent/'Guide/Report-S20.pdf')
    add(ROOT/'output/Gameplay.mp4',dst.parent/'Guide/Gameplay.mp4')
    verify_game(dst)

def verify_game(dst):
    data=dst/'SafeFactoryUE/Content/FieldData'
    book=json.loads((WEB/'academy/data/book.json').read_text('utf8'))
    training=json.loads((data/'Training.json').read_text('utf8'))
    shots=json.loads((data/'Shots.json').read_text('utf8'))['sequences']
    assert book['pass']==training['pass']==6 and len(book['cases'])==24
    assert book['examSize']==training['examSize']==5
    assert training['library']==book['library']
    # UE uses S01 for its take names. The web catalogue uses s01 in URLs.
    assert set(shots)=={f'S{k:02d}' for k in range(1,25)}
    assert {row['id'].upper() for row in book['cases']}==set(shots)
    for row in book['cases']:
        key=row['id'].upper()
        assert key==f"S{row['number']:02d}"
        assert shots[key]['lines']==row['movie']
        assert sha256(data/'Cues'/(key+'.pose'))==sha256(ROOT/'Content/FieldData/Cues'/(key+'.pose'))
    assert all((data/f'Cues/S{i:02d}.pose').is_file() for i in range(1,25))
    exe=dst/'SafeFactoryUE/Binaries/Win64/SafeFactoryUE.exe'
    assert exe.stat().st_size>200_000_000
    assert sha256(exe)==sha256(ROOT/'Binaries/Win64/SafeFactoryUE.exe')
    assert sha256(data/'Training.json')==sha256(ROOT/'Content/FieldData/Training.json')
    for name in ('Arrival.sfgate','Departure.sfgate','DepartureInk.png','Driver.sfride','Veyron.sfcar',
                 'VisitorCall.pcm','VisitorCall.pose','VisitorRing.pcm'):
        assert not (data/name).exists(),f'Retired site transfer data in package: {name}'
    # A valid catalogue alone cannot prove that the packaged interaction,
    # meshes and hand tracks are from the same build.
    for name in ('Main.json','Main.sfmesh','Main.hands','Main.shift','Port.json','FloorAudio.json','FloorAudio.pcm',
                 'Port.sfmesh','Port.hands','Port.shift','Campus.json','Campus.sfmesh','CampusInk.png','TitleMark.png','Campus.walk','Debrief.sfrecap',
                 'HudGuideWorkshop.png','HudGuideMap.png','OperatorMask.bin'):
        assert sha256(data/name)==sha256(ROOT/'Content/FieldData'/name),name
    assert sha256(data/'Manual.json')==sha256(ROOT/'Content/FieldData/Manual.json')
    manual=json.loads((data/'Manual.json').read_text('utf8'))
    assert len(manual['operations'])==84 and len(manual['games'])==42
    for game in manual['games']:
        asset=Path('Manual')/(game+'.png')
        assert sha256(data/asset)==sha256(ROOT/'Content/FieldData'/asset)
    room=next(s for s in json.loads((data/'Main.json').read_text('utf8'))['stations'] if s['number']==20)
    actions=next(c for c in book['cases'] if c['number']==20)['objects']
    for objects in (room['objects'],actions):
        assert objects[5]['source']==4 and objects[7]['source']==6
        assert objects[5]['group']==objects[7]['group']==(1<<5 | 1<<7)
        assert objects[7]['depend']==1<<5

def bundle_source(dst):
    for p in files(ROOT/'Source'):
        if p.suffix.lower() in {'.h','.cpp','.inl','.cs'}:add(p,dst/p.relative_to(ROOT))
    add(ROOT/'SafeFactoryUE.uproject',dst/'SafeFactoryUE.uproject')
    # These sources document the playable build. No project-specific SDKs,
    # compiled editor modules, unrelated configuration or private data.
    names(ROOT/'Tools','export_training_book.py make_web_runtime.py',dst/'Tools')

def audit(stage):
    fileset={}
    # Reject local user paths regardless of the machine used for packaging.
    home_path=re.compile(rb'[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+',re.I)
    secrets=re.compile(rb'(?<![a-zA-Z])sk-(?:proj-)?[a-zA-Z0-9_-]{22,}')
    for p in files(stage):
        rel=p.relative_to(stage)
        lower=rel.as_posix().lower()
        if (p.name.startswith('.env') or p.suffix.lower() in {'.sqlite3','.log','.tmp','.pdb','.pem.key'}
            or any(f in rel.parts for f in ('Saved','__pycache__','node_modules','.git','Recordings'))
            or ('sessions' in rel.parts and rel.parts[0]!='Python')
            or 'env-location.txt' in lower or 'public-data-env.txt' in lower
            or 'session-secret' in lower or lower.startswith('web/runtime/')):
            raise ValueError(f'Private content {rel}')
        if rel.parts[0] in ('Web','UnrealSource','Guide') and p.suffix.lower() in ('.js','.ts','.mjs','.json','.vue','.py','.txt','.md','.cpp','.cs','.inl','.h','.html','.css'):
            data=p.read_bytes()
            if home_path.search(data) or secrets.search(data) or b'-----BEGIN PRIVATE KEY' in data:
                raise ValueError(f'Private data check failed {rel}')
        if p.name!='SHA256SUMS.txt':
            fileset[rel.as_posix()]=sha256(p)
    return fileset


def seal(stage):
    out=audit(stage)
    (stage/'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for name,digest in sorted(out.items())),encoding='utf8',newline='\n')
    return out

def verify_directory(stage):
    declared={}
    for row in (stage/'SHA256SUMS.txt').read_text('utf8').splitlines():
        sha,name=row.split('  ',1)
        if name in declared:raise ValueError('Duplicate manifest name')
        declared[name]=sha
    actual=audit(stage)
    if declared!=actual:
        diff=[k for k in set(declared)|set(actual) if declared.get(k)!=actual.get(k)]
        raise ValueError('Changed files '+str(sorted(diff)[:12]))
    print('Verified',len(declared),'files in',stage.name,flush=True)

def validate_archive(archive,rootname):
    with zipfile.ZipFile(archive) as z:
        table=z.read(f'{rootname}/SHA256SUMS.txt').decode('utf8')
        want={rootname+'/'+name:digest for digest,name in (line.split('  ',1)for line in table.splitlines())}
        expect=set(want)|{rootname+'/SHA256SUMS.txt'}
        if expect!=set(z.namelist()) or len(z.infolist())!=len(expect):
            raise ValueError('ZIP manifest differs')
        for name,digest in want.items():
            if '..' in name.split('/') or '\\' in name:raise ValueError('Unexpected ZIP path')
            with z.open(name)as s:
                if hashlib.file_digest(s,'sha256').hexdigest()!=digest:raise ValueError('ZIP mismatch '+name)
    print('Verified ZIP',archive.name,archive.stat().st_size,flush=True)

def archive(stage,path):
    dest=path.with_suffix('.zip.partial')
    # Compress binaries and data, avoid wasting time on formats already compressed.
    packed={'.mp4','.webp','.jpg','.png','.woff','.woff2','.zip','.pak','.ucas','.utoc'}
    if path.exists() or dest.exists():raise FileExistsError(path)
    with zipfile.ZipFile(dest,'x',allowZip64=True,compresslevel=3) as out:
        for p in files(stage):
            how=zipfile.ZIP_STORED if p.suffix.lower() in packed else zipfile.ZIP_DEFLATED
            out.write(p,arcname=p.relative_to(stage.parent).as_posix(),compress_type=how,compresslevel=3)
    validate_archive(dest,stage.name)
    dest.rename(path)
    digest=sha256(path)
    path.with_suffix('.zip.sha256').write_text(digest+'  '+path.name+'\n','utf8')
    print('Published',path.name,digest,flush=True)

def make_source(stage,out):
    target=out/'SafeFactory-Source'
    target.mkdir()
    for p in files(stage):
        rel=p.relative_to(stage)
        if rel.parts[0] not in ('Web','UnrealSource','Guide'):continue
        if rel.parts[:3]==('Web','client','dist'):continue
        if rel.as_posix()=='Guide/Gameplay.mp4':continue
        add(p,target/rel)
    add(stage/'README.md',target/'README.md')
    add(stage/'Play-SafeFactory.cmd',target/'Play-SafeFactory.cmd')
    seal(target)
    return target

def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['stage','archive','verify','build'])
    p.add_argument('--build')
    p.add_argument('--output',required=True)
    p.add_argument('--client',default='dist3d',help='clean Vue build folder name under Web/client')
    p.add_argument('--source',action='store_true')
    args=p.parse_args()
    if not re.fullmatch(r'[a-zA-Z0-9_-]{2,45}',args.output):raise ValueError('Invalid output folder')
    out=safe_child(PUBLIC/args.output,PUBLIC)
    safe_child(out,ROOT)
    stage=out/'SafeFactory'
    if args.action in ('stage','build'):
        if not args.build or not re.fullmatch('[0-9]{8}-[0-9]{6}',args.build):raise ValueError('Wrong build identifier')
        src=safe_child(ROOT/'Builds'/args.build/'Windows',ROOT/'Builds')
        if not src.is_dir():raise FileNotFoundError(src)
        if out.exists():raise FileExistsError(out)
        if shutil.disk_usage(ROOT).free<5*1024**3:raise OSError('Insufficient free space')
        stage.mkdir(parents=True)
        add(ROOT/'Tools/Play-Web.cmd',stage/'Play-SafeFactory.cmd')
        add(WEB/'README.md',stage/'README.md')
        if not re.fullmatch(r'[a-zA-Z0-9_-]+',args.client):raise ValueError('Invalid asset path')
        bundle_server(stage/'Web',safe_child(CLIENT/args.client,CLIENT))
        bundle_python(stage/'Python')
        bundle_game(src,stage/'Game')
        bundle_source(stage/'UnrealSource')
        sealed=seal(stage)
        print('Clean playable folder',len(sealed),'files',stage,flush=True)
    else:
        verify_directory(stage)
    if args.action in ('archive','build'):
        if args.source:archive(make_source(stage,out),out/'SafeFactory-Source.zip')
        archive(stage,out/'SafeFactory-Web.zip')
    if args.action=='verify':
        for name,folder in [('SafeFactory-Web.zip','SafeFactory'),('SafeFactory-Source.zip','SafeFactory-Source')]:
            if (out/name).is_file():validate_archive(out/name,folder)

if __name__=='__main__':
    main()
