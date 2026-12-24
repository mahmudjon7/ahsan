import hashlib,hmac,json,time
from urllib.parse import urlencode
from django.test import TestCase,override_settings
from django.utils import timezone
from telegram_bot import reply,handle
from .team import role,issue,accept,revoke,BotInvite

@override_settings(TELEGRAM_OWNER_ID=101,TELEGRAM_BOT_TOKEN='test-token')
class BotTests(TestCase):
    url='https://example.org/menu/'
    def msg(self,i,text='/start',cb=''):
        return reply({'chat':{'type':'private','id':i},'from':{'id':i},'text':text},self.url,cb)
    def test_roles(self):
        self.assertNotIn('Admin panel',str(self.msg(999)))
        self.assertIn('Super admin paneli',str(self.msg(101)))
        response=self.msg(101,cb='invite')
        key=response['reply_markup']['inline_keyboard'][0][0]['copy_text']['text']
        self.assertNotEqual(BotInvite.objects.get().digest,key)
        self.assertIn('Katta admin',str(self.msg(102,response['text'])))
        self.assertIn('Adminlik berish',str(self.msg(102)))
        self.assertNotIn('Super admin paneli',str(self.msg(102)))
        self.msg(103,key)
        self.assertFalse(role(103))
        self.msg(103,issue(102)[0])
        self.assertEqual(role(103),'Kichik admin')
        self.assertNotIn('Adminlik berish',str(self.msg(103)))
        for callback in ('','sets'):
            menu=str(self.msg(103,cb=callback))
            self.assertIn('Menyuni ochish',menu)
            self.assertNotIn('Setlarni',menu)
            self.assertIn('Admin panelni ochish',menu)
        self.assertIn('ruxsat',self.msg(103,cb='invite')['text'])
        self.assertIn('ruxsat',self.msg(103,cb='remove:102')['text'])
        self.assertEqual(role(103),'Kichik admin')
        self.assertIsNone(handle({'callback_query':{'from':{'id':101},'message':{'chat':{'type':'group','id':101}},'data':'invite'}},self.url))
    def test_expiry_and_revocation(self):
        old=issue(101)[0]
        current=issue(101)[0]
        with self.assertRaises(ValueError):accept(102,old)
        BotInvite.objects.update(expires=timezone.now())
        with self.assertRaises(ValueError):accept(102,current)
        accept(102,issue(101)[0])
        key=issue(102)[0]
        revoke(101,102)
        with self.assertRaises(ValueError):accept(103,key)
        self.assertEqual(accept(104,issue(101)[0]),'Katta admin')
    def signed(self,uid,age=0):
        d={'auth_date':str(int(time.time())-age),'user':json.dumps({'id':uid}),'query_id':'test'}
        secret=hmac.digest(b'WebAppData',b'test-token','sha256')
        d['hash']=hmac.digest(secret,'\n'.join(k+'='+d[k] for k in sorted(d)).encode(),'sha256').hex()
        return urlencode(d)
    def test_panel(self):
        accept(102,issue(101)[0])
        accept(103,issue(102)[0])
        enter=lambda s:self.client.post('/panel/telegram/',{'initData':s}).status_code
        self.assertEqual(enter(self.signed(999)),403)
        self.assertEqual(enter(self.signed(103,400)),403)
        self.assertEqual(enter(self.signed(103)+'x'),403)
        self.assertEqual(enter(self.signed(103)),200)
        self.assertContains(self.client.get('/panel/taomlar/'),'Kichik admin')
        self.assertEqual(self.client.get('/admin/').status_code,302)
        self.assertEqual(self.client.get('/panel/taomlar/add/').status_code,200)
        revoke(102,103)
        self.assertEqual(self.client.get('/panel/taomlar/').status_code,302)

    def test_senior_removal(self):
        from .team import OWNER_NOTICE
        accept(102,issue(101)[0])
        accept(103,issue(102)[0])
        self.assertIn('Adminlarni boshqarish',str(self.msg(102)))
        self.assertNotIn('Adminlarni boshqarish',str(self.msg(103)))
        listing=str(self.msg(102,cb='team'))
        self.assertIn('ask:101',listing)
        self.assertIn('ask:103',listing)
        for action in ['ask:101','remove:101']:
            self.assertIn(OWNER_NOTICE,self.msg(102,cb=action)['text'])
        with self.assertRaisesMessage(ValueError,OWNER_NOTICE):
            revoke(102,101)
        self.assertEqual(role(101),'Super admin')
        self.assertIn('remove:103',str(self.msg(102,cb='ask:103')))
        self.assertEqual(role(103),'Kichik admin')
        self.msg(102,cb='remove:103')
        self.assertFalse(role(103))
        accept(104,issue(101)[0])
        revoke(101,102)
        self.msg(102,cb='remove:104')
        self.assertEqual(role(104),'Kichik admin')
