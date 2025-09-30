from django.contrib import admin
from .models import Product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('sku','name','price','stock','active')
    search_fields = ('sku','name')

# Register your models here.
