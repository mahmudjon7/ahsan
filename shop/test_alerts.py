from unittest.mock import Mock
from django.test import TestCase, override_settings
from django.utils import timezone
from .alerts import deliver
from .models import BotTeam, Order, OrderAlert, Product


@override_settings(TELEGRAM_OWNER_ID=101,TELEGRAM_BOT_TOKEN='fake')
class AlertTests(TestCase):
    url='https://example.org/menu/'

    def setUp(self):
        self.team=BotTeam.objects.create(owner=101,senior=102,juniors=[103])
        p=Product.objects.first()
        data=dict(zone=0,customer='Sinov',phone='900000000',items=[dict(id=p.pk,qty=1)],
                  estimate=[p.effective_price]*2)
        response=self.client.post('/api/demo/',data,content_type='application/json')
        self.assertEqual(response.status_code,201)
        self.order=Order.objects.get(pk=response.json()['id'])

    def test_all_admins_once(self):
        api=Mock()
        deliver(api,self.url)
        deliver(api,self.url)
        self.assertCountEqual([call.args[1]['chat_id'] for call in api.call_args_list],[101,102,103])
        method,msg=api.call_args.args
        self.assertEqual(method,'sendMessage')
        self.assertIn('#'+str(self.order.pk),msg['text'])
        self.assertNotIn(self.order.phone,str(msg))
        self.assertEqual(msg['reply_markup']['inline_keyboard'][0][0]['web_app']['url'],
                         'https://example.org/panel/telegram/?orders=1')

    def test_cancelled(self):
        Order.objects.update(state='cancel')
        api=Mock()
        deliver(api,self.url)
        api.assert_not_called()

    def test_removed_and_retry(self):
        self.team.juniors=[]
        self.team.save()
        api=Mock(side_effect=[TimeoutError(),True])
        deliver(api,self.url)
        self.assertCountEqual([call.args[1]['chat_id'] for call in api.call_args_list],[101,102])
        self.assertEqual(OrderAlert.objects.count(),1)
        OrderAlert.objects.update(due=timezone.now())
        again=Mock()
        deliver(again,self.url)
        again.assert_called_once()
        self.assertFalse(OrderAlert.objects.exists())
