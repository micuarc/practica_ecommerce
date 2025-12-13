from django.db import models
from tienda.models import Producto


class ProductoStock(models.Model):
	producto = models.OneToOneField(Producto, on_delete=models.CASCADE)
	cantidad_disponible = models.PositiveIntegerField(default=0)

	def __str__(self):
		return f"Stock de {self.producto.nombre_producto}: {self.cantidad_disponible} unidades"

	def disminuir_stock(self, cantidad: int) -> bool:
		"""Intenta disminuir el stock. Retorna True si se pudo, False si no hay suficiente."""
		if cantidad <= 0:
			return True
		if self.cantidad_disponible >= cantidad:
			self.cantidad_disponible -= cantidad
			self.save()
			return True
		return False
