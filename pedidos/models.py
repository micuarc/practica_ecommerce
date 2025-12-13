from django.db import models
from django.contrib.auth.models import User
from tienda.models import Producto
from stock.models import ProductoStock


class Pedido(models.Model):
	usuario = models.ForeignKey(User, on_delete=models.CASCADE)
	repartidor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='assigned_pedidos')
	fecha = models.DateTimeField(auto_now_add=True)
	estado = models.CharField(max_length=50, choices=[
		('pendiente', 'Pendiente'),
		('enviado', 'Enviado'),
		('entregado', 'Entregado'),
	], default='pendiente')

	zona = models.CharField(max_length=100, null=True, blank=True)
	envio = models.PositiveIntegerField(null=True, blank=True)

	def __str__(self):
		return f"Pedido #{self.id} - {self.usuario.username}"

	def delete(self, *args, **kwargs):
		"""Al eliminar un pedido, devolver las cantidades a ProductoStock.
		Se itera por los items del pedido y se suma la cantidad al stock
		antes de eliminar el pedido. Esto asegura que borrar pedidos restaure
		el inventario incluso si se hace desde el admin o scripts.
		"""
		for item in self.items.all():
			try:
				stock = ProductoStock.objects.get(producto=item.producto)
			except ProductoStock.DoesNotExist:
				# si no existe registro de stock, saltar
				continue
			stock.cantidad_disponible += item.cantidad
			stock.save()
		super().delete(*args, **kwargs)

	@property
	def calcular_envio(zona, subtotal):
		"""Calcula el monto de envío y devuelve una tupla (envio:int|None, nota:str).

		- Si devuelve `None` en `envio`, significa "envío por pagar".
		- Las reglas están centralizadas aquí para que la lógica sea única y testeable.
		"""
		envio_gratis_concepcion = 34990
		envio_gratis_otras_regiones = 58990


		mapa_zonas = {
			'concepcion_centro': (2000, envio_gratis_concepcion),
			'concepcion_otros': (2500, envio_gratis_concepcion),
			'talcahuano_hualpen': (3000, envio_gratis_concepcion),
			'sanpedro_chiguayante': (3500, envio_gratis_concepcion),
			'coronel_penco': (4000, envio_gratis_concepcion),
			'lota_tome': (5000, envio_gratis_concepcion),
			'retiro_tienda': (0, None),
			'otras_regiones': (None, envio_gratis_otras_regiones),
		}

		if zona not in mapa_zonas:
			return (0, 'Zona no especificada; sin cargo por defecto')

		tarifa, minimo_para_envio_gratis = mapa_zonas[zona]
		if tarifa is None:
			# otras_regiones: free if subtotal >= envio_gratis_otras_regiones, otherwise por pagar
			if subtotal >= minimo_para_envio_gratis:
				return (0, 'Envío gratis para otras regiones.')
			return (None, 'Envío por pagar (Blue Express). Se cobrará al recibir el pedido')

		if minimo_para_envio_gratis and subtotal >= minimo_para_envio_gratis:
			return (0, 'Envío gratis en la zona.')

		return (tarifa, 'Cargo de envío según zona')

	@property
	def envio_display(self):
		"""Representación legible del campo `envio` para mostrar en el admin/UI.

		- Si `envio` es `None` y la zona es `otras_regiones`, se muestra 'Envío por pagar'.
		- Si `envio` es `None` y no hay regla conocida, se devuelve '-' como marcador.
		- Si `envio` es un entero se devuelve formateado en CLP.
		"""
		# Mostrar solo las dos etiquetas requeridas por UX: "Por pagar" o "Envío gratis".
		if self.envio is None:
			if getattr(self, 'zona', None) == 'otras_regiones':
				return 'Por pagar'
			# si no hay envío definido y no es otras regiones, devolver cadena vacía
			return ''
		# envio definido como entero
		if int(self.envio or 0) == 0:
			return 'Envío gratis'
		# Para cualquier otro valor (precio numérico) no mostrar texto extra
		return ''

	@property
	def subtotal_items(self):
		"""Suma de subtotales de todos los items (entero)."""
		t = 0
		for it in self.items.all():
			t += getattr(it, 'subtotal', 0)
		return t

	@property
	def subtotal_items_clp(self):
		"""Subtotal formateado en CLP."""
		# utilizar el helper de PedidoItem si está disponible
		items = list(self.items.all())
		if not items:
			return "$0"
		# reutilizar el formateador del primer item
		formatter = getattr(items[0], '_format_clp', None)
		if formatter:
			return formatter(self.subtotal_items)
		# fallback simple
		return f"${self.subtotal_items}"

	@property
	def total(self):
		"""Total final: subtotal de items + envio.

		Comportamiento especial: cuando `envio` es `None` para la zona
		`otras_regiones` se interpreta como "envío por pagar" y por tanto el
		total debe ser igual al subtotal (el envío no se añade al total mostrado).
		Si `envio` es `None` por otra razón, devuelve `None` para indicar que
		no hay total definido.
		"""
		sub = self.subtotal_items
		if self.envio is None:
			if getattr(self, 'zona', None) == 'otras_regiones':
				return sub
			return None
		return sub + int(self.envio or 0)

	@property
	def total_clp(self):
		if self.total is None:
			# Si el total no está definido, mostrar una nota genérica
			# Usar texto breve y consistente con envio_display
			return 'Por pagar'
		items = list(self.items.all())
		if items and hasattr(items[0], '_format_clp'):
			return items[0]._format_clp(self.total)
		return f"${self.total}"


	def is_visible_to(self, user):
		"""Determina si `user` puede ver este pedido.

		Reglas:
		- Superuser: siempre.
		- Propietario (`usuario`): siempre.
		- Repartidor asignado: solo el repartidor asignado.
		- Miembros del grupo `Delivery`: pueden ver pedidos que *no* tengan
		  repartidor asignado y estén en estado `pendiente` (para reclamar).
		- Usuarios con permiso `pedidos.view_pedido`: acceso de fallback.

		Devuelve `True` o `False`.
		"""
		if not user or getattr(user, 'is_anonymous', False):
			return False
		if getattr(user, 'is_superuser', False):
			return True
		if user == self.usuario:
			return True
		if self.repartidor and user == self.repartidor:
			return True
		# Delivery puede ver pedidos sin repartidor y pendientes
		try:
			if user.groups.filter(name='Delivery').exists():
				if self.repartidor is None and self.estado == 'pendiente':
					return True
		except Exception:
			# no fallar si el user no tiene groups por alguna razón
			pass
		# Permiso explícito como fallback
		if hasattr(user, 'has_perm') and user.has_perm('pedidos.view_pedido'):
			return True
		return False


	def assign_self(self, user):
		"""Intentar autoasignar `user` como `repartidor` del pedido.

		Condiciones para permitir la autoasignación:
		- `user` no es anónimo.
		- `self.repartidor` es `None` (no asignado aún).
		- `self.estado` es 'pendiente'.
		- `user` pertenece al grupo `Delivery`.

		Si la asignación tiene éxito, guarda el pedido y devuelve `True`.
		Si no está permitido, devuelve `False` sin modificar el pedido.

		Nota: no maneja condiciones de concurrencia (race conditions). Para
		entornos concurrentes use un bloqueo/`select_for_update` en la vista.
		"""
		if not user or getattr(user, 'is_anonymous', False):
			return False
		if self.repartidor is not None:
			return False
		if self.estado != 'pendiente':
			return False
		try:
			if not user.groups.filter(name='Delivery').exists():
				return False
		except Exception:
			return False
		# Asignar y guardar mínimo de campos
		self.repartidor = user
		self.save(update_fields=['repartidor'])
		return True




class PedidoItem(models.Model):
	pedido = models.ForeignKey(Pedido, related_name='items', on_delete=models.CASCADE)
	producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
	cantidad = models.PositiveIntegerField(default=1)
	precio_unitario = models.IntegerField(null=True, blank=True, help_text='Precio unitario al momento de crear el pedido')

	def __str__(self):
		return f"{self.cantidad} × {self.producto.nombre_producto} (Pedido #{self.pedido.id})"

	def save(self, *args, **kwargs):
		# Asegurar que precio_unitario quede registrado al crear/guardar el item
		try:
			if not self.precio_unitario and getattr(self, 'producto', None):
				self.precio_unitario = getattr(self.producto, 'precio', 0)
		except Exception:
			pass
		super().save(*args, **kwargs)

	@property
	def precio(self):
		"""Precio unitario efectivo: `precio_unitario` si está presente (histórico), sino `Producto.precio`."""
		if getattr(self, 'precio_unitario', None) is not None:
			return int(self.precio_unitario or 0)
		return getattr(self.producto, 'precio', 0)

	@property
	def subtotal(self):
		"""Subtotal en moneda entera (precio * cantidad)."""
		return int(self.precio or 0) * int(self.cantidad or 0)

	@staticmethod
	def _format_clp(valor):
		"""Formatea un entero a string tipo CLP con separador de miles: 12345 -> "$12.345".

		Garantiza que `None` y valores no numéricos no devuelvan la cadena 'None'."""
		if valor is None:
			valor = 0
		try:
			num = int(valor)
		except Exception:
			num = 0
		precio_str = str(abs(num))
		grupos = []
		c = ""
		for d in range(len(precio_str)-1, -1, -1):
			c = precio_str[d] + c
			if len(c) == 3:
				grupos.insert(0, c)
				c = ""
		if c:
			grupos.insert(0, c)
		formatted = "$" + ".".join(grupos)
		if num < 0:
			# indicar negativo si aplica
			return f"-{formatted}"
		return formatted

	@property
	def precio_clp(self):
		return getattr(self.producto, 'precio_clp', self._format_clp(self.precio))

	@property
	def subtotal_clp(self):
		return self._format_clp(self.subtotal)
