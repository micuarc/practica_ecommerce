from django.contrib import admin
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet
 
from django.http import HttpResponseRedirect
from django import forms
from django.utils.html import format_html

from .models import Pedido, PedidoItem
from stock.models import ProductoStock
from tienda.models import Producto


# Widget personalizado para añadir data-precio en las opciones del select
class ProductoSelect(forms.Select):
	def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
		option = super().create_option(name, value, label, selected, index, subindex=subindex, attrs=attrs)
		try:
			prod_id = int(value)
			prod = Producto.objects.filter(pk=prod_id).first()
			if prod is not None:
				option.setdefault('attrs', {})
				option['attrs']['data-precio'] = str(getattr(prod, 'precio', 0))
				# inyectar stock actual también
				try:
					stock_val = getattr(prod, 'cantidad_disponible', None)
					if stock_val is None:
						# intentar obtener desde stock model
						from stock.models import ProductoStock
						try:
							stock_val = ProductoStock.objects.get(producto=prod).cantidad_disponible
						except Exception:
							stock_val = 0
				except Exception:
					stock_val = 0
				option['attrs']['data-stock'] = str(int(stock_val or 0))
		except Exception:
			pass
		return option


class PedidoItemForm(forms.ModelForm):
	class Meta:
		model = PedidoItem
		fields = '__all__'
		widgets = {
			'producto': ProductoSelect(),
		}

# para que el stock de productos se actualice a la par con los pedidos, usaremos
# inline, que es una opción de django que nos permite editar dos modelos relacionados
# editando solo el modelo padre (en este caso, pedido)

class PedidoItemInlineFormset(BaseInlineFormSet):
	
	# valida todos los items del inline antes de guardar el pedido.
	# acumula errores y lanza la validación de error para que el admin los muestre en la UI
	# esto bloquea el guardado si hay problemas de stock
	def clean(self):
		super().clean()
		errores = []
		for form in self.forms:
			if not hasattr(form, 'cleaned_data'):
				continue
			if form.cleaned_data.get('DELETE', False):
				continue
			producto = form.cleaned_data.get('producto')
			cantidad = form.cleaned_data.get('cantidad')
			if not producto or cantidad is None:
				continue
			# cantidad existente en DB (si es edición)
			existing_qty = 0
			try:
				if getattr(form.instance, 'pk', None):
					existing_qty = int(form.instance.cantidad or 0)
			except Exception:
				existing_qty = 0
			# delta a decrementar del stock (solo si es positivo)
			delta = cantidad - existing_qty
			if delta <= 0:
				continue
			try:
				stock = ProductoStock.objects.get(producto=producto)
			except ProductoStock.DoesNotExist:
				errores.append(f'Falta registro de stock para {producto.nombre_producto}')
				continue
			if stock.cantidad_disponible < delta:
				errores.append(f'Stock insuficiente para {producto.nombre_producto} (disponible: {stock.cantidad_disponible}, se requiere: {delta})')

		if errores:
			raise ValidationError(errores)


class PedidoItemInline(admin.TabularInline):
	model = PedidoItem
	formset = PedidoItemInlineFormset
	extra = 0
	# Mostrar precio, stock y subtotal en la tabla inline (solo lectura)
	# Usamos nombres sin sufijo CLP para las columnas visibles
	fields = ('producto', 'cantidad', 'stock', 'precio', 'subtotal')
	readonly_fields = ('stock', 'precio', 'subtotal')
	# Usar el form definido a nivel de módulo
	form = PedidoItemForm

	def precio_clp(self, obj):
		# Mantener el método original por compatibilidad interna
		try:
			return getattr(obj, 'precio_clp', '')
		except Exception:
			return ''
	precio_clp.short_description = 'precio'

	def precio(self, obj):
		# Método visible en admin sin sufijo CLP
		return self.precio_clp(obj)
	precio.short_description = 'precio'

	def subtotal_clp(self, obj):
		try:
			return getattr(obj, 'subtotal_clp', '')
		except Exception:
			return ''
	subtotal_clp.short_description = 'subtotal'

	def subtotal(self, obj):
		return self.subtotal_clp(obj)
	subtotal.short_description = 'subtotal'

	def stock(self, obj):
		# para objetos ya persistidos
		try:
			if obj and getattr(obj, 'producto', None):
				return getattr(obj.producto, 'cantidad_disponible', 0)
		except Exception:
			pass
		return ''
	stock.short_description = 'STOCK'


# Admin form to render `zona` as dropdown and include JS to autofill `envio`
class PedidoAdminForm(forms.ModelForm):
	ZONA_CHOICES = [
		('concepcion_centro', 'Concepción - Centro'),
		('concepcion_otros', 'Concepción - Otros'),
		('talcahuano_hualpen', 'Talcahuano / Hualpén'),
		('sanpedro_chiguayante', 'San Pedro / Chiguayante'),
		('coronel_penco', 'Coronel / Penco'),
		('lota_tome', 'Lota / Tomé'),
		('retiro_tienda', 'Retiro en tienda'),
		('otras_regiones', 'Otras regiones'),
	]

	zona = forms.ChoiceField(choices=[('', '---------')] + ZONA_CHOICES, required=False)

	class Meta:
		model = Pedido
		fields = '__all__'


	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		# Hacer el campo `envio` de solo lectura en el admin (llenable por JS)
		if 'envio' in self.fields:
			self.fields['envio'].widget.attrs['readonly'] = True
			self.fields['envio'].help_text = 'Calculado automáticamente según la zona y el subtotal.'

# modificaremos el comportamiendo default al guardar un registro
class PedidoAdmin(admin.ModelAdmin):
	# Mostrar total sin sufijo CLP en la lista
	list_display = ('id', 'usuario', 'repartidor', 'fecha', 'estado', 'zona', 'total')
	list_filter = ('estado', 'fecha') # filtros disponibles
	search_fields = ('usuario__username',) # podemos buscar por usuario
	inlines = (PedidoItemInline,) # insertar la tabla inline previamente definida

	# usar el formulario custom que incluye la lista de zonas y el JS
	form = PedidoAdminForm

	class Media:
		js = ('pedidos/js/pedido_item_inline.js', 'pedidos/js/pedido_zona.js', 'pedidos/js/pedido_claim.js',)

	# Acciones disponibles en el changelist
	actions = ('tomar_pedidos',)

	# método que sobreescribe el guardado estándar de admin
	# NOTA: los productItem (nuestros inline) aún no se guardan en la DB (solo estan en la request),
	# por lo que se debe validar el stock antes de insertar registros, pues para el lenguaje
	# los objetos aún no existen (ya que solo existen en exec time, metaprogramación)

	def save_model(self, request, obj, form, change):
		# Delegamos al comportamiento por defecto; la validación de stock
		# se realiza en el formset inline (`PedidoItemInlineFormset.clean`).
		super().save_model(request, obj, form, change)

	# Mostrar subtotal y total como campos de solo lectura en el admin (sin sufijo CLP)
	# No mostramos `envio_display` en el formulario para evitar una fila extra;
	# la información relevante se presenta en el helptext del campo `envio`.
	readonly_fields = ('subtotal_items', 'total', 'claim_button')

	def claim_button(self, obj):
		"""Campo readonly que muestra un botón para reclamar el pedido cuando aplique.

		El botón es manejado por JS (`pedido_claim.js`) que hace POST al endpoint seguro.
		"""
		if not obj:
			return ''
		# mostrar solo si no tiene repartidor y está pendiente
		if obj.repartidor is None and getattr(obj, 'estado', '') == 'pendiente':
			return format_html('<a href="#" class="button" id="claim-btn" data-pk="{}">Tomar pedido</a>', obj.pk)
		return ''

	claim_button.short_description = 'Tomar pedido'

	def zona(self, obj):
		"""Mostrar etiqueta legible para la zona usando el nombre `zona` en el admin."""
		_labels = {
			'concepcion_centro': 'Concepción - Centro',
			'concepcion_otros': 'Concepción - Otros',
			'talcahuano_hualpen': 'Talcahuano / Hualpén',
			'sanpedro_chiguayante': 'San Pedro / Chiguayante',
			'coronel_penco': 'Coronel / Penco',
			'lota_tome': 'Lota / Tomé',
			'retiro_tienda': 'Retiro en tienda',
			'otras_regiones': 'Otras regiones',
		}
		z = getattr(obj, 'zona', None)
		if not z:
			return ''
		return _labels.get(z, z)
	zona.short_description = 'Zona'

	def changeform_view(self, request, object_id=None, form_url='', extra_context=None):
		if request.method == 'POST':
			try:
				return super().changeform_view(request, object_id, form_url, extra_context)
			except ValidationError as e:
				# e puede contener una lista de mensajes
				msgs = e.messages if hasattr(e, 'messages') else [str(e)]
				for m in msgs:
					self.message_user(request, m, level=messages.ERROR)
				# Redirigir de vuelta al formulario para que el admin muestre los mensajes
				return HttpResponseRedirect(request.path)
		# GET y otros métodos delegan normalmente
		return super().changeform_view(request, object_id, form_url, extra_context)

	# GUARDADO DE PEDIDOITEM (hijo)
	def save_related(self, request, form, formsets, change):
		# form: datos del pedido <- padre
		# formsets: datos de los items (productos x cantidad) <- hijo

		# Construir snapshot de cantidades previas (si existe pedido)
		pedido_obj = form.instance
		prev_q = {}
		if getattr(pedido_obj, 'pk', None):
			for it in PedidoItem.objects.filter(pedido=pedido_obj):
				prev_q[it.producto.id] = prev_q.get(it.producto.id, 0) + it.cantidad

		# Construir cantidades nuevas a partir de los formsets (sin persistir aún)
		new_q = {}
		for fs in formsets:
			for inline_form in fs.forms:
				if not hasattr(inline_form, 'cleaned_data'):
					continue
				if inline_form.cleaned_data.get('DELETE', False):
					continue
				producto = inline_form.cleaned_data.get('producto')
				cantidad = inline_form.cleaned_data.get('cantidad')
				if not producto or cantidad is None:
					continue
				pid = producto.id
				new_q[pid] = new_q.get(pid, 0) + cantidad

		# Calcular deltas y validar stock ANTES de guardar
		errores = []
		product_ids = set(list(prev_q.keys()) + list(new_q.keys()))
		for pid in product_ids:
			prev = prev_q.get(pid, 0)
			new = new_q.get(pid, 0)
			delta = new - prev
			if delta > 0:
				try:
					stock = ProductoStock.objects.get(producto_id=pid)
				except ProductoStock.DoesNotExist:
					errores.append(f'Falta registro de stock para producto id {pid}')
					continue
				if stock.cantidad_disponible < delta:
					errores.append(f'Stock insuficiente para {stock.producto.nombre_producto} (disponible: {stock.cantidad_disponible}, se requiere: {delta})')

		if errores:
			raise ValidationError(errores)

		# Si todo ok, persistir inlines
		super().save_related(request, form, formsets, change)

		# Aplicar cambios de stock según deltas (sin transacción)
		# Ajuste = prev - new
		for pid in product_ids:
			prev = prev_q.get(pid, 0)
			new = new_q.get(pid, 0)
			adjustment = prev - new
			if adjustment == 0:
				continue
			try:
				stock = ProductoStock.objects.get(producto_id=pid)
			except ProductoStock.DoesNotExist:
				# si no existe registro de stock, saltar (ya validado antes)
				continue
			# Si adjustment > 0: devolver stock (se eliminó o redujo cantidad en el pedido)
			# Si adjustment < 0: consumir más stock (se incrementó cantidad en el pedido)
			stock.cantidad_disponible += adjustment
			stock.save()

		# Calcular subtotal y asignar envio definitivo según zona
		try:
			subtotal = 0
			for it in pedido_obj.items.all():
				subtotal += it.producto.precio * it.cantidad
			# usar el método estático del modelo para decidir envio
			envio_val, nota = Pedido.calcular_envio(pedido_obj.zona, subtotal)
			# asignar (envio_val puede ser None)
			pedido_obj.envio = envio_val
			pedido_obj.save()
		except Exception:
			# no romper el flow si algo falla al recalcular
			pass

	# Mostrar subtotal_items y total (sin sufijo CLP) en el admin
	def subtotal_items(self, obj):
		try:
			return getattr(obj, 'subtotal_items_clp', '')
		except Exception:
			return ''
	subtotal_items.short_description = 'subtotal'

	def total(self, obj):
		try:
			return getattr(obj, 'total_clp', '')
		except Exception:
			return ''
	total.short_description = 'total'

	# eliminar pedido individual
	def delete_model(self, request, obj):
		obj.delete()

	# eliminar varios pedidos
	def delete_queryset(self, request, queryset):
		count = 0
		for obj in queryset:
			obj.delete()
			count += 1

	def tomar_pedidos(self, request, queryset):
		"""Acción de admin: asigna los pedidos seleccionados al usuario que ejecuta la acción.

		Se realiza dentro de una transacción y usando `select_for_update` para
		prevenir race conditions cuando varios repartidores intentan reclamar al mismo tiempo.
		Solo usuarios del grupo `Delivery` podrán reclamar; para otros devolverá mensaje.
		"""
		user = request.user
		if not user.groups.filter(name='Delivery').exists() and not user.is_superuser:
			self.message_user(request, 'No tienes permisos para tomar pedidos.', level=messages.ERROR)
			return
		from django.db import transaction
		claimed = 0
		with transaction.atomic():
			# bloquear filas para los pedidos seleccionados
			qs = queryset.select_for_update()
			for pedido in qs:
				if pedido.repartidor is None and pedido.estado == 'pendiente':
					pedido.repartidor = user
					pedido.save(update_fields=['repartidor'])
					claimed += 1
		if claimed:
			self.message_user(request, f'Se asignaron {claimed} pedido(s) a {user.username}.')
		else:
			self.message_user(request, 'No se asignó ningún pedido (ya estaban tomados o no eran pendientes).')

	tomar_pedidos.short_description = 'Tomar pedidos seleccionados (Delivery)'

class PedidoItemAdmin(admin.ModelAdmin):
	list_display = ('pedido', 'producto', 'cantidad')
	search_fields = ('producto__nombre_producto',)

admin.site.register(Pedido, PedidoAdmin)
admin.site.register(PedidoItem, PedidoItemAdmin)
