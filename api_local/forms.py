from django import forms
from .models import ProductoSugerido


class ProductoSugeridoForm(forms.ModelForm):
    class Meta:
        model = ProductoSugerido
        fields = ['titulo', 'descripcion', 'email_contacto']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Título'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Descripción'}),
            'email_contacto': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'tu@correo.com'}),
        }
