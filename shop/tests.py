from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from .models import Branch, Order, Product, Zone

class SiteTests(TestCase):
    def test_menu(self):
        for url in ['/','/menu/','/?menu=1']:
            self.assertContains(self.client.get(url),'app.js')
        self.assertEqual(len(self.client.get('/api/menu/').json()['products']),13)

    def test_admin(self):
        path='/admin/shop/branch/'
        self.assertEqual(self.client.get(path).status_code,302)
        self.client.force_login(get_user_model().objects.create_superuser('testadmin'))
        data=dict(name='Test',address='Test',link='https://maps.google.com/?q=Test',position='top',active='on',_save='1')
        self.assertEqual(self.client.post(path+'add/',data).status_code,302)
        obj=Branch.objects.get()
        branches=lambda:self.client.get('/api/menu/').json()['branches']
        self.assertEqual(branches()[0]['link'],data['link'])
        edit=path+str(obj.pk)+'/change/'
        self.client.post(edit,{**data,'position':'bottom','link':''})
        self.assertEqual(branches()[0]['link'],'')
        self.assertEqual(branches()[0]['position'],'bottom')
        obj.active=False
        obj.save()
        self.assertEqual(branches(),[])

    def test_checkout(self):
        payload={'customer':'Sinov','phone':'90 000 00 00','items':[{'id':Product.objects.get(name='Hot-dog').pk,'qty':2}],'zone':Zone.objects.get(name='Chilon').pk,'estimate':[34000,39000]}
        post=lambda:self.client.post('/api/demo/',payload,content_type='application/json')
        self.assertEqual(post().status_code,201)
        self.assertEqual(Order.objects.get().high,39000)
        payload.update(zone=0)
        self.assertEqual(post().status_code,409)
        payload['items'][0]['qty']=-1
        self.assertEqual(post().status_code,400)
        self.assertEqual(Order.objects.count(),1)

    def test_csrf(self):
        self.assertEqual(Client(enforce_csrf_checks=True).post('/api/demo/').status_code,403)
