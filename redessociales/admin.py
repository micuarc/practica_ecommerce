from django.contrib import admin
from .models import Link_Redes_Sociales

# Register your models here.

class LinkRedAdmin(admin.ModelAdmin):
    pass

admin.site.register(Link_Redes_Sociales,LinkRedAdmin)
