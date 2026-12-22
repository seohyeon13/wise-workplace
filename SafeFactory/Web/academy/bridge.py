"""Local Windows transport for the original SafeFactoryUE executable.

A private directory is allocated to one process. The paths, launch flags and
WebRTC URLs are never accepted from a browser. UE remains the only simulation.
"""
from __future__ import annotations
import json, logging, os, re, subprocess, threading, time, uuid
from collections import deque
from pathlib import Path
from django.conf import settings
from django.db import close_old_connections
from . import book, native, training
from .cast import Signaller

log = logging.getLogger('field')
MODES = {'exam', 'retry', 'resume', 'visit', 'yard', 'practice', 'film', 'field'}
CASE_MODES = {'practice', 'film', 'field'}
BINARY = 'SafeFactoryUE/Binaries/Win64/SafeFactoryUE.exe'
SLOT = 'SafeFactoryUE/Saved/Field/Training.json'

def find_game(root):
    """Support both the unpacked submission and a development checkout."""
    configured = os.environ.get('SF_WINDOWS_ROOT')
    if configured:
        return Path(configured).resolve()
    for d in (root / 'Game', root / 'Windows', root):
        if (d / BINARY).is_file():
            return d
    stamp = root / 'Web' / 'game-build.txt'
    if stamp.is_file():
        version = stamp.read_text('utf8').strip()
        if re.fullmatch(r'[0-9]{8}-[0-9]{6}', version):
            return root / 'Builds' / version / 'Windows'
    return root / 'Game'

def write(path, data):
    tmp = path.with_name(path.name + '.writing')
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), 'utf8')
    for attempt in range(4):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 3:
                raise
            time.sleep(.008)

def read(path):
    try:
        if path.stat().st_size > 16 * 1024 * 1024:
            return {}
        d = json.loads(path.read_text('utf-8-sig'))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError, RecursionError):
        return {}

def changed(path, previous):
    # UE replaces view.json by moving a temporary file over it. A Win32
    # reader can briefly see a gap or a sharing violation between updates.
    try:
        stamp = path.stat().st_mtime_ns
    except OSError:
        return None
    if stamp == previous:
        return None
    msg = read(path)
    return (msg, stamp) if msg else None

def restorable(d):
    if not isinstance(d.get('completed'),list):
        return False
    if d.get('version')==2:
        return d.get('stage') in (1,2,3,4)
    if d.get('version')!=3 or d.get('stage') not in (1,2):
        return False
    try:
        order=d.get('order')
        done=d['completed']
        return (isinstance(order,list) and book.valid_draw(order,d.get('types')) and len(done)<book.EXAM_SIZE
                and all(isinstance(r,dict) and r.get('id')==order[i] for i,r in enumerate(done))
                and isinstance(d.get('current'),dict) and d['current'].get('id')==order[len(done)])
    except book.Rejected:
        return False

def route_scores(state):
    """Expose only display scores from the current owner's unfinished round."""
    if not restorable(state):
        return []
    scores = []
    for row in state['completed'][:6]:
        mistakes = row.get('mistakes') if isinstance(row, dict) else None
        scores.append(max(0, 10 - mistakes) if type(mistakes) is int and mistakes >= 0 else None)
    return scores

def course_file(home,course):
    # The identifier is from the owner's DB row, never a path from the browser.
    return home / 'courses' / str(course.pk) / 'Training.json'

def prepare_course(home,course):
    """The UE resume path also starts a fresh paper at the gate with zero handovers."""
    path=course_file(home,course)
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        write(path,native.course_seed(course))
    state=read(path)
    book.require(restorable(state) and state.get('version')==3 and state.get('attempt')==str(course.pk)
                 and state.get('types')==course.types and state.get('order')==course.schedule
                 and len(state['completed'])>=len(training.rounds(course)),
                 '교육 배정과 저장된 진행 기록을 확인해 주세요.',409)
    resume_checkpoint(path)
    return path

def sync_course(owner,course_id,state):
    if not state.get('completed'):return
    book.require(state.get('version')==3 and (restorable(state) or state.get('stage')==5))
    if state.get('stage')==5:
        book.require(len(state['completed'])==book.EXAM_SIZE)
    return native.record_course(owner,course_id,dict(state,key=state.get('attempt')))

def resume_checkpoint(path):
    """Upgrade only a running S20 from the former cone-only interaction."""
    data = read(path)
    book.require(restorable(data), '이어갈 평가 기록을 찾을 수 없습니다.', 409)
    row = data.get('current')
    if data['stage'] != 2 or not isinstance(row, dict) or row.get('id') != 20:
        return
    mask, taken, placed = (row.get(k) for k in ('mask', 'taken', 'placed'))
    if not all(type(v) is int for v in (mask, taken, placed)):
        return
    # Tokens 4/5 are the cone, 6/7 are the newly independent fence. Never
    # award a physical action the learner did not do, or clear prior faults.
    if not (mask & 2 and taken & (1 << 4) and placed & (1 << 5)):
        return
    if taken & (1 << 6) or placed & (1 << 7):
        return
    fixed = dict(row, mask=mask & ~2,
                 trail=[b for b in native.array(row, 'trail', 8) if b != 2])
    if 'events' in row:
        fixed['events'] = [e for e in native.array(row, 'events', 2048)
                           if not (isinstance(e, dict) and e.get('kind') == 'confirm' and e.get('bit') == 2)]
    native.translate(native.decode_round(fixed), fixed)
    # Only a deliberate resume updates the local slot. Keep the original byte
    # for byte, including its original marking and the completed sites.
    before = path.read_bytes()
    book.require(json.loads(before) == data, '저장 기록이 바뀌었습니다. 다시 시도해 주세요.', 409)
    backup = path.with_name('Training.before-fence-' + uuid.uuid4().hex + '.json')
    with backup.open('xb') as out:
        out.write(before)
    write(path, dict(data, current=fixed))

def exit_message(logfile):
    """Use the private game log for a specific diagnosis without exposing it."""
    try:
        with logfile.open('rb') as stream:
            length = stream.seek(0, os.SEEK_END)
            stream.seek(max(0, length - 65536))
            tail = stream.read().lower()
        if b'ran out of memory allocating' in tail or b'the paging file is too small' in tail:
            return ('메모리가 부족해 게임이 종료됐습니다. 사용하지 않는 앱을 닫고 Windows 드라이브의 '
                    '여유 공간을 확보한 뒤 다시 실행해 주세요. 저장된 평가는 이어갈 수 있습니다.')
    except OSError:
        pass
    return '언리얼 게임이 종료됐습니다. 저장한 평가를 이어서 진행할 수 있습니다.'

def windows_memory():
    """Physical capacity and remaining system commit, in bytes."""
    if os.name == 'nt':
        import ctypes as ct
        class Memory(ct.Structure):
            _fields_ = [('size', ct.c_uint32), ('load', ct.c_uint32),
                        ('physical', ct.c_uint64), ('free_ram', ct.c_uint64),
                        ('commit_limit', ct.c_uint64), ('free_commit', ct.c_uint64),
                        ('rest', ct.c_uint64*3)]
        info = Memory()
        info.size = ct.sizeof(info)
        if ct.windll.kernel32.GlobalMemoryStatusEx(ct.byref(info)):
            return info.physical, info.free_commit
    return 0, 0

def small_memory_pc(physical=None):
    if physical is None:
        physical, _ = windows_memory()
    return 0 < physical < 12 * 1024**3

def still_title():
    physical, free_commit = windows_memory()
    return small_memory_pc(physical) and free_commit < 4 * 1024**3

FIXED_RESOLUTIONS = {'fhd': (1920, 1080), 'qhd': (2560, 1440)}
QUALITY_PRESETS = ('performance', 'balanced', 'clear', *FIXED_RESOLUTIONS)
DEFAULT_QUALITY = 'clear'

def stream_flags(server, quality=DEFAULT_QUALITY):
    # Fixed resolutions inherit the clear preset's device-specific effects.
    fixed_size = FIXED_RESOLUTIONS.get(quality)
    if fixed_size:
        quality = 'clear'
    physical, _ = windows_memory()
    compact = small_memory_pc(physical)
    shared = 0 < physical <= 8 * 1024**3
    # Keep the original scene/HUD presets. Capture at the display target,
    # leaving a little room in WebRTC's input rate limit for frame jitter.
    opts = {
        'r.PSOPrecache.GlobalShaders':0, 'r.PSOPrecaching':0,
        'r.AntiAliasingMethod':2, 'r.TemporalAA.Quality':2, 'r.Tonemapper.Sharpen':0.38,
        'PixelStreaming2.WebRTC.VideoPacing.MaxDelay':8,
        'PixelStreaming2.WebRTC.VideoPacing.Factor':3,
    }
    extra=[]
    if compact:
        opts.update({
            'r.ScreenPercentage':75, 'r.TemporalAA.Quality':1, 'r.PostProcessAAQuality':3,
            'r.ShadowQuality':2, 'r.Shadow.MaxResolution':512, 'r.Shadow.MaxCSMResolution':512,
            'r.Shadow.CSM.MaxCascades':1, 'r.Shadow.DistanceScale':0.35, 'r.Shadow.RadiusThreshold':0.063,
            'r.SSR.Quality':0, 'r.VolumetricFog':0, 'r.BloomQuality':0,
            'r.AmbientOcclusionLevels':0, 'r.LensFlareQuality':0, 'r.DepthOfFieldQuality':0,
            'r.TranslucencyLightingVolume.Dim':12, 'r.TranslucencyLightingVolume':0,
            'r.ViewDistanceScale':0.85, 'r.SkeletalMeshLODBias':1,
            'r.StaticMeshLODDistanceScale':3.3, 'foliage.LODDistanceScale':0.28, 'foliage.MinLOD':1,
            'r.Streaming.PoolSize':336, 'r.Streaming.UseFixedPoolSize':1,
            'r.Streaming.MipBias':1, 'r.Streaming.UsePerTextureBias':0,
            'r.Streaming.MaxTempMemoryAllowed':20, 'r.EarlyZPass':0,
        })
        width,height=1024,576
        if shared:
            # The 8 GB test laptop shares RAM with its GPU. Bound allocations
            # made before entering a site, including the two particle buffers.
            # Keep the HUD, training data, input rate and WebRTC audio intact.
            width,height=960,540
            opts.update({
                'fx.GPUSimulationTextureSizeX':256, 'fx.GPUSimulationTextureSizeY':256,
                'r.PhysicsField.ClipmapResolution':16, 'r.RenderTargetPoolMin':48,
                'r.Streaming.PoolSize':176, 'r.Streaming.MaxTempMemoryAllowed':12,
                'r.Streaming.MipBias':2, 'r.Streaming.MaxEffectiveScreenSize':1024,
                'r.ScreenPercentage':68, 'r.ShadowQuality':0,
                'r.Shadow.MaxResolution':256, 'r.Shadow.MaxCSMResolution':256,
                'r.VolumetricCloud':0, 'r.SSR.Temporal':0,
            })
        start,low,high=4_000_000,2_900_000,6_500_000
        extra += ['-NoRHIThread']
        # Retain the original performance preset. Render 3D separately from
        # the full-resolution HUD. Both higher presets keep the memory limits.
        if quality in ('balanced','clear'):
            clear=quality=='clear'
            width,height=(1280,720) if clear else ((1088,612) if shared else (1152,648))
            start,low,high=4_900_000,3_100_000,8_200_000
            if shared:
                # Keep the clear preset and its higher native scene resolution.
                scale=70 if clear else 71
            else:
                scale=85 if clear else 78
                if clear:
                    start,low,high=6_100_000,3_900_000,10_700_000
            opts.update({
                'r.ScreenPercentage':scale, 'r.Tonemapper.Sharpen':0.74 if clear else 0.77,
                'r.Streaming.MipBias':1, 'r.Streaming.MaxEffectiveScreenSize':width,
                'r.MaxAnisotropy':4, 'r.TemporalAAFilterSize':0.76, 'r.TemporalAACurrentFrameWeight':0.20,
                'r.Tonemapper.Quality':1, 'r.LightShaftQuality':0, 'r.ParticleLightQuality':0,
                'r.SkyAtmosphere.FastSkyLUT':1, 'r.SkyAtmosphere.FastSkyLUT.SampleCountMax':16,
            })
    else:
        # Allow the installed hardware encoder when available.
        width,height=1280,720
        start,low,high=8_000_000,5_000_000,16_000_000
        if quality=='performance':
            opts.update({'r.ScreenPercentage':75,'r.TemporalAA.Quality':1,'r.ShadowQuality':2,
                         'r.Shadow.MaxResolution':512,'r.SSR.Quality':0,'r.VolumetricFog':0})
        elif quality=='clear':
            width,height=1600,900
            start,low,high=11_000_000,7_000_000,21_000_000
            opts.update({'r.ScreenPercentage':100,'r.Tonemapper.Sharpen':0.54,'r.MaxAnisotropy':8})
        else:
            opts['r.Tonemapper.Sharpen']=0.54
    if fixed_size:
        width, height = fixed_size
        opts['r.ScreenPercentage'] = 100
        if compact:
            opts['r.Streaming.MaxEffectiveScreenSize'] = width
    ini = '-ini:Engine:[HTTP]:bEnableHttp=False'+''.join(
        f',[SystemSettings]:{k}={v}' for k,v in opts.items())
    if shared and compact:
        # The compact preset already runs D3D11 without a separate RHI
        # thread. Submit directly and release immutable mesh/atlas uploads.
        # Vehicle transforms, collision, workers and the HUD stay live.
        extra += ['-FieldScenery','-forcerhibypass']
    if compact and quality=='clear':
        start,low,high=9_500_000,7_200_000,12_000_000
    # A real hardware encode is probed before advertising H.264. UE can
    # fall back to its stock software encoder on an unsupported adapter.
    # The browser sends controls, never video. An empty codec preference
    # list lets the one-way track use the selected encoder directly.
    extra += [
        '-FieldIntelVideo','-PixelStreamingEncoderCodec=H264',
        # Discard earlier frames whose GPU copies finish after a newer frame.
        # The game only enables this producer after the Intel H.264 probe.
        '-FieldOrderedVideo',
        # A shared MediaIO surface could be reused while the stream still
        # referenced it. Use Pixel Capture's own copy and wait for its GPU
        # fence before handing the texture to the encoder.
        '-PixelStreamingUseMediaCapture=false',
        '-PixelStreamingCaptureUseFence=true',
        '-PixelStreamingWebRTCDisableReceiveVideo=true',
        '-PixelStreamingWebRTCCodecPreferences=,',
        '-PixelStreamingWebRTCDisableFrameDropper=true',
        '-PixelStreamingWebRTCVideoPacingFactor=3',
        '-PixelStreamingWebRTCVideoPacingMaxDelay=8',
    ]
    # Aim for at least 35 displayed fps. Allow for capture jitter without
    # rendering the scene at the higher WebRTC admission rate. Preserve the
    # previous clear preset's per-frame bit budget for local hardware H.264.
    fps=40
    transport_fps=48
    if quality=='clear':
        start,low,high=(min(21_000_000, b*fps//30) for b in (start,low,high))
        if fixed_size:
            # Preserve the 900p preset's bits per pixel on the local stream.
            start,low,high=(b*width*height//(1600*900) for b in (start,low,high))
    extra.append(f'-FieldVideoRate={fps}')
    return [
        '-d3d11','-RenderOffscreen','-windowed','-ForceRes',f'-ResX={width}',f'-ResY={height}',
        '-Unattended','-NoSplash','-NoCrashDialog','-NoPause','-NoLiveCoding','-NoVSync',
        '-NoAnalytics','-NoSteam','-NoEOS','-AudioMixer','-AllowAudioPlayback',
        f'-ExecCmds=t.MaxFPS {fps},DisableAllScreenMessages',ini,
        '-PixelStreamingConnectionURL='+server.engine_url,
        f'-PixelStreamingWebRTCFps={transport_fps}', f'-PixelStreamingWebRTCStartBitrate={start}',
        f'-PixelStreamingWebRTCMinBitrate={low}', f'-PixelStreamingWebRTCMaxBitrate={high}',
        '-PixelStreamingWebRTCDisableReceiveAudio=true',
        '-PixelStreamingEncoderEnableSimulcast=false', *extra
    ]

def run_game(windows, link, home, save, server, quality=DEFAULT_QUALITY):
    env = {k:v for k,v in os.environ.items() if not k.upper().startswith(
        ('GMS_', 'GMS키', 'LAW_OC', 'DATA_GO_KR_', 'OPENAI_', 'DJANGO_', 'SF_', 'AWS_', 'AZURE_'))}
    env['SF_TRAINING_LINK'] = link.as_posix()
    env['SF_TRAINING_SAVE'] = save.as_posix()
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = subprocess.SW_HIDE
    return subprocess.Popen([
        str(windows / BINARY), '-FieldAcademy', '-UserDir=' + home.as_posix(),
        '-abslog=' + (link / 'game.log').as_posix(), *stream_flags(server,quality)],
        cwd=windows, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL, startupinfo=startup, creationflags=subprocess.CREATE_NO_WINDOW)

class InputQueue:
    """Coalesce typing, never silently overwrite a submitted question."""
    def __init__(self):
        self._lock = threading.Lock()
        self._queue = deque()

    def push(self, op, text):
        with self._lock:
            q = self._queue
            if q and q[-1]['op']=='edit' and op in ('send','edit','back'):
                q.pop()
            if op == 'blur' and q and q[-1]['op']=='blur':
                return
            book.require(len(q)<32, '입력이 지연되고 있습니다. 잠시 뒤 다시 시도해 주세요.',429)
            q.append(dict(op=op,text=text))

    def dispatch(self, path, connected):
        with self._lock:
            if not self._queue or path.exists():
                return
            if not connected and self._queue[0]['op']!='blur':
                return
            write(path, self._queue[0])
            self._queue.popleft()

class Instance:
    def __init__(self, bridge, owner, mode, number, quality=DEFAULT_QUALITY, *, retry_types=None, course=None):
        self.bridge, self.owner = bridge, owner
        self.mode, self.number = mode, number
        # Null slot means a continuous five-case paper. Old sessions used an integer slot.
        self.course = course
        self.course_stamp = None
        self.completed = 0
        self.id = uuid.uuid4().hex
        self.home = bridge.home(owner)
        self.link = self.home / 'sessions' / self.id
        self.link.mkdir(parents=True, exist_ok=False)
        if course:
            assigned=training.assigned_course(owner,course[0])
            self.save=prepare_course(self.home,assigned)
            self.types=assigned.types
        else:
            self.save = self.home / 'Training.json'
            self.types = retry_types or book.policy(owner)
        setup = {'mode':mode, 'case':number}
        if self.types:
            setup['types'] = self.types
        if course:
            setup.update(course=course[0], slot=course[1])
        write(self.link / 'session.json', setup)
        self.sig = Signaller(bridge.origin)
        self.touched = time.monotonic()
        self.view, self.results = {}, {}
        self.error, self.inputs = '', InputQueue()
        self.stopping = threading.Event()
        self.done = threading.Event()
        self.ready = False
        try:
            self.process = run_game(bridge.windows, self.link, self.home, self.save, self.sig, quality)
        except Exception:
            self.sig.close()
            raise
        self.worker = threading.Thread(target=self.run, daemon=True, name='field-session')
        self.worker.start()

    def describe(self):
        ok = not self.done.is_set()
        result = self.results.get(self.view.get('key','').lower())
        return dict(enabled=True, running=ok, id=self.id, mode='course' if self.course else self.mode,
                    url=self.sig.browser_url if ok else '', stopping=self.stopping.is_set(),
                    connected=self.sig.linked, view=self.view, assessment=result,
                    error=self.error or self.view.get('error',''))

    def control(self, op, data):
        self.touched = time.monotonic()
        if op == 'end':
            self.stopping.set()
        elif op in ('playing','pause'):
            self.ready = op == 'playing'
        elif op == 'noteChoice':
            value = data.get('text')
            book.require(value in ('1','2','3','4','5','6','close'), '수첩 항목을 확인해 주세요.')
            self.inputs.push(op,value)
        elif op in ('send','edit','back','blur','notebook'):
            value = book.short(data,'text',500,True) if op in ('send','edit') else ''
            self.inputs.push(op,value)
        elif op != 'tick':
            raise book.Rejected('지원하지 않는 명령입니다.')
        return self.describe()

    def hint(self,request):
        ticket = request.get('ticket')
        if not isinstance(ticket,str) or not re.fullmatch('[0-9a-fA-F]{32}',ticket):
            return
        try:
            reply = native.hint(request)
        except Exception as exc:
            log.warning('Hint unavailable (%s)', type(exc).__name__)
            reply = {}
        if not self.done.is_set():
            write(self.link / (ticket+'.reply'), dict(ticket=ticket,**reply))
        close_old_connections()

    def jobs(self):
        if self.course:
            update=changed(self.save,self.course_stamp)
            if update:
                state,self.course_stamp=update
                try:
                    rows=native.array(state,'completed',book.EXAM_SIZE)
                    if len(rows)>self.completed:
                        paper=sync_course(self.owner,self.course[0],state)
                        self.completed=len(rows)
                        if paper.phase=='finished':
                            self.results[self.course[0]]=str(paper.pk)
                except book.Rejected as exc:
                    self.error='교육 기록을 확인하지 못했습니다. '+exc.message
                finally:
                    close_old_connections()
        for file in self.link.glob('result-*.json'):
            try:
                payload = read(file)
                if not payload:
                    continue
                record = native.finish(self.owner, payload, course=self.course)
                self.results[native.field_id(payload['key'])] = record['assessment']
                self.error = ''
                file.replace(file.with_suffix('.imported'))
            except book.Rejected as exc:
                self.error = '점검 기록을 확인하지 못했습니다. ' + exc.message
                log.warning('Event mismatch: %s', exc.message)
                file.replace(file.with_suffix('.pending'))
            finally:
                close_old_connections()
        if self.stopping.is_set():
            return
        for file in self.link.glob('hint-*.json'):
            details = read(file)
            if not details:
                continue
            file.replace(file.with_suffix('.sent'))
            threading.Thread(target=self.hint,args=(details,),daemon=True,name='field-pod').start()

    def run(self):
        last_beat = next_jobs = last_stamp = 0
        start = time.monotonic()
        missed_since = None
        marker, notice = self.link / 'playing', self.link / 'view.json'
        try:
            while self.process.poll() is None and not self.stopping.wait(.055):
                now = time.monotonic()
                if now-self.touched > 45 and not self.sig.linked:
                    self.stopping.set()
                    break
                try:
                    if now-last_beat >= 3.:
                        (self.link / 'alive').touch()
                        last_beat = now
                    connected = self.ready and self.sig.linked
                    if connected != marker.exists():
                        if connected:
                            marker.touch()
                        else:
                            marker.unlink(missing_ok=True)
                    update = changed(notice,last_stamp)
                    if update:
                        self.view, last_stamp = update
                    if now >= next_jobs:
                        self.jobs()
                        next_jobs = now + .18
                    self.inputs.dispatch(self.link / 'input.json',connected)
                    missed_since = None
                except (PermissionError,FileNotFoundError):
                    # A process may be finishing a file move. Keep the last good
                    # state and try again on the next tick, including queued input.
                    missed_since = missed_since or now
                    if now-missed_since > 12.:
                        raise
                    continue
                if now-start>150 and not self.view and not self.sig.streamer:
                    self.error = '게임 시작 시간이 초과됐습니다. 그래픽 드라이버를 확인해 주세요.'
                    break
            if not self.stopping.is_set() and self.process.poll() not in (0,None):
                self.error = exit_message(self.link / 'game.log')
        except Exception as exc:
            self.error = '게임 연결을 확인할 수 없습니다. 다시 실행해 주세요.'
            log.exception('Session ended (%s)',type(exc).__name__)
        finally:
            self.stopping.set()
            try:
                if self.process.poll() is None:
                    (self.link / 'quit').touch()
                    try:
                        self.process.wait(timeout=14)
                    except subprocess.TimeoutExpired:
                        # Only this session's own offscreen child is in scope.
                        self.process.terminate()
                        self.process.wait(timeout=6)
                self.jobs()
            finally:
                self.sig.close()
                close_old_connections()
                self.done.set()

class Bridge:
    def __init__(self, root, origin):
        self.origin = origin
        self.windows = find_game(root)
        self.data = settings.RUNTIME / 'play'
        self.data.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self.active = None
        self.source = Path(os.environ.get('SF_LAST_SLOT', self.windows / SLOT))
        self.checked = set()

    def home(self, owner):
        return self.data / str(owner.pk)

    def recover(self, owner):
        # A workstation can import its own legacy v2 checkpoint on first use.
        # All subsequent native and browser saves remain separate.
        if owner.pk in self.checked:
            return
        with self.lock:
            if owner.pk in self.checked:
                return
            base = self.home(owner)
            base.mkdir(parents=True, exist_ok=True)
            target = base / 'Training.json'
            if not target.exists() and self.source.is_file() and not (self.data / 'imported').exists():
                data = read(self.source)
                if data.get('version') in (2,3) and data.get('stage') in (1,2,3,4,5):
                    data.setdefault('attempt', str(uuid.uuid4()))
                    write(target, data)
                    (self.data / 'imported').touch()
            finished = read(target)
            if finished.get('stage') == 5 and finished.get('attempt'):
                try:
                    native.finish(owner, dict(finished,key=finished['attempt']),legacy=finished.get('version')==2)
                except book.Rejected:
                    log.warning('Original checkpoint left intact.')
            # A process may have exited between saving an exam and accepting
            # its last message. Import by run UUID so a retry is idempotent.
            for item in (base/'sessions').glob('*/result-*.json'):
                try:
                    setup = read(item.parent / 'session.json')
                    slot = setup.get('slot')
                    course = (setup['course'], slot) if setup.get('course') and (type(slot) is int or slot is None) else None
                    native.finish(owner, read(item), legacy=True, course=course)
                    item.replace(item.with_suffix('.imported'))
                except book.Rejected:
                    log.warning('Incomplete record retained.')
            if owner.role=='trainee':
                active=training.open_course(owner)
                if active:
                    try:
                        sync_course(owner,str(active.pk),read(course_file(base,active)))
                    except book.Rejected:
                        log.warning('Course checkpoint retained for review.')
            self.checked.add(owner.pk)

    def status(self, owner):
        self.recover(owner)
        state = read(self.home(owner)/'Training.json')
        pending = restorable(state)
        with self.lock:
            session = self.active
            current = dict(enabled=True,running=False)
            if session and not session.done.is_set():
                if session.owner.pk == owner.pk:
                    current = session.describe()
                else:
                    current['busy'] = True
            # Show the completed cases and current destination only.
            history=[r.get('id') for r in state['completed'] if isinstance(r,dict)] if pending else []
            active=state.get('current') if pending else None
            return dict(current, resume=pending, completed=len(history), completedCases=history,
                        currentCase=active.get('id') if isinstance(active,dict) else None,
                        resumeTypes=state.get('types',[]) if pending else [],
                        scores=route_scores(state), stillTitle=still_title())

    def launch(self, owner, data, course=None):
        mode = book.short(data,'mode',16)
        if mode not in MODES:
            return self.control(owner, mode, data)
        quality=data.get('quality',DEFAULT_QUALITY)
        book.require(quality in QUALITY_PRESETS, '화질 설정을 다시 선택해 주세요.')
        self.recover(owner)
        number = book.integer(data,'case',1,24) if mode in CASE_MODES else 0
        book.require(os.name=='nt' and (self.windows/BINARY).is_file(),
                    'Windows 게임 폴더를 찾을 수 없습니다. 압축을 모두 풀고 실행해 주세요.',503)
        book.require((self.windows/'SafeFactoryUE/Content/FieldData/Training.json').is_file(),
                    '공장 자료를 찾을 수 없습니다. 게임 폴더를 확인해 주세요.',503)
        with self.lock:
            previous = self.active
            if previous and not previous.done.is_set():
                if previous.stopping.is_set():
                    previous.done.wait(17)
                elif previous.owner.pk==owner.pk:
                    book.require(previous.course==course,
                                 '다른 현장이 실행 중입니다. 먼저 진행 중인 현장을 종료해 주세요.',409)
                    return self.status(owner)
            book.require(not previous or previous.done.is_set(),
                         '이 PC에서 다른 현장이 실행 중입니다.',409)
            try:
                if mode=='resume' and not course:
                    resume_checkpoint(self.home(owner)/'Training.json')
                if mode=='retry':
                    from .engine import owned,assessment_summary
                    previous_exam=owned(owner,native.field_id(data.get('assessment')))
                    book.require(assessment_summary(previous_exam)['passed'] is False,
                                 '재시험 대상인 점검을 선택해 주세요.',409)
                    self.active=Instance(self,owner,mode,0,quality,retry_types=previous_exam.types or book.policy(owner))
                else:
                    self.active = Instance(self,owner,mode,number,quality,course=course)
            except OSError:
                raise book.Rejected('게임을 시작할 수 없습니다. 저장 경로와 게임 파일을 확인해 주세요.',503)
            return self.status(owner)

    def control(self, owner, op, data):
        key = book.short(data,'id',32)
        with self.lock:
            game = self.active
            book.require(game and game.id==key and game.owner.pk==owner.pk,
                         '종료된 현장입니다. 시작 화면에서 다시 열어 주세요.',409)
            return game.control(op, data)

    def close(self):
        game = self.active
        if game and not game.done.is_set():
            game.stopping.set()
            game.done.wait(24)
