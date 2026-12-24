from django.db import migrations

def seed(apps,schema_editor):
    Product=apps.get_model('shop','Product')
    Zone=apps.get_model('shop','Zone')
    for name,lo,cat,hi,img in [
        ('Hot-dog',12,'Sendvichlar',15,0),
        ('Lavash',28,'Lavash',45,1),
        ('Nonburger',28,'Burgerlar',40,2),
        ('10 xil pitsa',35,'Pitsa',150,3),
        ('Tandir lavash',35,'Lavash',45,4),
        ('KFC',25,'Gazaklar',120,5),
        ('Kartoshka fri · 100 g',10,'Gazaklar',10,6),
        ('Longer',33,'Sendvichlar',33,7),
        ('Donarli gamburger',30,'Burgerlar',30,8),
        ('Chikenburger',33,'Burgerlar',33,7),
        ('Lavash + fri + kola',45,'Kombo',45,1),
        ('Tandir lavash + fri + kola',49,'Kombo',49,4),
        ('2 kishilik pitsa set',105,'Kombo',105,3)]:
        Product.objects.create(name=name,low=lo*1000,category=cat,high=hi*1000,image=img)
    for i,name in enumerate(['Andijon Siti','Xrabek to‘rt ko‘cha atrofi','Adir ko‘chasi','Jevachi','Chilon']):
        Zone.objects.create(name=name,low=10000 if i>2 else 0,high=15000 if i>2 else 0)

class Migration(migrations.Migration):
    dependencies=[('shop','0001_initial')]
    operations=[migrations.RunPython(seed)]
