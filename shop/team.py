import secrets, hashlib, hmac, json, time
from datetime import timedelta
from urllib.parse import parse_qsl
from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.http import JsonResponse
from .models import BotTeam, BotInvite

def team(lock=False):
    owner=settings.TELEGRAM_OWNER_ID
    if owner<=0:
        raise ValueError('Super admin ID sozlanmagan.')
    if lock:
        BotTeam.objects.get_or_create(owner=owner)
        BotTeam.objects.filter(owner=owner).update(revision=F('revision')+1)
    return BotTeam.objects.filter(owner=owner).first() or BotTeam(owner=owner)

def role(uid,t=None):
    if type(uid)!=int or uid<=0 or settings.TELEGRAM_OWNER_ID<=0:
        return ''
    if uid==settings.TELEGRAM_OWNER_ID:
        return 'Super admin'
    t=t or team()
    if uid==t.senior:
        return 'Katta admin'
    return 'Kichik admin' if uid in t.juniors else ''

def manager(uid,t=None):
    return role(uid,t) in ('Super admin','Katta admin')

def digest(code):
    return hashlib.sha256(code.encode()).hexdigest()

@transaction.atomic
def issue(uid):
    t=team(True)
    if not manager(uid,t):
        raise ValueError('Ruxsat yo‘q.')
    senior=t.senior is None
    t.botinvite_set.filter(issuer=uid).delete()
    code='AHS-'+secrets.token_urlsafe(24)
    BotInvite.objects.create(team=t,issuer=uid,digest=digest(code),senior=senior,
        expires=timezone.now()+timedelta(minutes=15))
    return code,senior

@transaction.atomic
def accept(uid,code):
    t=team(True)
    if role(uid,t):
        raise ValueError('Siz allaqachon adminsiz.')
    invitation=t.botinvite_set.filter(digest=digest(code),expires__gt=timezone.now()).first()
    if not invitation or not manager(invitation.issuer,t):
        raise ValueError('Kalit noto‘g‘ri, ishlatilgan yoki muddati tugagan.')
    if invitation.senior:
        if t.senior or invitation.issuer!=t.owner:
            raise ValueError('Katta admin tayinlangan.')
        t.senior=uid
    else:
        t.juniors.append(uid)
    invitation.delete()
    t.save()
    return role(uid,t)

OWNER_NOTICE='Bu dasturchining akkaunti. Dasturda nosozlik yuz bersa, uni tekshirish uchun bu akkaunt zarur. Super adminni olib tashlab bo‘lmaydi.'

def check_removal(uid,target,t):
    if not manager(uid,t):
        raise ValueError('Bu amal uchun ruxsat yo‘q.')
    if target==t.owner:
        raise ValueError(OWNER_NOTICE)
    if not role(target,t) or (uid!=t.owner and target not in t.juniors):
        raise ValueError('Ruxsat yo‘q yoki admin topilmadi.')

@transaction.atomic
def revoke(uid,target):
    t=team(True)
    check_removal(uid,target,t)
    if target==t.senior:
        t.senior=None
    else:
        t.juniors.remove(target)
    t.botinvite_set.filter(issuer=target).delete()
    t.save()

def verify(raw):
    token=settings.TELEGRAM_BOT_TOKEN
    if not token or not raw or len(raw)>16000:
        return None
    try:
        pairs=parse_qsl(raw,strict_parsing=True,keep_blank_values=True,max_num_fields=35)
        values=dict(pairs)
        if len(pairs)!=len(values):
            return None
        supplied=values.pop('hash')
        check='\n'.join(f'{k}={v}' for k,v in sorted(values.items()))
        secret=hmac.digest(b'WebAppData',token.encode(),'sha256')
        expected=hmac.digest(secret,check.encode(),'sha256').hex()
        if not hmac.compare_digest(expected,supplied) or not -30<=time.time()-int(values['auth_date'])<=300:
            return None
        uid=json.loads(values['user'])['id']
        return uid if role(uid) else None
    except (ValueError,KeyError,TypeError):
        return None

@never_cache
def enter(request):
    if request.method=='GET':
        return render(request,'telegram.html')
    uid=verify(request.POST.get('initData'))
    if not uid:
        return JsonResponse({'ok':False},status=403)
    request.session.flush()
    request.session['tg_admin']=uid
    request.session['tg_owner']=settings.TELEGRAM_OWNER_ID
    request.session.set_expiry(3600)
    return JsonResponse({'ok':True})

def panel_role(request):
    if request.session.get('tg_owner')==settings.TELEGRAM_OWNER_ID:
        return role(request.session.get('tg_admin'))
    return ''
