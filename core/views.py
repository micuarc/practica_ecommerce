from django.shortcuts import render

# Create your views here.
def index(request):
    return render(request, "core/index.html")

def category(request):
    return render(request, "core/category.html")

def despachos(request):
    return render(request, "core/despachos.html")

def registro(request):
    return render(request, "core/registro.html")

def encuentranos(request):
    return render (request, 'core/encuentranos.html')