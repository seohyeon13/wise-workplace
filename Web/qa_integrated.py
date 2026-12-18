"""Local deterministic QA only. No production route accepts seeds or UE flags."""
import json, os, sys
from pathlib import Path
base=Path(__file__).resolve().parent
os.environ.update(SF_GAME_PORT='8794',SF_OFFLINE='1',DJANGO_SETTINGS_MODULE='portal.settings')
fixtures=os.environ.get('SF_QA_FIXTURES')=='1'
home=Path(os.environ['SF_DATA_HOME']).resolve()
if home!=base/'runtime'/('fixture8794' if fixtures else 'cast8794'):
    raise RuntimeError('Choose the dedicated offline QA directory')
if fixtures:
    home.mkdir(parents=True,exist_ok=True)
    os.environ['SF_WEB_ROOT']=str(base/'client/dist3d')
os.environ['SF_LAST_SLOT']=str(home/'no_shared_progress.json') if not (home/'import-once.json').exists() else str(home/'import-once.json')
import django
django.setup()
from academy import bridge
import start
production=bridge.stream_flags
def reproducible(server, quality=bridge.DEFAULT_QUALITY):
    seed=209 if fixtures else int((home/'seed.txt').read_text('ascii').strip())
    assert 0 < seed < 1000000
    params=production(server,quality)+['-FieldSeed='+str(seed),'-ForceLogFlush']
    return params+(['-FieldTest=BrowserSteps'] if fixtures else [])
# Only this offline test process stages the fixed Unreal QA plan. A map
# visit pauses the test before the scripted worker or equipment approach.
if fixtures:
    real_launch=bridge.run_game
    def launch(windows,link,profile,save,server,quality=bridge.DEFAULT_QUALITY):
        if not profile.resolve().is_relative_to((home/'play').resolve()):
            raise RuntimeError('QA profile outside the test directory')
        plan=profile/'Saved/FieldReview/Tests/BrowserSteps.json'
        plan.parent.mkdir(parents=True,exist_ok=True)
        steps=[]
        for i in range(10):
            steps.extend([{'do':'await','key':'map'+str(i),'page':6,'delay':34,'max':60000},
                          {'do':'fixtureStep','delay':2}])
        plan.write_text(json.dumps({'play':steps}),'utf8')
        return real_launch(windows,link,profile,save,server,quality)
    bridge.run_game=launch
bridge.stream_flags=reproducible
start.main()
