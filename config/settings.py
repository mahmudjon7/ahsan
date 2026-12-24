import os, secrets
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
DEBUG=os.getenv('DEBUG','1')=='1'
SECRET_KEY=os.getenv('DJANGO_SECRET_KEY') or (secrets.token_urlsafe(52) if DEBUG else os.environ['DJANGO_SECRET_KEY'])
ALLOWED_HOSTS=os.getenv('HOSTS','localhost,127.0.0.1').split(',')
INSTALLED_APPS=['django.contrib.'+x for x in ['admin','auth','contenttypes','sessions','messages','staticfiles']]+['shop']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='config.urls'
TEMPLATES=[dict(BACKEND='django.template.backends.django.DjangoTemplates',DIRS=[BASE_DIR/'templates'],APP_DIRS=True,OPTIONS={'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']})]
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
AUTH_PASSWORD_VALIDATORS=[{'NAME':'django.contrib.auth.password_validation.'+x} for x in ['UserAttributeSimilarityValidator','MinimumLengthValidator','CommonPasswordValidator','NumericPasswordValidator']]
LANGUAGE_CODE='uz'
TIME_ZONE='Asia/Tashkent'
STATIC_URL='/static/'
STATICFILES_DIRS=[BASE_DIR/'assets']
STATIC_ROOT=BASE_DIR/'staticfiles'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
SESSION_COOKIE_SECURE=CSRF_COOKIE_SECURE=not DEBUG
DATA_UPLOAD_MAX_MEMORY_SIZE=65536
MEDIA_URL='/media/'
MEDIA_ROOT=BASE_DIR/'media'

_owner_file=BASE_DIR/'owner.local'
TELEGRAM_OWNER_ID=int(os.getenv('TELEGRAM_OWNER_ID') or (_owner_file.read_text().strip() if _owner_file.exists() else '0'))
TELEGRAM_BOT_TOKEN=os.getenv('TELEGRAM_BOT_TOKEN','')

if os.getenv("CONTAINER_MODE") == "1":
    DATABASES["default"].update(NAME="/db/db.sqlite3", OPTIONS={"timeout": 20})
    LIMIT_DB = "/tmp/ahsan-limits.sqlite3"
    MIDDLEWARE.insert(1,"shop.limits.RequestLimits")
    STATIC_ROOT = Path("/static")
    MEDIA_ROOT = Path("/media")
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = os.getenv("HTTPS_ONLY", "1") == "1"
