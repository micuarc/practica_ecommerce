from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from .models import Producto, Categoria

# Create your views here.
def producto_detalle(request, id):
    producto=get_object_or_404(Producto, id=id)
    return render(request, "tienda/producto_detalle.html", {'producto': producto})

def productos_por_categoria(request, nombre_categoria):
    categoria = get_object_or_404(Categoria, nombre_categoria__iexact=nombre_categoria) # si no encuentra categoría, devuelve not found
    productos_list = Producto.objects.filter(categoria=categoria) # filtra la lista de producots según la categoría 
    # paginación cada 3 elementos
    paginator = Paginator(productos_list, 3) 
    page_number = request.GET.get('page')
    productos = paginator.get_page(page_number)
    # diccionario devuelve las categorías, los productos y el paginador
    return render(request, "tienda/productos_por_categoria.html", {
        "categoria": categoria,
        "productos": productos,
        "paginator": paginator,
    })