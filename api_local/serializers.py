from rest_framework import serializers
from tienda.models import Producto
from .models import ProductoSugerido

class ProductoSerializer(serializers.ModelSerializer):
    categoria = serializers.CharField(source='categoria.nombre_categoria', read_only=True)
    imagen_url = serializers.SerializerMethodField()
    cantidad_disponible = serializers.SerializerMethodField()
    detalle_corto = serializers.SerializerMethodField()

    class Meta:
        model = Producto
        fields = ['id', 'nombre_producto', 'precio', 'detalle_corto', 'categoria', 'imagen_url', 'cantidad_disponible']

    def get_imagen_url(self, obj):
        request = self.context.get('request')
        try:
            url = obj.imagen_principal.url
            if request is not None:
                return request.build_absolute_uri(url)
            return url
        except Exception:
            return None

    def get_cantidad_disponible(self, obj):
        return int(getattr(obj, 'cantidad_disponible', 0) or 0)

    def get_detalle_corto(self, obj):
        if obj.detalle:
            return (obj.detalle[:160] + '...') if len(obj.detalle) > 160 else obj.detalle
        return ''

class ProductoSugeridoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductoSugerido
        fields = ['id', 'titulo', 'descripcion', 'email_contacto', 'fecha_creacion', 'telefono_opcional']
        read_only_fields = ['id', 'fecha_creacion']