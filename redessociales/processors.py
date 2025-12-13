from .models import Link_Redes_Sociales
def ctx_redes_sociales(request):
    ctx={}
    links=Link_Redes_Sociales.objects.all()
    for link in links:
        ctx[link.key]=link.url
    return ctx
