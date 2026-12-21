"""Transport, ownership, checkpoint recovery and agent invariants."""
import json
import tempfile
import uuid
from pathlib import Path
from unittest.mock import patch
from django.test import TestCase, Client, SimpleTestCase, override_settings
from . import book, native, engine, report_agent, coach
from .bridge import InputQueue, Instance, Bridge, read, write, changed, stream_flags, resume_checkpoint, exit_message
from .models import Assessment, Profile
from .test_native import sample, payload
from .tests import new_user

class Controls(SimpleTestCase):
    def test_inspection_route_shows_only_valid_scores_for_an_unfinished_exam(self):
        from .bridge import route_scores
        state = dict(version=2, stage=1, completed=[
            dict(mistakes=0), dict(mistakes=3), dict(mistakes=12),
            dict(mistakes=-1), dict(mistakes=True), None, dict(mistakes=1)
        ])
        self.assertEqual(route_scores(state), [10, 7, 0, None, None, None])
        self.assertEqual(route_scores(dict(state, stage=0)), [])
        self.assertEqual(route_scores(dict(state, completed=None)), [])
        self.assertEqual(route_scores({}), [])

    def test_8gb_profile_reserves_memory_for_the_game(self):
        from types import SimpleNamespace
        from . import bridge
        server=SimpleNamespace(engine_url='ws://127.0.0.1:8322/game')
        gb=1024**3
        for ram,commit,width,poster in [(8,3,1280,True),(8,6,1280,False),
                                        (10,6,1280,False),(16,8,1600,False),(0,0,1600,False)]:
            with self.subTest(ram=ram,commit=commit),patch.object(bridge,'windows_memory',return_value=(ram*gb,commit*gb)):
                flags=stream_flags(server)
                self.assertIn('-ResX='+str(width),flags)
                self.assertEqual(bridge.still_title(),poster)
                self.assertEqual('fx.GPUSimulationTextureSizeX=256' in ' '.join(flags),ram==8)
                self.assertIn('-AllowAudioPlayback',flags)
                self.assertIn('-PixelStreamingWebRTCFps=48',flags)

    def test_quality_presets_keep_the_budget_and_full_size_hud(self):
        from types import SimpleNamespace
        from . import bridge
        server=SimpleNamespace(engine_url='ws://127.0.0.1:8322/game')
        for gb,expected in [(8,(960,1088,1280)),(10,(1024,1152,1280)),(16,(1280,1280,1600))]:
            with patch.object(bridge,'windows_memory',return_value=(gb*1024**3,4*1024**3)):
                self.assertEqual(stream_flags(server),stream_flags(server,'clear'))
                for quality,width in zip(('performance','balanced','clear'),expected):
                    with self.subTest(gb=gb,quality=quality):
                        flags=stream_flags(server,quality)
                        self.assertIn(f'-ResX={width}',flags)
                        self.assertIn(f'-ResY={width*9//16}',flags)
                        self.assertIn('-PixelStreamingWebRTCFps=48',flags)
                        self.assertIn('-FieldOrderedVideo',flags)
                        self.assertEqual([v for v in flags if v.startswith('-PixelStreamingUseMediaCapture=')],
                                         ['-PixelStreamingUseMediaCapture=false'])
                        self.assertEqual([v for v in flags if v.startswith('-PixelStreamingCaptureUseFence=')],
                                         ['-PixelStreamingCaptureUseFence=true'])
                        self.assertIn('-AllowAudioPlayback',flags)
                        ini=next(v for v in flags if v.startswith('-ini:'))
                        if gb==8:
                            self.assertIn('r.Streaming.PoolSize=176,',ini)
                            self.assertIn('r.Streaming.MipBias='+('2' if quality=='performance' else '1')+',',ini)
                            self.assertIn('r.ScreenPercentage='+dict(performance='68',balanced='71',clear='70')[quality]+',',ini)
                        self.assertIn('-PixelStreamingEncoderEnableSimulcast=false',flags)

    def test_35fps_target_preserves_the_scene_and_audio(self):
        from types import SimpleNamespace
        from . import bridge
        server=SimpleNamespace(engine_url='ws://127.0.0.1:8322/game')
        # Memory pressure should never silently choose a lower preset.
        for ram,width,scale in [(8,1280,70),(10,1280,85),(16,1600,100)]:
            with self.subTest(ram=ram), patch.object(bridge,'windows_memory',return_value=(ram*1024**3,2*1024**3)):
                flags=stream_flags(server)
                self.assertEqual(flags,stream_flags(server,'clear'))
                self.assertIn(f'-ResX={width}',flags)
                self.assertIn(f'-ResY={width*9//16}',flags)
                self.assertIn('-ExecCmds=t.MaxFPS 40,DisableAllScreenMessages',flags)
                self.assertIn('-AudioMixer',flags)
                self.assertIn('-AllowAudioPlayback',flags)
                self.assertNotIn('-NoSound',flags)
                self.assertEqual('-FieldScenery' in flags,ram==8)
                self.assertEqual('-forcerhibypass' in flags,ram==8)
                self.assertEqual('-NoRHIThread' in flags,ram<12)
                opt=dict(f.split('=',1) for f in flags if '=' in f)
                self.assertEqual(opt['-FieldVideoRate'],'40')
                self.assertGreaterEqual(int(opt['-PixelStreamingWebRTCMaxBitrate']),16_000_000)
                self.assertGreaterEqual(int(opt['-PixelStreamingWebRTCStartBitrate']),12_600_000)
                self.assertLessEqual(int(opt['-PixelStreamingWebRTCMinBitrate']),int(opt['-PixelStreamingWebRTCStartBitrate']))
                self.assertLessEqual(int(opt['-PixelStreamingWebRTCStartBitrate']),int(opt['-PixelStreamingWebRTCMaxBitrate']))
                values=dict(part.split('=',1) for part in opt['-ini:Engine:[HTTP]:bEnableHttp'].split(',[SystemSettings]:')[1:])
                self.assertEqual(int(values['r.ScreenPercentage']),scale)
                self.assertEqual(values['r.AntiAliasingMethod'],'2')
                self.assertEqual(int(values['r.MaxAnisotropy']),4 if ram<12 else 8)
                if ram<12:
                    self.assertEqual(values['r.Streaming.MipBias'],'1')

    def test_game_launch_uses_clear_only_when_quality_is_omitted(self):
        from . import bridge
        with tempfile.TemporaryDirectory() as d, override_settings(RUNTIME=Path(d)):
            root=Path(d)
            game=Bridge(root,'http://127.0.0.1:8121')
            game.windows=root
            for name in (bridge.BINARY,'SafeFactoryUE/Content/FieldData/Training.json'):
                target=root/name
                target.parent.mkdir(parents=True,exist_ok=True)
                target.touch()
            with patch.object(bridge,'os',name='platform') as platform, patch.object(bridge,'Instance') as start, \
                    patch.object(game,'recover'), patch.object(game,'status'):
                platform.name='nt'
                for selected in (None,'balanced','performance','clear'):
                    request={'mode':'exam'}
                    if selected is not None:
                        request['quality']=selected
                    game.active=None
                    game.launch(None,request)
                    start.assert_called_once_with(game,None,'exam',0,selected or 'clear',course=None)
                    start.reset_mock()

    def test_invalid_quality_cannot_launch_or_modify_a_checkpoint(self):
        with tempfile.TemporaryDirectory() as d, override_settings(RUNTIME=Path(d)):
            instance=Bridge(Path(d),'http://127.0.0.1:8121')
            with patch.object(instance,'recover') as recover:
                for value in (False,None,{},[],123,'','BALANCED','clear -ResX=4096'):
                    with self.subTest(value=value),self.assertRaises(book.Rejected):
                        instance.launch(None,dict(mode='resume',quality=value))
                recover.assert_not_called()

    def test_resume_old_cone_keeps_pickups_mistakes_and_completed_rounds(self):
        old = dict(id=20, site=book.CASES[20]['facility'], viewed=True, mask=130, heard=0,
                   trail=[128,2], taken=19, placed=32, pack=[1,0], mistakes=1, choices=0,
                   reasons=1, early=0, events=[
                       dict(kind='confirm',id=0,bit=128), dict(kind='object',id=1,bit=1),
                       dict(kind='object',id=0,bit=1), dict(kind='object',id=4,bit=2),
                       dict(kind='fault',id=2,bit=2,choice=0), dict(kind='object',id=5,bit=2),
                       dict(kind='confirm',id=0,bit=2)])
        data = dict(version=2, stage=2, completed=[sample(1)], current=old, attempt=str(uuid.uuid4()))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'Training.json'
            write(p,data)
            original=p.read_bytes()
            resume_checkpoint(p)
            resume_checkpoint(p)
            backups=list(p.parent.glob('Training.before-fence-*.json'))
            self.assertEqual(len(backups),1)
            self.assertEqual(backups[0].read_bytes(),original)
            self.assertEqual(read(p),dict(data,current=dict(old,mask=128,trail=[128],events=old['events'][:-1])))
            a=native.decode_round(read(p)['current'])
            self.assertEqual(a.points,9)
            self.assertEqual(a.inventory,[1,0])
            self.assertEqual(a.placed,[5])
            self.assertIn('울타리', book.available(a)['item6'])
            write(p,dict(data,current=sample(20)))
            current=p.read_bytes()
            resume_checkpoint(p)
            self.assertEqual(p.read_bytes(),current)
            self.assertEqual(len(list(p.parent.glob('Training.before-fence-*.json'))),1)

    def test_game_memory_failure_has_actionable_exit_message(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'game.log'
            generic=exit_message(p)
            p.write_bytes(b'other failure')
            self.assertEqual(exit_message(p), generic)
            p.write_bytes(b'x'*70000+b'Ran out of memory allocating 23000000 bytes')
            self.assertIn('메모리가 부족',exit_message(p))
            self.assertNotIn('23000000',exit_message(p))

    def test_stream_profile_preserves_one_input_and_simulation(self):
        from types import SimpleNamespace
        from . import bridge
        server = SimpleNamespace(engine_url='ws://127.0.0.1:8322/game')
        for compact in (True,False):
            with self.subTest(compact=compact), patch.object(bridge,'small_memory_pc',return_value=compact):
                flags=stream_flags(server)
                self.assertEqual(sum(f.startswith('-PixelStreamingConnectionURL=') for f in flags),1)
                self.assertIn('-PixelStreamingConnectionURL='+server.engine_url,flags)
                self.assertIn('-PixelStreamingEncoderEnableSimulcast=false',flags)
                self.assertIn('-PixelStreamingWebRTCDisableReceiveAudio=true',flags)
                self.assertIn('-AudioMixer',flags)
                self.assertNotIn('stat fps',' '.join(flags))
                self.assertNotIn('-FieldPerf',flags)
                opt=dict(f.split('=',1) for f in flags if '=' in f)
                self.assertEqual(9*int(opt['-ResX']),16*int(opt['-ResY']))
                fps=int(opt['-FieldVideoRate'])
                self.assertGreaterEqual(fps,35)
                self.assertGreater(int(opt['-PixelStreamingWebRTCFps']),fps)
                self.assertEqual(opt['-ExecCmds'],'t.MaxFPS 40,DisableAllScreenMessages')
                self.assertEqual(opt['-PixelStreamingEncoderCodec'],'H264')
                self.assertEqual(opt['-PixelStreamingWebRTCDisableReceiveVideo'],'true')
                self.assertEqual(opt['-PixelStreamingWebRTCCodecPreferences'],',')
                self.assertEqual(opt['-PixelStreamingWebRTCDisableFrameDropper'],'true')
                self.assertEqual(opt['-PixelStreamingWebRTCVideoPacingFactor'],'3')
                self.assertEqual(opt['-PixelStreamingWebRTCVideoPacingMaxDelay'],'8')
                self.assertIn('-FieldIntelVideo',flags)
                ini=opt['-ini:Engine:[HTTP]:bEnableHttp']
                self.assertTrue(ini.startswith("False,"))
                self.assertIn('PixelStreaming2.WebRTC.VideoPacing.MaxDelay=',ini)
                self.assertEqual('r.Streaming.PoolSize=' in ini,compact)
                self.assertEqual('-NoRHIThread' in flags,compact)
                self.assertNotIn('PixelStreaming2.Encoder.Codec=',ini)

    def test_keeps_text_and_submission_separate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.json'
            q=InputQueue()
            q.push('edit','다')
            q.push('edit','다음 일은')
            q.push('send','다음 일은 뭐야?')
            q.push('blur','')
            q.push('blur','')
            q.push('back','')
            q.dispatch(p,False)
            self.assertFalse(p.exists())
            q.dispatch(p,True)
            q.dispatch(p,True)
            self.assertEqual(read(p),dict(op='send',text='다음 일은 뭐야?'))
            p.unlink()
            q.dispatch(p,False)
            self.assertEqual(read(p)['op'],'blur')
            p.unlink()
            q.dispatch(p,True)
            self.assertEqual(read(p)['op'],'back')
            p.unlink()
            q.dispatch(p,True)
            self.assertFalse(p.exists())

    def test_notebook_accepts_only_known_menu_choices(self):
        session = Instance.__new__(Instance)
        session.inputs = InputQueue()
        with tempfile.TemporaryDirectory() as d, patch.object(session, 'describe', return_value={}):
            p = Path(d)/'input.json'
            for invalid in ('', '0', '7', '9', 'E', '99', ' close ', None, 1, [], {}):
                with self.subTest(value=invalid), self.assertRaises(book.Rejected):
                    session.control('noteChoice', {'text': invalid})
            session.inputs.dispatch(p, True)
            self.assertFalse(p.exists())
            for code in ('1', '2', '3', '4', '5', '6', 'close'):
                session.control('noteChoice', {'text': code})
                session.inputs.dispatch(p, True)
                self.assertEqual(read(p), {'op': 'noteChoice', 'text': code})
                p.unlink()

    def test_state_file_replacement_keeps_last_good_frame(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'view.json'
            self.assertIsNone(changed(p,1))
            write(p,{'case':13,'mask':135})
            with patch.object(Path,'stat',side_effect=PermissionError):
                self.assertIsNone(changed(p,1))
            with patch('academy.bridge.read',return_value={}):
                self.assertIsNone(changed(p,1))
            status,stamp=changed(p,1)
            self.assertEqual(status['mask'],135)
            self.assertIsNone(changed(p,stamp))

    def test_only_completed_input_is_accepted(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'event.json'
            self.assertEqual(read(p),{})
            p.write_text('{','utf8')
            self.assertEqual(read(p),{})
            p.write_text('[]','utf8')
            self.assertEqual(read(p),{})
            write(p,dict(title='문이 열렸습니다'))
            self.assertEqual(read(p)['title'],'문이 열렸습니다')

class GameApi(TestCase):
    def test_company_types_apply_to_new_exams_only(self):
        manager=Client(enforce_csrf_checks=True)
        csrf=manager.get('/api/session').json()['csrf']
        signup=dict(role='manager',username='policy01',password='password123',name='관리자',company='테스트')
        self.assertEqual(manager.post('/api/auth/signup',signup,content_type='application/json',
                                      HTTP_X_CSRFTOKEN=csrf).status_code,200)
        info=manager.get('/api/session').json()
        self.assertEqual(info['types'],[])
        self.assertEqual(info['catalogue']['limit'],book.BOOK['pass'])
        self.assertEqual(info['catalogue']['count'],5)
        def apply(types):
            return manager.post('/api/company/types',{'types':types},content_type='application/json',
                                HTTP_X_CSRFTOKEN=info['csrf'])
        for invalid in ([],None,'all',[{}],['x'],['fall','fall'],['chem']):
            self.assertEqual(apply(invalid).status_code,400)
        self.assertEqual(apply(['elec','fall']).status_code,200)
        profile=Profile.objects.get(user__username='policy01')
        first=engine.begin(profile)
        second=Client()
        self.assertTrue(second.login(username='policy01',password='password123'))
        self.assertCountEqual(second.get('/api/session').json()['types'],['elec','fall'])
        self.assertEqual(apply(['chem','fire']).status_code,200)
        self.assertCountEqual(engine.owned(profile,first['id']).types,['elec','fall'])
        self.assertCountEqual(engine.begin(profile)['types'],['chem','fire'])
        self.assertCountEqual(second.get('/api/history').json()['types'],['chem','fire'])

    def test_browser_never_sends_a_score(self):
        client=Client(enforce_csrf_checks=True)
        self.assertEqual(client.get('/api/history').status_code,401)
        session=client.get('/api/session').json()
        self.assertIsNone(session['user'])
        self.assertNotIn('entries',session)
        signup={'role':'manager','username':'safety01','password':'password123','name':'관리자','company':'테스트'}
        cred={'HTTP_X_CSRFTOKEN':session['csrf']}
        self.assertEqual(client.post('/api/auth/signup',signup,content_type='application/json',**cred).status_code,200)
        session=client.get('/api/session').json()
        self.assertEqual(session['user']['role'],'manager')
        self.assertEqual(len(session['catalogue']['cases']),24)
        self.assertFalse(session['ai'])
        self.assertFalse(session['native']['enabled'])
        self.assertNotIn('cycles',session['catalogue'])
        self.assertNotIn('fixes',session['catalogue']['cases'][0])
        data={'mode':'exam','points':60,'total':60,'passed':True}
        self.assertEqual(client.post('/api/native',data,content_type='application/json').status_code,403)
        cred={'HTTP_X_CSRFTOKEN':session['csrf']}
        self.assertEqual(client.post('/api/native',data,content_type='application/json',**cred).status_code,409)
        for path in ('/api/start', '/api/exam/'+str(uuid.uuid4())+'/step'):
            self.assertEqual(client.post(path,data,content_type='application/json',**cred).status_code,404)
        self.assertEqual(client.post('/api/native','[true]',content_type='application/json',**cred).status_code,400)
        self.assertFalse(Assessment.objects.exists())

    def test_wrong_owner_cannot_see_or_publish(self):
        owner=new_user()
        e=native.finish(owner,payload(*[sample(n)for n in book.BOOK['cycles'][0][:5]]))
        r=report_agent.draft(owner,e['assessment'])
        c=Client()
        c.post('/api/auth/signup',{'role':'manager','username':'other01','password':'password123','name':'타인','company':'다른 회사'},
               content_type='application/json')
        for p in ('/api/exam/'+e['assessment'],'/api/report/'+r['id']):
            self.assertEqual(c.get(p).status_code,404)
        self.assertEqual(c.post('/api/report/'+r['id']+'/publish',{'version':0},content_type='application/json').status_code,404)
        self.assertEqual(c.get('/api/history').json()['entries'],[])

    def test_legacy_read_only_import_and_recovery(self):
        owner=new_user()
        with tempfile.TemporaryDirectory() as d,override_settings(RUNTIME=Path(d)):
            b=Bridge(Path(d),'http://127.0.0.1:8121')
            b.source=Path(d)/'prior.json'
            data=payload(*[sample(n)for n in book.BOOK['cycles'][0][:6]])
            for c in data['completed']:
                del c['events']
            write(b.source,dict(version=2,stage=5,completed=data['completed']))
            original=b.source.read_bytes()
            b.recover(owner)
            self.assertEqual(b.source.read_bytes(),original)
            base=b.home(owner)
            current=read(base/'Training.json')
            self.assertIn('attempt',current)
            import_file=base/'sessions'/'local'/'result-task.json'
            import_file.parent.mkdir(parents=True)
            write(import_file,dict(data,key=current['attempt']))
            b.checked.clear()
            b.recover(owner)
            self.assertEqual(owner.assessments.count(),1)
            self.assertTrue(import_file.with_suffix('.imported').is_file())
            other=new_user()
            b.recover(other)
            self.assertEqual(other.assessments.count(),0)
            self.assertFalse((b.home(other)/'Training.json').exists())

    def test_only_available_supplies(self):
        count=0
        for n,c in book.CASES.items():
            for o in c['objects']:
                if o['source']<0:continue
                r=native.decode_round(sample(n),True)
                r.mask &= ~o['bit']
                self.assertFalse(book.visible(r,c['objects'][o['source']]))
                count+=1
        self.assertGreater(count,15)

    def test_critical_zero_and_no_double_debit(self):
        sheet=next(ids[:5] for ids in book.BOOK['cycles'] if any(book.CASES[i]['sif'] for i in ids[:5]))
        rounds=[sample(i)for i in sheet]
        weakest=next(r for r in rounds if book.CASES[r['id']]['sif'])
        weakest.update(mistakes=12,choices=12)
        weakest['events'][:0]=[dict(kind='fault',id=0,bit=0)for _ in range(12)]
        data=payload(*rounds)
        data.update(score=60,passed=True)
        owner=new_user()
        result=native.finish(owner,data)
        self.assertEqual(result['total'],40)
        self.assertFalse(result['passed'])
        self.assertEqual(result,native.finish(owner,data))
        draft=report_agent.draft(owner,result['assessment'])
        self.assertTrue(draft['draft']['critical'])
        self.assertEqual(draft['draft']['errors'],12)
        self.assertEqual(draft['draft']['focus'][0]['scenario'],book.CASES[weakest['id']]['id'])

    def test_tampered_inputs_never_change_grading(self):
        owner=new_user()
        result=native.finish(owner,payload(*[sample(i)for i in book.BOOK['cycles'][0][:5]]))
        with patch('academy.report_agent.ask',side_effect=coach.Unavailable('connection')):
            report=report_agent.draft(owner,result['assessment'])
            data=report_agent.publish(owner,report['id'],dict(version=0,author='연습',total=0,
                 feeling='기록 확인',passed=False))
        self.assertEqual(data['final']['reviewSource'],'fallback')
        self.assertIn('작업',data['final']['review']+' '+data['final']['overview'])
        self.assertEqual(data['final']['total'],50)
        self.assertTrue(data['final']['passed'])
        self.assertEqual(data['final']['author'],'연습')
        self.assertNotIn('total',data['final']['answers'])
