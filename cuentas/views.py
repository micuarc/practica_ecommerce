from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User, Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.apps import apps
from tienda.models import Producto
from .forms import BaseRegisterForm
from pedidos.models import Pedido
from .models import UserProfile

# Create your views

# crear grupo; obtenerlo de existir
# consta con permisos específicos
# content type se encarga de asignar los permisos al modelo
# https://docs.djangoproject.com/en/5.2/topics/auth/default/#programmatically-creating-permissions

def get_or_create_group(nombre_grupo, codename_permisos):
    grupo, created = Group.objects.get_or_create(name=nombre_grupo)
    if created:
        # si existe o se acaba de crear, se asignan los permisos al modelo
        content_type = ContentType.objects.get_for_model(Producto)
        permisos = Permission.objects.filter(content_type=content_type, codename__in=codename_permisos)
        # setear permisos al grupo
        grupo.permissions.set(permisos)
    return grupo

def registro_grupo_reponedor(request):
     # usuario envia form al sv
     if request.method == 'POST':
        # crea una instancia del formulario con los datos del user
        form = BaseRegisterForm(request.POST)
        # verificar validez de data ingresada
        if form.is_valid():
            nuevo_usuario = form.save(commit=False) # crea el user sin commitearlo hasta el momento
            nuevo_usuario.set_password(form.cleaned_data['password']) # set_password hashea implícitamente
            nuevo_usuario.is_staff = True # puede entrar a /admin
            nuevo_usuario.save()

            # crear perfil con rut
            rut = form.cleaned_data.get('rut')
            if rut:
                UserProfile.objects.update_or_create(user=nuevo_usuario, defaults={'rut': rut or ''})

            # crear/obtener grupo con su nombre y permisos
            # permisos: puede ver productos, y puede ver/modificar solo la tabla de stock
            grupo = get_or_create_group('Reponedor', ['view_producto'])

            # añadir permisos para ProductoStock (view + change)
            try:
                prod_stock_model = apps.get_model('stock', 'productostock')
                ct_stock = ContentType.objects.get_for_model(prod_stock_model)
                permisos_stock = Permission.objects.filter(content_type=ct_stock, codename__in=['view_productostock', 'change_productostock'])
                grupo.permissions.add(*permisos_stock)
            except Exception:
                # en caso de que el modelo o permisos no existan aún (migrations), no crash
                pass

            nuevo_usuario.groups.add(grupo)

            # mensaje visible en template
            messages.success(request, 'Registro exitoso. Ahora puede iniciar sesión en el panel de admin.')
            return redirect('index')
     else:
         # usuario vista página (get)
         form = BaseRegisterForm()

     return render(request, 'cuentas/registro.html', {
         'form': form,
         'titulo': 'Registro Reponedor',
         'group_name': 'Reponedor'
     })


def registro_grupo_delivery(request):
    if request.method == 'POST':
        form = BaseRegisterForm(request.POST)
        if form.is_valid():
            nuevo_usuario = form.save(commit=False)
            nuevo_usuario.set_password(form.cleaned_data['password'])
            nuevo_usuario.is_staff = True
            nuevo_usuario.save()

            # crear perfil con rut
            rut = form.cleaned_data.get('rut')
            if rut:
                UserProfile.objects.update_or_create(user=nuevo_usuario, defaults={'rut': rut or ''})
            
            # Delivery solo debe poder ver pedidos; la asignación se realiza mediante `claim_pedido`
            grupo = get_or_create_group('Delivery', ['view_pedido'])
            nuevo_usuario.groups.add(grupo)

            # mensaje visible en template
            messages.success(request, 'Registro exitoso. Ahora puede iniciar sesión en el panel de admin.')
            return redirect('index')
        # si el form no es válido, dejamos `form` con errores para renderizar abajo
    else:
        # GET: instanciar formulario vacío para mostrar en la página
        form = BaseRegisterForm()

    # Al final, siempre devolver una respuesta renderizada (GET o POST inválido)
    return render(request, 'cuentas/registro.html', {
        'form': form,
        'titulo': 'Registro Delivery',
        'group_name': 'Delivery'
    })
