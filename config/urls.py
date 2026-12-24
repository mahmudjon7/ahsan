from django.contrib import admin
from django.urls import path
from shop import views
urlpatterns=[path('admin/',admin.site.urls),path('',views.home),path('menu/',views.home),path('api/menu/',views.menu),path('api/demo/',views.demo),path('api/demo/<int:pk>/cancel/',views.cancel_demo)]
from shop import panel,team
urlpatterns += [
    path('panel/telegram/',team.enter),
    path('panel/',panel.signin,name='panel'),
    path('panel/chiqish/',panel.signout),
    path('panel/<slug:section>/',panel.panel,name='panel-list'),
    path('panel/<slug:section>/add/',panel.panel,{'action':'add'}),
    path('panel/<slug:section>/<int:pk>/<slug:action>/',panel.panel),
]
from django.conf import settings
from django.conf.urls.static import static
urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
