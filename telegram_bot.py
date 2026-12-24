"""Private-chat Telegram bot. Never trust a forwarded message's original author."""
import json, re
import os
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

def reply(message,url,callback=''):
    from shop.team import role,manager,issue,accept,revoke,team,check_removal
    from shop.models import Product
    chat=message.get('chat',{})
    sender=message.get('from',{})
    uid=sender.get('id')
    if chat.get('type')!='private' or not uid or sender.get('is_bot') or uid!=chat.get('id'):
        return None
    raw=(message.get('text') or '').strip()
    command=raw.split(' ',1)[0].split('@')[0]
    key=re.search(r'(?m)^AHS-[A-Za-z0-9_-]{32}$',raw)
    title=role(uid)
    text='AHSAN FAST FOOD 🍔\nBu haqiqiy ta’m!\nDemo rejimi. Restoranga buyurtma yuborilmaydi.'
    extra=[]
    try:
        if callback=='invite' and manager(uid):
            code,senior=issue(uid)
            level='katta admin' if senior else 'kichik admin'
            text=f'Bir martalik kalit · {level}\n\n{code}\n\n15 daqiqa amal qiladi. Ishonchli odamga faqat kalitni yuboring. U kalitni botga shaxsiy chatda yuborsin. Yangi kalit avvalgisini bekor qiladi.'
            extra=[[{'text':'Kalitni nusxalash','copy_text':{'text':code}}]]
        elif callback=='sets' and title:
            items=Product.objects.filter(active=True).order_by('name')
            lines=[f'• {p.name} — {p.effective_price:,} so‘m'.replace(',',' ') for p in items
                   if p.category.strip().casefold() in ('kombo','combo','set','setlar','kombolar') or 'set' in p.name.casefold().split()]
            text='🍱 Setlar va kombolar\n'+('\n'.join(lines)[:3500] or 'Hozircha faol set yo‘q.')
        elif callback=='team' and manager(uid):
            t=team()
            ids=[i for i in [t.owner,t.senior,*t.juniors] if i and i!=uid]
            text='Adminlar · '+str(len(ids))+'\nHuquqini olib tashlash uchun adminni tanlang.'
            extra=[[{'text':role(i,t)+' · '+str(i)+' · Olib tashlash','callback_data':'ask:'+str(i)}] for i in ids]
            extra.append([{'text':'Kalitimni bekor qilish','callback_data':'invalidate'}])
        elif callback=='invalidate' and manager(uid):
            from shop.models import BotInvite
            BotInvite.objects.filter(team_id=team().owner,issuer=uid).delete()
            text='Ishlatilmagan kalitingiz bekor qilindi.'
        elif callback.startswith(('ask:','remove:')) and manager(uid):
            target=int(callback.split(':')[1])
            check_removal(uid,target,team())
            if callback.startswith('ask:'):
                text=f'{target} foydalanuvchidan admin huquqi olib tashlansinmi?'
                extra=[[{'text':'Ha, olib tashlash','callback_data':f'remove:{target}'},{'text':'Yo‘q','callback_data':'team'}]]
            else:
                revoke(uid,target)
                text='Admin huquqi olib tashlandi.'
        elif callback:
            text='Bu amal uchun ruxsat yo‘q.'
        elif key or raw.startswith('AHS-') or command=='/key':
            title=accept(uid,key.group() if key else raw.split(' ',1)[-1].strip())
            text='Admin huquqi berildi.'
        elif command=='/id':
            text=f'Telegram ID · {uid}'
        elif command not in ('/start','/menu'):
            return None
    except ValueError as e:
        text=str(e)
    rows=[[{'text':'🍔 Menyuni ochish','web_app':{'url':url}}]]
    if title:
        text+='\n\n'+title
        rows.extend([[{'text':'⚙️ Admin panelni ochish','web_app':{'url':urlsplit(url)._replace(path='/panel/telegram/',query='',fragment='').geturl()}}],
                     [{'text':'🍱 Setlarni ko‘rish','callback_data':'sets'}]])
        if manager(uid):
            rows.append([{'text':'🔑 Adminlik berish','callback_data':'invite'}])
            if callback=='invite':
                extra.append([{'text':'Kalitni bekor qilish','callback_data':'invalidate'}])
        if title=='Katta admin':
            rows.append([{'text':'👥 Adminlarni boshqarish','callback_data':'team'}])
        if title=='Super admin':
            rows.append([{'text':'👑 Super admin paneli','callback_data':'team'}])
    return {'chat_id':uid,'text':text,'reply_markup':{'inline_keyboard':extra+rows}}

def handle(update,url):
    query=update.get('callback_query')
    if query:
        msg=dict(query.get('message') or {})
        msg['from']=query.get('from',{})
        return reply(msg,url,query.get('data') or 'invalid')
    return reply(update.get('message',{}),url)

def run():
    import django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
    django.setup()
    from django.conf import settings
    from django.db import close_old_connections
    token=settings.TELEGRAM_BOT_TOKEN
    url=os.getenv('MINI_APP_URL','')
    if not token or settings.TELEGRAM_OWNER_ID<=0 or urlsplit(url).scheme!='https' or not urlsplit(url).hostname or urlsplit(url).path!='/menu/':
        raise SystemExit('TELEGRAM_OWNER_ID, TELEGRAM_BOT_TOKEN va MINI_APP_URL (https://domen/menu/) kerak.')
    def api(method,params):
        req=Request('https://api.telegram.org/bot'+token+'/'+method,
                    data=json.dumps(params).encode(),headers={'Content-Type':'application/json'})
        with urlopen(req,timeout=40) as response:
            return json.load(response)['result']
    offset=0
    while True:
        try:
            updates=api('getUpdates',dict(offset=offset,timeout=25,allowed_updates=['message','callback_query']))
            for update in updates:
                close_old_connections()
                offset=update['update_id']+1
                if 'callback_query' in update:
                    try:
                        api('answerCallbackQuery',{'callback_query_id':update['callback_query']['id']})
                    except OSError:
                        pass
                result=handle(update,url)
                if result:
                    api('sendMessage',result)
        except (OSError,ValueError,KeyError):
            print('Bot ulanishini, tokenni va webhook holatini tekshiring.')
            time.sleep(10)

if __name__=='__main__':
    run()
