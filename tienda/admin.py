from django.contrib import admin
from .models import Categoria, TipoAlimentacion, CondicionAlmacenamiento, Producto

# Register your models here.
class TiendaAdmin(admin.ModelAdmin):
    readonly_fields=('created', 'updated')
    list_per_page = 5 

admin.site.register(Categoria)
admin.site.register(TipoAlimentacion)
admin.site.register(CondicionAlmacenamiento)
admin.site.register(Producto, TiendaAdmin)