from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from core.views import test_404

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('tienda/', include('tienda.urls')),
    path('contacto/', include('contacto.urls')), 
    path('pedidos/', include('pedidos.urls')),
    path('api_local/', include('api_local.urls')),
    path('test_404/', test_404, name='test_404'),
    path('cuentas/', include('cuentas.urls')),
]

if settings.DEBUG:
    from django.conf.urls.static import static
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
    # Forzar 404 personalizado en desarrollo
    handler404 = test_404
