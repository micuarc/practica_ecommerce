from django.urls import path
from . import views
from . import views_admin

app_name = 'pedidos'

urlpatterns = [
    path('product-stocks/', views.product_stocks, name='product_stocks'),
    path('product-info/<int:producto_id>/', views.product_info, name='product_info'),
    # Endpoints usados por el JS del admin para mostrar precio/stock en inlines
    path('admin-product-stocks/', views_admin.admin_product_stocks, name='admin_product_stocks'),
    path('admin-product-info/<int:product_id>/', views_admin.admin_product_info, name='admin_product_info'),
    path('tomar_pedido/<int:pedido_id>/', views.tomar_pedido, name='tomar_pedido'),
]
