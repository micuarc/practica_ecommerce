from django.urls import path
from .views import ProductoViewSet, ProductoSugeridoViewSet

urlpatterns = [
	# mostrar productos y detalles con viewset actions
	path('productos/', ProductoViewSet.as_view({'get': 'list'}), name='api_productos_list'),
	path('productos/<int:pk>/', ProductoViewSet.as_view({'get': 'retrieve'}), name='api_producto_detail'),

	# sugerencias de productos: mostrar y crear
	path('sugerencias_producto/', ProductoSugeridoViewSet.as_view({'get': 'list', 'post': 'create'}), name='api_sugerencias'),
]