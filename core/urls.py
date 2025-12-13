from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('category/', views.category, name="category"),
    path('despachos/', views.despachos, name="despachos"),
    path('registro', views.registro, name="registro"),
    path('api_productos/', views.api_productos_consumer, name='api_productos_consumer'),
    path('sugerir-producto/', views.pagina_sugerir_producto, name='sugerir_producto'),
    path('sugerencias/', views.pagina_ver_sugerencias, name='ver_sugerencias'),
    # legacy / template link expects 'sugerencias' name
    path('sugerencias/', views.pagina_ver_sugerencias, name='sugerencias'),
    path('test_404', views.test_404, name="test_404"),
]