from django.db import models

# Create your models here.
class Categoria(models.Model):
    nombre_categoria = models.CharField(max_length=50)
    def __str__(self):
        return self.nombre_categoria

class TipoAlimentacion(models.Model):
    tipo_alimentacion = models.CharField(max_length=50)
    def __str__(self):
        return self.tipo_alimentacion

class CondicionAlmacenamiento(models.Model):
    condicion_almacenamiento = models.CharField(max_length=50)
    def __str__(self):
        return self.condicion_almacenamiento

class Producto(models.Model):
    nombre_producto = models.CharField(max_length=150)
    precio = models.IntegerField(default=0)
    detalle = models.TextField()
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT) # evita que se borre una categoría si hay productos que la usan
    condicion_almacenamiento = models.ForeignKey(CondicionAlmacenamiento, on_delete=models.PROTECT)
    tipos_alimentacion = models.ManyToManyField(TipoAlimentacion, related_name="productos") # puede haber más de un tipo de alimentación asociada
    imagen_principal = models.ImageField(upload_to="productos", verbose_name="Producto")
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.nombre_producto
    
    # función estática para mostrar los precios con formato chileno en el front
    @property
    def precio_clp(self):
        precio_str = str(self.precio)
        grupos_cdu = []
        cdu_actual = ""
        for digito in range(len(precio_str)-1, -1, -1):
            cdu_actual = precio_str[digito] + cdu_actual
            if len(cdu_actual) == 3:
                grupos_cdu.insert(0, cdu_actual)
                cdu_actual= ""

        if cdu_actual:
            grupos_cdu.insert(0, cdu_actual)

        return "$" + ".".join(grupos_cdu)
