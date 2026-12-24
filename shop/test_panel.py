from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Product,Branch,Zone,Order

class PanelTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_superuser('owner')
        self.client.force_login(self.user)

    def test_crud(self):
        for key,model,data in [
            ('taomlar',Product,dict(category='Burgerlar',image=1,low=10,high=20)),
            ('filiallar',Branch,dict(position='bottom',address='Manzil')),
            ('hududlar',Zone,dict(low=0,high=0))]:
            path='/panel/'+key+'/'
            data.update(name='Test',active='on')
            self.assertEqual(self.client.post(path+'add/',data).status_code,302)
            obj=model.objects.get(name='Test')
            self.assertContains(self.client.get(path),'Test')
            url=path+str(obj.pk)+'/'
            self.client.post(url+'change/',{**data,'name':'New'})
            obj.refresh_from_db()
            self.assertEqual(obj.name,'New')
            self.assertContains(self.client.get(url+'delete/'),'New')
            self.client.post(url+'delete/',{'confirm':'yes'})
            self.assertFalse(model.objects.filter(pk=obj.pk).exists())

    def test_permissions(self):
        self.client.logout()
        self.assertEqual(self.client.get('/panel/taomlar/').status_code,302)
        self.client.force_login(get_user_model().objects.create_user('staff',is_staff=True))
        self.assertEqual(self.client.get('/panel/taomlar/add/').status_code,403)

    def test_delivery_range(self):
        Order.objects.create(low=44000,high=49000,items='Burger',destination='Jevachi')
        self.assertContains(self.client.get('/panel/buyurtmalar/'),'44 000 – 49 000')

    def test_order_contents_visible(self):
        Order.objects.create(low=58000,high=58000,items='Lavash × 1 (28000 so‘m)\nBurger × 1 (30000 so‘m)',destination='Test')
        page=self.client.get('/panel/buyurtmalar/')
        self.assertContains(page,'Yangi buyurtma')
        self.assertContains(page,'<li>Lavash × 1 (28000 so‘m)</li>')
        self.assertContains(page,'<li>Burger × 1 (30000 so‘m)</li>')
        self.assertNotContains(page,'<details>')

    def test_orders(self):
        o=Order.objects.create(low=10,high=15,items='Test',destination='Test')
        self.client.post(f'/panel/buyurtmalar/{o.pk}/change/',{'state':'done'})
        o.refresh_from_db()
        self.assertEqual(o.state,'done')

    def test_discount(self):
        path='/panel/taomlar/add/'
        self.assertNotContains(self.client.get(path),'name="high"')
        data=dict(name='Test burger',category='Burgerlar',low=40000,image=8,active='on',discount=101)
        self.assertEqual(self.client.post(path,data).status_code,200)
        self.assertFalse(Product.objects.filter(name='Test burger').exists())
        data['discount']=15
        self.assertEqual(self.client.post(path,data).status_code,302)
        p=Product.objects.get(name='Test burger')
        self.assertEqual(p.effective_price,34000)
        self.assertEqual(self.client.get('/api/menu/').json()['products'][-1]['high'],34000)
        payload={'customer':'Sinov','phone':'90 000 00 00','items':[{'id':p.pk,'qty':2}],'zone':0,'estimate':[68000,68000]}
        self.assertEqual(self.client.post('/api/demo/',payload,content_type='application/json').status_code,201)
        data['discount']=''
        self.client.post(f'/panel/taomlar/{p.pk}/change/',data)
        p.refresh_from_db()
        self.assertEqual(p.effective_price,40000)

    def test_upload(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.conf import settings
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as root,self.settings(MEDIA_ROOT=root):
            path='/panel/taomlar/add/'
            data=dict(name='Upload',category='Burgerlar',low=12000,image=2,active='on')
            self.assertContains(self.client.get(path),'Rasm tanlash')
            self.assertFalse(self.client.get(path).context['form'].is_bound)
            data['upload']=SimpleUploadedFile('bad.png',b'wrong')
            self.assertEqual(self.client.post(path,data).status_code,200)
            self.assertFalse(Product.objects.filter(name='Upload').exists())
            for j in range(2):
                data['upload']=SimpleUploadedFile('test.png',(settings.BASE_DIR/'assets/doner.png').read_bytes(),content_type='image/png')
                self.assertEqual(self.client.post(path,data).status_code,302)
                product=Product.objects.get(name='Upload')
                path=f'/panel/taomlar/{product.pk}/change/'
                self.assertTrue(product.upload.url.endswith('.webp'))
                self.assertEqual(self.client.get('/api/menu/').json()['products'][-1]['photo'],product.upload.url)
                if j:self.assertNotEqual(old,product.upload.name)
                old=product.upload.name
            del data['upload']
            self.client.post(path,data)
            product.refresh_from_db()
            self.assertEqual(old,product.upload.name)
            self.client.post(path,{**data,'remove_image':'on'})
            product.refresh_from_db()
            self.assertFalse(product.upload)


    def test_customer(self):
        p=Product.objects.first()
        payload=dict(zone=0,items=[dict(id=p.id,qty=1)],estimate=[p.low,p.low])
        post=lambda:self.client.post('/api/demo/',payload,content_type='application/json')
        self.assertEqual(post().status_code,400)
        payload.update(customer='Sinov',phone='123')
        self.assertEqual(post().status_code,400)
        payload.update(phone='+998 90 000 00 00')
        self.assertEqual(post().status_code,201)
        self.assertEqual(Order.objects.get().phone,'+998900000000')
        self.assertContains(self.client.get('/panel/buyurtmalar/'),'+998900000000')
        self.assertNotContains(self.client.get('/api/menu/'),'+998900000000')

    def test_cancellation(self):
        from django.test import Client
        p=Product.objects.first()
        data=dict(customer='Test',phone='900000000',zone=0,items=[dict(id=p.pk,qty=1)],estimate=[p.low,p.low])
        create=lambda:self.client.post('/api/demo/',data,content_type='application/json').json()['id']
        pk=create()
        url=f'/api/demo/{pk}/cancel/'
        self.assertEqual(Client().post(url).status_code,404)
        self.assertEqual(self.client.post(url).status_code,200)
        self.assertEqual(Order.objects.get(pk=pk).state,'cancel')
        self.assertEqual(self.client.get('/api/menu/').json()['pending'],[])
        pk=create()
        Order.objects.filter(pk=pk).update(state='cook')
        self.assertEqual(self.client.post(f'/api/demo/{pk}/cancel/').status_code,409)

    def test_ingredients(self):
        p=Product.objects.first()
        path=f'/panel/taomlar/{p.pk}/change/'
        self.assertContains(self.client.get(path),'Tarkibi (ixtiyoriy)')
        for value in ['Pomidor, piyoz, sous','']:
            data=dict(name=p.name,category=p.category,image=p.image,low=p.low,active='on',ingredients=value)
            self.assertEqual(self.client.post(path,data).status_code,302)
            self.assertEqual(self.client.get('/api/menu/').json()['products'][0]['ingredients'],value)
