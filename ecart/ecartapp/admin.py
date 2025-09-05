from django.contrib import admin
from ecartapp.models import product

# Register your models here.

class ProductAdmin(admin.ModelAdmin):
    list_display=['name','price','pdetails','cat','is_active']
    list_filter=['cat','price','is_active']
    
admin.site.register(product,ProductAdmin)
