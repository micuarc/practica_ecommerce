from django.db import models

class ProductoSugerido(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    email_contacto = models.EmailField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    telefono_opcional = models.CharField(max_length=30, blank=True, null=True)

    def __str__(self):
        return f"Sugerencia: {self.titulo} ({self.email_contacto or 'sin email'})"
