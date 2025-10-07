from django.shortcuts import render, get_object_or_404
from .models import Producto

# Create your views here.
def producto_detalle(request, id):
    producto=get_object_or_404(Producto, id=id)
    return render(request, "tienda/producto_detalle.html", {'producto': producto})