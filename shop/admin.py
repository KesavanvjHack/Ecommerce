from django.contrib import admin
from .models import *

class  CategoryAdmin(admin.ModelAdmin):
    
    list_display = ('id','name', 'image', 'description', 'status', 'created_at')
    
class ProductAdmin(admin.ModelAdmin):
    
    list_display = ('id','category', 'name', 'vendor', 'product_image', 'quantity', 'original_price', 'selling_price', 'description', 'status', 'trending', 'created_at')

    search_fields = ('name','id')
    
class CartAdmin(admin.ModelAdmin):
    
    list_display = ('id','user', 'product', 'product_qty', 'created_at', 'total_cost')
    

class FavouriteAdmin(admin.ModelAdmin):
    
    list_display = ('id','user', 'product')


admin.site.register(Category, CategoryAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Cart, CartAdmin)
admin.site.register(Favourite, FavouriteAdmin)

