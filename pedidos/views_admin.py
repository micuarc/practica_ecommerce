from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.shortcuts import get_object_or_404

from tienda.models import Producto
from stock.models import ProductoStock


@require_GET
def admin_product_info(request, product_id):
    """Devuelve JSON con `precio` y `stock` para un producto (usado por JS del admin)."""
    prod = get_object_or_404(Producto, pk=product_id)
    precio = int(getattr(prod, 'precio', 0) or 0)
    stock_val = 0
    try:
        ps = ProductoStock.objects.filter(producto=prod).first()
        if ps:
            stock_val = int(ps.cantidad_disponible or 0)
    except Exception:
        stock_val = 0
    return JsonResponse({'precio': precio, 'stock': stock_val})


@require_GET
def admin_product_stocks(request):
    """Devuelve mapa {producto_id: stock} para uso inicial del JS del admin."""
    data = {}
    for ps in ProductoStock.objects.select_related('producto').all():
        try:
            data[str(ps.producto_id)] = int(ps.cantidad_disponible or 0)
        except Exception:
            data[str(ps.producto_id)] = 0
    return JsonResponse(data)
