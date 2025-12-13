from django.shortcuts import render, redirect
from django.conf import settings
from django.core.mail import send_mail, BadHeaderError
from django.contrib import messages

from .forms import ContactForm

def contacto(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            # enviar email a Mailtrap (config en settings)
            subject = f"Contacto desde sitio: {form.cleaned_data['name']}"
            body = f"De: {form.cleaned_data['name']} <{form.cleaned_data['email']}>\n\n{form.cleaned_data['content']}"
            from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', None) or getattr(settings, 'EMAIL_HOST_USER', 'webmaster@localhost')
            send_mail(subject, body, from_email, ['sandbox@your-mailtrap'], fail_silently=False)
            messages.success(request, 'Solicitud enviada')
            return redirect('contacto')  # redirige y limpia formulario
    else:
        form = ContactForm()
    return render(request, 'contacto/contacto.html', {'form':form})