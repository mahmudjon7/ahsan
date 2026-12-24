from django.db import models as m
from django.core.validators import URLValidator, MaxValueValidator
from django.core.exceptions import ValidationError

class Named(m.Model):
    name=m.CharField('Nomi',max_length=120)
    active=m.BooleanField('Faol',default=True)
    def __str__(self): return self.name
    class Meta:
        abstract=True

class Branch(Named):
    address=m.CharField('Manzil',max_length=240,blank=True)
    link=m.URLField('Xarita havolasi',max_length=2048,blank=True,validators=[URLValidator(schemes=['https','http'])],help_text='Google Maps, Yandex Maps yoki boshqa xarita havolasini qo‘ying. Bo‘sh qoldirilsa, tugma yashiriladi.')
    position=m.CharField('Joylashuvi',choices=[('top','Tepada'),('bottom','Pastda')],default='bottom',max_length=6)
    class Meta:
        verbose_name='Filial'
        verbose_name_plural='Filiallar'

class Priced(Named):
    low=m.PositiveIntegerField('Eng kam narx (so‘m)')
    high=m.PositiveIntegerField('Eng yuqori narx (so‘m)')
    def clean(self):
        if self.low is not None and self.high is not None and self.low>self.high:
            raise ValidationError('Yuqori narx past narxdan kam bo‘lmasligi kerak.')
    class Meta:
        abstract=True

class Product(Priced):
    ingredients=m.TextField('Tarkibi (ixtiyoriy)',blank=True,default='',db_default='',max_length=1200,help_text='Masalan, mol go‘shti, cheddar, pomidor, sous. Bo‘sh qoldirsangiz, menyuda ko‘rinmaydi.')
    low=m.PositiveIntegerField('Narx (so‘m)')
    high=m.PositiveIntegerField(default=0,editable=False)
    discount=m.PositiveSmallIntegerField('Chegirma (%)',null=True,blank=True,validators=[MaxValueValidator(100)],help_text='Ixtiyoriy. Chegirma bo‘lmasa, bo‘sh qoldiring.')

    def clean(self):
        # The old upper bound is retained for historical reference only.
        m.Model.clean(self)

    @property
    def effective_price(self):
        return (self.low*(100-(self.discount or 0))+50)//100

    category=m.CharField('Toifa',max_length=50)
    image=m.PositiveSmallIntegerField('Rasm raqami',default=0,validators=[MaxValueValidator(8)])
    upload=m.ImageField('Rasm yuklash',upload_to='taomlar/',blank=True)
    photo=m.URLField('Rasm URL',blank=True,validators=[URLValidator(schemes=['https'])])
    class Meta:
        verbose_name='Taom'
        verbose_name_plural='Taomlar'

class Zone(Priced):
    class Meta:
        verbose_name='Hudud'
        verbose_name_plural='Yetkazish hududlari'

class Order(m.Model):
    customer=m.CharField('Mijoz ismi',max_length=80,blank=True,default='')
    phone=m.CharField('Telefon raqami',max_length=13,blank=True,default='')
    created=m.DateTimeField('Vaqt',auto_now_add=True)
    items=m.TextField('Taomlar')
    destination=m.CharField('Yetkazish',max_length=150)
    low=m.PositiveBigIntegerField('Jami (min)')
    high=m.PositiveBigIntegerField('Jami (maks)')
    state=m.CharField('Holat',max_length=20,default='new',choices=[('new','Yangi'),('cook','Tayyorlanmoqda'),('done','Yakunlangan'),('cancel','Bekor qilingan')])
    def __str__(self): return f'Sinov #{self.pk}'
    class Meta:
        verbose_name='Sinov buyurtmasi'
        verbose_name_plural='Sinov buyurtmalari'

class BotTeam(m.Model):
    owner=m.PositiveBigIntegerField(primary_key=True)
    senior=m.PositiveBigIntegerField(null=True)
    juniors=m.JSONField(default=list)
    revision=m.PositiveBigIntegerField(default=0)

class BotInvite(m.Model):
    team=m.ForeignKey(BotTeam,on_delete=m.CASCADE)
    issuer=m.PositiveBigIntegerField()
    digest=m.CharField(max_length=64,unique=True)
    expires=m.DateTimeField()
    senior=m.BooleanField(default=False)

class OrderAlert(m.Model):
    order=m.ForeignKey(Order,on_delete=m.CASCADE)
    recipient=m.PositiveBigIntegerField()
    due=m.DateTimeField(db_index=True)
    attempts=m.PositiveIntegerField(default=0)

    class Meta:
        unique_together=(('order','recipient'),)
