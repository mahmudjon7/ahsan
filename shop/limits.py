"""Single-host limits shared by all Gunicorn workers, reset on container recreation."""
import hashlib
import sqlite3
import time
from contextlib import closing
from django.conf import settings
from django.http import JsonResponse

def reserve(path, key, limit, now):
    with closing(sqlite3.connect(path, timeout=3)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS hits (id TEXT PRIMARY KEY, expires INTEGER, n INTEGER)")
        db.execute("DELETE FROM hits WHERE expires<=?", (now,))
        db.execute("""INSERT INTO hits VALUES (?, ?, 1)
                      ON CONFLICT(id) DO UPDATE SET n=n+1 WHERE n<=?""", (key,now+60,limit))
        expires,n=db.execute("SELECT expires,n FROM hits WHERE id=?", (key,)).fetchone()
        return expires-now if n>limit else 0

class RequestLimits:
    def __init__(self, get_response):
        self.get_response=get_response

    def __call__(self, request):
        path=request.path_info
        if request.method=='POST' and path in ('/panel/','/admin/login/','/panel/telegram/','/api/demo/'):
            group,limit=('orders',20) if path=='/api/demo/' else ('telegram',60) if path=='/panel/telegram/' else ('login',10)
            ip=request.headers.get('X-Ahsan-IP') or request.META.get('REMOTE_ADDR','')
            key=hashlib.sha256((group+':'+ip).encode()).hexdigest()
            wait=reserve(settings.LIMIT_DB,key,limit,int(time.time()))
            if wait:
                message='Urinishlar juda ko‘p. %s soniyadan keyin qayta urinib ko‘ring.' % wait
                response=JsonResponse({'error':message},status=429,json_dumps_params={'ensure_ascii':False})
                response['Retry-After']=str(wait)
                return response
        return self.get_response(request)

