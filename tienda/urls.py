from django.urls import path
from . import views

urlpatterns = [
    path('producto/<int:id>/', views.producto_detalle, name='producto_detalle'),
    path('productos_por_categoria/<str:nombre_categoria>/', views.productos_por_categoria, name='productos_por_categoria'),
]
