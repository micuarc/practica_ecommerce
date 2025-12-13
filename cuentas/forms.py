from django import forms
from django.contrib.auth.models import User
from .models import UserProfile

class BaseRegisterForm(forms.ModelForm):
    # contraseña + repetición para validar
    password = forms.CharField(widget=forms.PasswordInput, label='Contraseña')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Confirme su contraseña')
    rut = forms.CharField(max_length=12, required=True, label='RUT')

    class Meta:
        model = User
        fields = ('username', 'email','first_name', 'last_name')

    # validar inputs: contraseñas que coincidan; rut y email unicos
    def clean(self):
        cleaned = super().clean()
        password1 = cleaned.get('password')
        password2 = cleaned.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Las contraseñas no coinciden")
        email = cleaned.get('email')
        rut = cleaned.get('rut')
        buscar_email_en_db = User.objects.filter(email__iexact=email)
        # el RUT se guarda en UserProfile; buscar ahí
        buscar_rut_en_db = UserProfile.objects.filter(rut__iexact=rut)
        if buscar_email_en_db.exists():
            raise forms.ValidationError({'email': 'Ya existe un usuario con ese email.'})
        if buscar_rut_en_db.exists():
            raise forms.ValidationError({'rut': 'Ya existe un usuario con ese RUT.'})
        return cleaned