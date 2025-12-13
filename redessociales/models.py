from django.db import models

# Create your models here.
class Link_Redes_Sociales(models.Model): 
    key=models.SlugField(max_length=50,unique=True,
                         verbose_name="Key")
    name=models.CharField(max_length=100,verbose_name="Nombre",
                          )
    url=models.URLField(verbose_name="Enlace",blank=True,
                        null=True)
    class Meta():
        verbose_name="Red Social"
        verbose_name_plural="Redes Sociales"

    def __str__(self):
        return self.name
