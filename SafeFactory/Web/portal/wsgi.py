import os
from django.core.wsgi import get_wsgi_application
from django.conf import settings
from whitenoise import WhiteNoise

os.environ.setdefault("DJANGO_SETTINGS_MODULE","portal.settings")

def headers(response_headers,path,url):
    response_headers['Cross-Origin-Resource-Policy']='same-origin'
    response_headers['X-Content-Type-Options']='nosniff'
    if url.startswith('/media/'):
        response_headers['Cache-Control']='private, no-cache'

# Only these two roots contain public files. Range requests are supported.
app=get_wsgi_application()
application=WhiteNoise(app,autorefresh=True,allow_all_origins=False,
                       add_headers_function=headers,max_age=0)
application.add_files(settings.WEB_ROOT)
application.add_files(settings.MEDIA_ROOT,prefix='media/')
