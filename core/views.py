from django.shortcuts import render, redirect
from django.http import HttpResponseNotFound
from django.contrib import messages


# Create your views here.
def index(request):
    return render(request, "core/index.html")

def category(request):
    return render(request, "core/category.html")

def despachos(request):
    return render(request, "core/despachos.html")

def registro(request):
    return render(request, "core/registro.html")

#para prod
def error_404_view(request, exception=None):
    return render(request, 'core/404.html', status=404)

#para dev
def test_404(request, exception=None):
    return HttpResponseNotFound(render(request, "404.html"))

def api_productos_consumer(request):
    # pagina para consumir la api
    return render(request, 'core/api_productos.html')

def pagina_sugerir_producto(request):
    # Página con formulario para sugerir un producto usando crispy forms.
    try:
        from api_local.forms import ProductoSugeridoForm
    except Exception:
        ProductoSugeridoForm = None

    if request.method == 'POST' and ProductoSugeridoForm is not None:
        form = ProductoSugeridoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Sugerencia enviada. Gracias por colaborar.')
            return redirect('sugerir_producto')
    else:
        form = ProductoSugeridoForm() if ProductoSugeridoForm is not None else None

    return render(request, 'core/sugerir_producto.html', {'form': form})


def pagina_ver_sugerencias(request):
    # Página que muestra productos sugeridos por clientes en una tabla (sin datos personales).
    try:
        from api_local.models import ProductoSugerido
        querySet = ProductoSugerido.objects.order_by('-fecha_creacion').values('id', 'titulo', 'descripcion', 'fecha_creacion')
        # Pass raw description to template and use built-in template filters to truncate/sanitize
        sugerencias = [
            {
                'id': s['id'],
                'titulo': s['titulo'],
                'descripcion': s.get('descripcion', ''),
                'fecha_creacion': s.get('fecha_creacion'),
            }
            for s in querySet
        ]
    except Exception:
        sugerencias = []

    return render(request, 'core/sugerencias_list.html', {'sugerencias': sugerencias})
