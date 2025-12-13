from django.urls import path
from . import views

app_name = 'pedidos'

urlpatterns = [
    path('product-stocks/', views.product_stocks, name='product_stocks'),
    path('product-info/<int:producto_id>/', views.product_info, name='product_info'),
    path('tomar_pedido/<int:pedido_id>/', views.tomar_pedido, name='tomar_pedido'),
]
