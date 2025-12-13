
from django.http import JsonResponse
from django.db import transaction

from .models import Pedido, PedidoItem
from tienda.models import Producto
from stock.models import ProductoStock

def product_stocks(request):
	# endpoint json para tomar stock actual de productos
	# devuelve un diccionario {<prod_id> : cantidad}
	stocks = ProductoStock.objects.select_related('producto').all()
	data = {str(s.producto_id): s.cantidad_disponible for s in stocks}
	return JsonResponse(data)

def product_info(request, producto_id):
	# endpoint json para tomar stock actual de productos
	# devuelve un diccionario {<prod_id> : cantidad}
	try:
		prod = Producto.objects.get(id=producto_id)
	except Producto.DoesNotExist:
		return JsonResponse({'error': 'Producto no encontrado'}, status=404)
	try:
		stock_obj = ProductoStock.objects.get(producto=prod)
		stock_val = int(stock_obj.cantidad_disponible or 0)
	except ProductoStock.DoesNotExist:
		stock_val = 0
	return JsonResponse({'precio': int(getattr(prod, 'precio', 0) or 0), 'stock': stock_val})


def tomar_pedido(request, pedido_id: int):
	# permite que un repartidor tome un pedido
	if request.method != 'POST':
		return JsonResponse({'error': 'Solo post esta permitido'}, status=405)

	user = getattr(request, 'user', None)
	if not (user and user.is_authenticated):
		return JsonResponse({'error': 'No autenticado'}, status=401)

	if not user.groups.filter(name='Delivery').exists():
		return JsonResponse({'error': 'No tienes permiso para asignarte pedidos.'}, status=403)

	# usar transacción y lock para evitar race conditions al reclamar
	try:
		with transaction.atomic():
			pedido = Pedido.objects.select_for_update().get(id=pedido_id)
			# validaciones
			if pedido.repartidor and pedido.repartidor != user:
				return JsonResponse({'error': 'Pedido ya asignado a otro repartidor.'}, status=403)
			if pedido.estado != 'pendiente':
				return JsonResponse({'error': 'Solo se pueden tomar pedidos en estado pendiente.'}, status=403)
			if pedido.repartidor is None:
				pedido.repartidor = user
				pedido.save(update_fields=['repartidor'])
				return JsonResponse({'ok': True, 'pedido_id': pedido.id, 'repartidor': user.username})
			# si ya estaba asignado al mismo user, devolver ok
			if pedido.repartidor == user:
				return JsonResponse({'ok': True, 'pedido_id': pedido.id, 'repartidor': user.username})

	except Pedido.DoesNotExist:
		return JsonResponse({'error': 'Pedido no encontrado.'}, status=404)
	except Exception:
		return JsonResponse({'error': 'Error al intentar asignar el pedido.'}, status=500)
