from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Min, Max
from .models import Producto, Categoria

# Create your views here.
def producto_detalle(request, id):
    # TOMAR UN PRODUCTO ESPECÍFICO POR ID
    # para un manejo de errores más limpio, se usa get_object_or_404
    # los parámetros en este caso son el modelo + pair key:value
    # la key será el nombre que manejará el objeto resultante, y el value el nombre del atributo del modelo
    producto=get_object_or_404(Producto, id=id)
    return render(request, "tienda/producto_detalle.html", {'producto': producto})

def productos_por_categoria(request, nombre_categoria):
    # si no encuentra categoría, devuelve not found
    categoria = get_object_or_404(Categoria, nombre_categoria=nombre_categoria)
    # filtra la lista de producots según la categoría. como argumento toma el objeto del paso anterior
    productos_list = Producto.objects.filter(categoria=categoria)
    # Calcular min y max globales para el slider
    precio_min = productos_list.aggregate(Min('precio'))['precio__min'] or 0
    precio_max = productos_list.aggregate(Max('precio'))['precio__max'] or 0

    # Filtrar por rango de precio si se reciben parámetros
    min_param = request.GET.get('min')
    max_param = request.GET.get('max')
    if min_param is not None and max_param is not None:
        try:
            min_val = min_param
            max_val = max_param
            productos_list = productos_list.filter(precio__gte=min_val, precio__lte=max_val)
        except ValueError:
            pass  # Si los parámetros no son válidos, no filtrar

    # paginación cada 3 elementos
    paginator = Paginator(productos_list, 3)
    page_number = request.GET.get('page')
    productos = paginator.get_page(page_number)
    # diccionario devuelve las categorías y los productos
    return render(request, 'tienda/productos_por_categoria.html', {
        'categoria': categoria,
        'productos': productos,
        'precio_min': precio_min,
        'precio_max': precio_max,
    })