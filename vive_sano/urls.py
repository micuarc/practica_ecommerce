"""vive_sano URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from core import views as core_views
from tienda import views as tienda_views
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', core_views.index, name="index"),
    path('category/', core_views.category, name="category"),
    path('despachos/', core_views.despachos, name="despachos"),
    path('registro', core_views.registro, name="registro"),
    path('encuentranos', core_views.encuentranos, name="encuentranos"),
    path('producto/<int:id>/', tienda_views.producto_detalle, name='producto_detalle'),
    path('productos_por_categoria/<str:nombre_categoria>/', tienda_views.productos_por_categoria, name='productos_por_categoria'),
    ]

if settings.DEBUG:
    from django.conf.urls.static import static
    urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
