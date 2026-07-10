from django.contrib import admin
from django.contrib.contenttypes.admin import GenericStackedInline
from store.admin import ProductAdmin
from store.models import Product
from tags.models import tagItem


# Register your models here.



class TagInline(GenericStackedInline):
  autocomplete_fields=['tag']
  model = tagItem
  extra = 0
  
  
class CustomProductAdmin(ProductAdmin):
  inlines = [TagInline]
  
  
admin.site.unregister(Product)
admin.site.register(Product, CustomProductAdmin)