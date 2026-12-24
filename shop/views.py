import json, re
from .alerts import enqueue
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
from django.db import transaction
from .models import Branch,Product,Zone,Order

@ensure_csrf_cookie
def home(request):
    return render(request,'index.html')

def menu(request):
    payload={key:list(model.objects.filter(active=True).order_by('id').values())
                         for key,model in [('zones',Zone),('branches',Branch)]}
    payload['products']=[dict(id=p.pk,name=p.name,category=p.category,image=p.image,photo=p.upload.url if p.upload else p.photo,
        ingredients=p.ingredients,original=p.low,discount=p.discount or 0,low=p.effective_price,high=p.effective_price)
        for p in Product.objects.filter(active=True).order_by('id')]
    payload['pending']=list(Order.objects.filter(pk__in=request.session.get('demo_ids',[]),state='new').order_by('-pk').values_list('pk',flat=True))
    response=JsonResponse(payload)
    response['Cache-Control']='private, no-store'
    return response

@require_POST
@transaction.atomic
def demo(request):
    try:
        data=json.loads(request.body)
        if not isinstance(data,dict):
            raise ValueError
        customer=data.get('customer','')
        phone=data.get('phone','')
        if not isinstance(customer,str) or not 2<=len(customer.strip())<=80 or not any(c.isalpha() for c in customer):
            return JsonResponse({'error':'Ismingizni kiriting.'},status=400)
        if not isinstance(phone,str) or len(phone)>30 or not re.fullmatch(r'(?:(?:\+?998))?[0-9]{9}',re.sub(r'[\s()-]','',phone)):
            return JsonResponse({'error':'Telefon raqamingizni tekshiring. Masalan, +998 90 123 45 67.'},status=400)
        phone='+998'+re.sub(r'[^0-9]','',phone)[-9:]
        rows=data['items']
        zone=data['zone']
        if type(zone)!=int or not 0<=zone<2**63 or not isinstance(rows,list) or not 1<=len(rows)<=100:
            raise ValueError
        dest='Olib ketish'
        low=high=0
        if zone:
            z=Zone.objects.get(active=True,pk=zone)
            low,high,dest=z.low,z.high,z.name
        lines=[]
        seen=set()
        for row in rows:
            i,n=row['id'],row['qty']
            if type(i)!=int or not 0<i<2**63 or i in seen or type(n)!=int or not 1<=n<=99:
                raise ValueError
            seen.add(i)
            p=Product.objects.get(active=True,pk=i)
            low+=p.effective_price*n
            high+=p.effective_price*n
            lines.append(f'{p.name} × {n} ({p.effective_price*n} so‘m)')
        if [low,high]!=data['estimate']:
            return JsonResponse({'error':'Narx yangilandi. Sahifani yangilang.'},status=409)
    except (TypeError,ValueError,KeyError,Product.DoesNotExist,Zone.DoesNotExist):
        return JsonResponse({'error':'Savatni tekshiring yoki sahifani yangilang.'},status=400)
    order=Order.objects.create(customer=customer.strip(),phone=phone,items='\n'.join(lines),low=low,high=high,destination=dest)
    enqueue(order)
    request.session['demo_ids']=[order.pk]+request.session.get('demo_ids',[])[:49]
    return JsonResponse({'id':order.pk,'low':low,'high':high},status=201)

@require_POST
def cancel_demo(request,pk):
    if pk not in request.session.get('demo_ids',[]):
        return JsonResponse({'error':'Topilmadi'},status=404)
    if not Order.objects.filter(pk=pk,state='new').update(state='cancel'):
        return JsonResponse({'error':'Holat o‘zgargan'},status=409)
    return JsonResponse({'state':'cancel'})
