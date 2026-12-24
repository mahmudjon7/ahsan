from tempfile import TemporaryDirectory
from django.test import SimpleTestCase, RequestFactory, override_settings
from django.http import HttpResponse
from .limits import RequestLimits, reserve

class LimitsTests(SimpleTestCase):
    def test_expiration(self):
        with TemporaryDirectory() as d:
            path=d+'/test.db'
            self.assertEqual(reserve(path,'a',1,100),0)
            self.assertEqual(reserve(path,'a',1,101),59)
            self.assertEqual(reserve(path,'a',1,160),0)

    def test_workers_and_routes(self):
        with TemporaryDirectory() as d, override_settings(LIMIT_DB=d+'/test.db'):
            rf=RequestFactory()
            run=lambda req: RequestLimits(lambda r: HttpResponse())(req).status_code
            for i in range(10):
                self.assertEqual(run(rf.post('/panel/')),200)
            self.assertEqual(run(rf.post('/admin/login/')),429)
            self.assertEqual(run(rf.get('/panel/')),200)
            self.assertEqual(run(rf.post('/panel/',HTTP_X_AHSAN_IP='192.0.2.2')),200)
            for i in range(20):
                self.assertEqual(run(rf.post('/api/demo/')),200)
            self.assertEqual(run(rf.post('/api/demo/')),429)

