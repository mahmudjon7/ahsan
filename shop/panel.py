from .team import panel_role
from django import forms
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
from .models import Product, Branch, Zone, Order

from io import BytesIO
from uuid import uuid4
from PIL import Image, ImageOps
from django.core.files.base import ContentFile

class ProductForm(forms.ModelForm):
    upload=forms.FileField(label='Rasm yuklash',required=False,widget=forms.FileInput(attrs={'accept':'image/jpeg,image/png,image/webp'}))
    remove_image=forms.BooleanField(label='Yuklangan rasmni olib tashlash',required=False)

    def clean_upload(self):
        f=self.files.get('upload')
        if not f:
            return self.instance.upload
        if f.size>10*1024*1024:
            raise forms.ValidationError('Rasm hajmi 10 MB dan oshmasin.')
        try:
            with Image.open(f,formats=['JPEG','PNG','WEBP']) as im:
                if im.width*im.height>20000000 or getattr(im,'is_animated',False):
                    raise forms.ValidationError('20 megapikselgacha bo‘lgan harakatsiz rasm tanlang.')
                im.thumbnail((1600,1600))
                picture=ImageOps.exif_transpose(im).convert('RGBA')
                result=BytesIO()
                picture.save(result,format='WEBP',quality=90)
        except (OSError,ValueError,Image.DecompressionBombError,SyntaxError):
            raise forms.ValidationError('JPG, PNG yoki WebP rasm tanlang.')
        return ContentFile(result.getvalue(),name=uuid4().hex+'.webp')

    def clean(self):
        data=super().clean()
        if data.get('remove_image') and not self.files.get('upload'):
            data['upload']=False
        return data

    image=forms.TypedChoiceField(label='Tayyor rasm (yuklanmasa)',coerce=int,choices=enumerate(['Hot-dog','Lavash','Nonburger','Pitsa','Tandir lavash','KFC','Kartoshka fri','Longer','Donarli gamburger']))
    class Meta:
        model=Product
        fields=['name','category','ingredients','low','discount','upload','remove_image','image','photo','active']
        widgets={'ingredients':forms.Textarea(attrs={'rows':3,'placeholder':'Taom tarkibini yozing…'}),'category':forms.TextInput(attrs={'list':'categories'})}
        labels={'photo':'Boshqa rasm havolasi (ixtiyoriy, HTTPS)'}

class BranchForm(forms.ModelForm):
    class Meta:
        model=Branch
        fields=['name','address','link','position','active']

class ZoneForm(forms.ModelForm):
    class Meta:
        model=Zone
        fields=['name','low','high','active']

class OrderForm(forms.ModelForm):
    class Meta:
        model=Order
        fields=['state']

sections={
 'taomlar':(Product,ProductForm,'Taomlar','Taom'),
 'filiallar':(Branch,BranchForm,'Filiallar','Filial'),
 'hududlar':(Zone,ZoneForm,'Yetkazish hududlari','Hudud'),
 'buyurtmalar':(Order,OrderForm,'Sinov buyurtmalari','Buyurtma'),
}

@never_cache
def signin(request):
    error=''
    if request.user.is_staff or panel_role(request):
        return redirect('panel-list','taomlar')
    if request.method=='POST':
        user=authenticate(request,username=request.POST.get('username',''),password=request.POST.get('password',''))
        if user and user.is_staff and user.is_active:
            login(request,user)
            return redirect('panel-list','taomlar')
        error='Login yoki parol noto‘g‘ri yoki kirish huquqi yo‘q.'
    return render(request,'panel.html',{'signin':True,'error':error})

@require_POST
def signout(request):
    logout(request)
    return redirect('panel')

@never_cache
def panel(request,section,action='list',pk=None):
    tg_role=panel_role(request)
    if not request.user.is_staff and not tg_role:
        return redirect('panel')
    if section not in sections or action not in ('list','add','change','delete'):
        raise Http404
    model,formclass,title,label=sections[section]
    def allowed(op,m=model):
        if tg_role:
            return m in (Product,Branch,Zone,Order) and not (m==Order and op=='add')
        return request.user.has_perm('shop.'+op+'_'+m._meta.model_name)
    if not allowed('view') or (action!='list' and not allowed(action)) or (model==Order and action=='add'):
        raise PermissionDenied
    obj=get_object_or_404(model,pk=pk) if pk else None
    if (action in ('change','delete')) != bool(obj):
        raise Http404
    form=None
    if action in ('change','add'):
        form=formclass(request.POST if request.method=='POST' else None,request.FILES if request.method=='POST' else None,instance=obj)
        if request.method=='POST' and form.is_valid():
            form.save()
            messages.success(request,label+' saqlandi.')
            return redirect('panel-list',section)
    if action=='delete' and request.method=='POST' and request.POST.get('confirm')=='yes':
        obj.delete()
        messages.success(request,label+' o‘chirildi.')
        return redirect('panel-list',section)
    q=request.GET.get('q','').strip()[:100]
    rows=model.objects.order_by('-pk')
    if q:
        if model==Order:
            rows=rows.filter(Q(items__icontains=q)|Q(destination__icontains=q))
        else:
            rows=rows.filter(name__icontains=q)
    for row in rows:
        if model==Product:
            row.x=row.image%3*50
            row.y=row.image//3*50
        if model!=Branch:
            row.amount=f'{row.low:,}'.replace(',',' ')
            if model==Product and row.discount:
                row.amount=f'{row.effective_price:,}'.replace(',',' ')+f' (−{row.discount}%)'
            elif model in (Zone,Order) and row.high!=row.low:
                row.amount+=' – '+f'{row.high:,}'.replace(',',' ')
    return render(request,'panel.html',dict(tg_role=tg_role,section=section,title=title,label=label,rows=rows,
        tabs=[(key,v[2],v[0].objects.count()) for key,v in sections.items() if allowed('view',v[0])],
        q=q,action=action,obj=obj,form=form,can_add=allowed('add') and model!=Order,
        can_change=allowed('change'),can_delete=allowed('delete'),
        categories=Product.objects.values_list('category',flat=True).distinct() if model==Product else []))

