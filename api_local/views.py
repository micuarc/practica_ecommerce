from rest_framework import viewsets, mixins
from tienda.models import Producto
from .models import ProductoSugerido
from .serializers import ProductoSerializer, ProductoSugeridoSerializer

class ProductoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Producto.objects.select_related('categoria').all()
    serializer_class = ProductoSerializer

class ProductoSugeridoViewSet(mixins.CreateModelMixin,
                                mixins.ListModelMixin,
                                viewsets.GenericViewSet):
    queryset = ProductoSugerido.objects.all()
    serializer_class = ProductoSugeridoSerializer