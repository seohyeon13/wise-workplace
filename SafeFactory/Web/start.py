"""Start the original game's local web interface on one Windows workstation."""
from __future__ import annotations
import argparse
import json
import os
import threading
import time
import webbrowser
from pathlib import Path
from urllib.request import urlopen

BASE = Path(__file__).resolve().parent

def alive(url):
    try:
        with urlopen(url + '/api/alive', timeout=1) as r:
            data = json.loads(r.read(512))
        return data.get('app') == 'safe-factory-vue' and data
    except (OSError, ValueError):
        return None

def main():
    project = (BASE / 'game-build.txt').is_file()
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8788 if project else 8790)
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--game', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--offline', action='store_true')
    parser.add_argument('--validate', action='store_true')
    parser.add_argument('--vite', action='store_true', help='Use the development client at 127.0.0.1:5173')
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error('Invalid port')
    url = f'http://127.0.0.1:{args.port}'
    if not args.validate:
        other = alive(url)
        if other:
            if not other.get('game'):
                raise SystemExit('이 포트에서 다른 버전이 실행 중입니다.')
            print('실행 중',url,flush=True)
            if not args.no_browser:
                webbrowser.open(url)
            return

    if args.offline:
        os.environ['SF_OFFLINE'] = '1'
    os.environ['SF_GAME_PORT'] = str(args.port)
    os.environ['DJANGO_SETTINGS_MODULE'] = 'portal.settings'
    if project:
        os.environ.setdefault('SF_DATA_HOME', str(BASE/'runtime/main'))
        if (BASE/'client/dist3d/index.html').is_file():
            os.environ.setdefault('SF_WEB_ROOT',str(BASE/'client/dist3d'))
    os.chdir(BASE)
    import django
    django.setup()
    from django.conf import settings
    from django.core.management import call_command
    from portal.wsgi import application
    from academy.bridge import Bridge, BINARY

    if not args.vite and not (settings.WEB_ROOT/'index.html').is_file():
        raise SystemExit('Vue 화면이 없습니다. 압축을 모두 푼 후 다시 실행해 주세요.')
    client_url='http://127.0.0.1:5173' if args.vite else url
    settings.BRIDGE=Bridge(BASE.parent,client_url)
    game=settings.BRIDGE.windows
    for expected in (BINARY,'SafeFactoryUE/Content/FieldData/Training.json',
            'SafeFactoryUE/Content/Paks/SafeFactoryUE-Windows.utoc',
            'SafeFactoryUE/Content/Paks/SafeFactoryUE-Windows.ucas'):
        if not (game/expected).is_file():
            raise SystemExit(f'게임 파일이 없습니다. {expected}\n압축을 모두 풀고 다시 실행해 주세요.')
    call_command('migrate',interactive=False,verbosity=0)
    if args.validate:
        call_command('check')
        print('SafeFactory · HTML + Vue + Django + Unreal Engine · OK',flush=True)
        return

    from waitress import create_server
    try:
        server=create_server(application,host='127.0.0.1',port=args.port,threads=6,
            channel_timeout=90,max_request_body_size=256*1024,expose_tracebacks=False,ident='SafeFactory')
    except OSError as e:
        raise SystemExit(f'포트 {args.port}에서 시작하지 못했습니다. 실행 중인 창을 확인해 주세요.') from e
    keys = [('GMS', settings.GMS_API_KEY), ('법제처', settings.LAW_OC),
            ('공공데이터포털', settings.DATA_GO_KR_SERVICE_KEY)]
    print('서버 키 설정  ' + '  ·  '.join(
        name + (' 설정됨' if value else ' 미설정') for name, value in keys), flush=True)
    print('슬기로운 현장생활',client_url,flush=True)
    if not args.no_browser:
        def open_title():
            for _ in range(100):
                if alive(url):
                    webbrowser.open(client_url)
                    return
                time.sleep(.1)
        threading.Thread(target=open_title,daemon=True).start()
    try:
        server.run()
    finally:
        settings.BRIDGE.close()
        server.close()

if __name__=='__main__':
    main()
