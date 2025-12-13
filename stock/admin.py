from django.contrib import admin
from .models import ProductoStock


class ProductoStockAdmin(admin.ModelAdmin):
	list_display = ('producto', 'cantidad_disponible')
	search_fields = ('producto__nombre_producto',)


admin.site.register(ProductoStock, ProductoStockAdmin)
