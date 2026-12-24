from django.contrib import admin
from .models import Branch,Product,Zone,Order
admin.site.site_header='AHSAN • Boshqaruv'
admin.site.site_title='Ahsan'
admin.site.index_title='Restoran boshqaruvi'

@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display=['name','address','position','active']
    list_editable=['position','active']
    search_fields=['name','address']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    from .panel import ProductForm
    form=ProductForm
    list_display=['name','category','low','discount','active']
    list_editable=['low','discount','active']
    search_fields=['name']
    list_filter=['category','active']

@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display=['name','low','high','active']
    list_editable=['low','high','active']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display=['id','created','destination','low','high','state']
    list_editable=['state']
    list_filter=['state','created']
    ordering=['-created']
    readonly_fields=['customer','phone','items','destination','low','high','created']
    def has_add_permission(self,request): return False
