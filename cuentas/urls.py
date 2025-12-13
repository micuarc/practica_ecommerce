from django.urls import path
from .views import registro_grupo_reponedor, registro_grupo_delivery

urlpatterns = [
    path('registro/reponedor/', registro_grupo_reponedor, name='registro_reponedor'),
    path('registro/delivery/', registro_grupo_delivery, name='registro_delivery'),
]