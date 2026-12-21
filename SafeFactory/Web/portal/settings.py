"""Local submission. Server data and credentials are kept outside both web roots."""
import os
import sys
from pathlib import Path
from django.core.management.utils import get_random_secret_key
from dotenv import dotenv_values

BASE_DIR = Path(__file__).resolve().parents[1]
RUNTIME = Path(os.getenv("SF_DATA_HOME", BASE_DIR / "runtime")).resolve()
RUNTIME.mkdir(exist_ok=True, parents=True)
if not os.getenv("DJANGO_SECRET_KEY"):
    target = RUNTIME / "session-secret"
    try:
        with target.open('x', encoding='utf8') as file:
            file.write(get_random_secret_key())
        target.chmod(0o600)
    except FileExistsError:
        pass
    SECRET_KEY = target.read_text('utf8').strip()
else:
    SECRET_KEY = os.environ['DJANGO_SECRET_KEY']
DEBUG = False
ALLOWED_HOSTS = ["127.0.0.1","localhost","[::1]"]
INSTALLED_APPS = ["django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions","academy"]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
ROOT_URLCONF = 'portal.urls'
WSGI_APPLICATION = 'portal.wsgi.application'
DATABASES = {'default':{'ENGINE':'django.db.backends.sqlite3','NAME':RUNTIME/'learning.sqlite3',
                        'OPTIONS':{'timeout':12,'transaction_mode':'IMMEDIATE'}}}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LANGUAGE_CODE='ko-kr'
TIME_ZONE='Asia/Seoul'
USE_TZ=True
SESSION_COOKIE_AGE=365*24*60*60
SESSION_COOKIE_SAMESITE='Strict'
SESSION_COOKIE_NAME='sf_learning'
CSRF_COOKIE_NAME='sf_csrf'
CSRF_COOKIE_SAMESITE='Strict'
CSRF_FAILURE_VIEW='academy.views.reject'
DATA_UPLOAD_MAX_MEMORY_SIZE=128*1024
MEDIA_ROOT=BASE_DIR/'media'
WEB_ROOT=Path(os.getenv('SF_WEB_ROOT', BASE_DIR/'client'/'dist')).resolve()
if os.getenv('SF_GAME_PORT'):
    SESSION_COOKIE_NAME='sf_game_'+os.environ['SF_GAME_PORT']
    CSRF_COOKIE_NAME='sf_token_'+os.environ['SF_GAME_PORT']
STATIC_URL='/static/'
# A development machine can refer to the old project's env file without
# putting its contents into this repository, a child process or a bundle.
PUBLIC_DATA_OFFLINE = os.getenv('SF_OFFLINE')=='1' or 'test' in sys.argv

def local_envs(*references):
    if PUBLIC_DATA_OFFLINE:
        return
    places=[BASE_DIR/'.env.local',BASE_DIR/'.env']
    for name in references:
        try:
            places.append(Path((RUNTIME/name).read_text('utf-8-sig').strip()))
        except (ValueError,OSError):
            pass
    for loc in places:
        try:
            if loc.is_file():
                yield dotenv_values(loc,interpolate=False,encoding='utf-8-sig')
        except (ValueError,OSError):
            continue

def provider():
    if PUBLIC_DATA_OFFLINE:
        return '', ''
    for env in local_envs('env-location.txt'):
        if env.get('OPENAI_API_KEY'):
            return env['OPENAI_API_KEY'],env.get('OPENAI_REVIEW_MODEL') or 'gpt-4o-mini'
    return '', 'gpt-4o-mini'

_LOCAL_KEY,_LOCAL_MODEL=provider()
# A generic key used by other applications is never selected implicitly.
OPENAI_API_KEY=_LOCAL_KEY
if _LOCAL_MODEL and os.getenv('SF_USE_PROVIDER')=='1':
    OPENAI_API_KEY=os.getenv('OPENAI_API_KEY') or _LOCAL_KEY
OPENAI_REVIEW_MODEL=os.getenv('OPENAI_REVIEW_MODEL') or _LOCAL_MODEL

def public_data_keys():
    # A public-data-only reference must never opt the user into AI review.
    law=kosha=''
    for env in local_envs('public-data-env.txt','env-location.txt'):
        law=law or (env.get('LAW_OC') or '').strip()
        kosha=kosha or (env.get('DATA_GO_KR_SERVICE_KEY') or '').strip()
        if law and kosha:
            break
    return law,kosha

LAW_OC,DATA_GO_KR_SERVICE_KEY=public_data_keys()
