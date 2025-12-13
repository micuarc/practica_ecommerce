from django.contrib import admin
from .models import ProductoSugerido

class ProductoSugeridoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'email_contacto', 'fecha_creacion')
    readonly_fields = ('fecha_creacion',)


# Registrar explícitamente sin usar el decorador
admin.site.register(ProductoSugerido, ProductoSugeridoAdmin)
