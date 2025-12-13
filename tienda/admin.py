from django.contrib import admin
from .models import Categoria, TipoAlimentacion, CondicionAlmacenamiento, Producto

# Register your models here.
class TiendaAdmin(admin.ModelAdmin):
    readonly_fields = ('created', 'updated')
    list_display = ('nombre_producto', 'categoria', 'precio', 'cantidad_disponible', 'condicion_almacenamiento', 'updated')
    ordering = ('categoria', 'precio')
    search_fields = ('nombre_producto', 'categoria__nombre_categoria')
    list_filter = ('categoria', 'condicion_almacenamiento', 'tipos_alimentacion')
    list_per_page = 5

    def cantidad_disponible(self, obj):
        try:
            return obj.cantidad_disponible
        except Exception:
            return 'Ninguno'
    cantidad_disponible.short_description = 'Stock'


admin.site.register(Categoria)
admin.site.register(TipoAlimentacion)
admin.site.register(CondicionAlmacenamiento)
admin.site.register(Producto, TiendaAdmin)