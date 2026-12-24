from datetime import timedelta
from urllib.error import HTTPError
from urllib.parse import urlsplit
import time

from django.conf import settings
from django.db import close_old_connections
from django.utils import timezone

from .models import OrderAlert
from .team import role, team


def enqueue(order):
    if not settings.TELEGRAM_BOT_TOKEN or settings.TELEGRAM_OWNER_ID <= 0:
        return
    admins = team()
    recipients = {admins.owner, admins.senior, *admins.juniors}
    OrderAlert.objects.bulk_create([
        OrderAlert(order=order, recipient=uid, due=timezone.now())
        for uid in recipients if role(uid, admins)
    ])


def deliver(api, url):
    panel = urlsplit(url)._replace(path='/panel/telegram/', query='orders=1', fragment='').geturl()
    for alert in OrderAlert.objects.filter(due__lte=timezone.now()).order_by('due','pk')[:30]:
        claimed = OrderAlert.objects.filter(pk=alert.pk, due=alert.due).update(
            due=timezone.now()+timedelta(minutes=2))
        if not claimed:
            continue
        if not role(alert.recipient) or not OrderAlert.objects.filter(pk=alert.pk, order__state='new').exists():
            alert.delete()
            continue
        try:
            api('sendMessage', {
                'chat_id': alert.recipient,
                'text': f'🔔 Yangi buyurtma keldi! #{alert.order_id}\nAdmin panelni tekshiring.\n\nSinov buyurtmasi',
                'reply_markup': {'inline_keyboard': [[{
                    'text':'📋 Buyurtmalarni ochish', 'web_app':{'url':panel}
                }]]}
            })
        except (OSError, ValueError, KeyError) as exc:
            permanent = isinstance(exc, HTTPError) and exc.code in (400,403)
            if permanent or alert.attempts >= 6:
                print('Telegram notification unavailable for order', alert.order_id, flush=True)
                alert.delete()
            else:
                delay = 60 if isinstance(exc, HTTPError) and exc.code==429 else 5*2**alert.attempts
                OrderAlert.objects.filter(pk=alert.pk).update(
                    attempts=alert.attempts+1,due=timezone.now()+timedelta(seconds=delay))
        else:
            alert.delete()


def worker(api, url):
    print('Order alerts started', flush=True)
    while True:
        try:
            close_old_connections()
            deliver(api, url)
        except Exception as exc:
            print('Alert queue:',type(exc).__name__,flush=True)
        time.sleep(2)
