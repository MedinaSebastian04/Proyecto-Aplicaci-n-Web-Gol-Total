from .models import Notificacion

def notificaciones_no_leidas(request):
    if request.user.is_authenticated:
        count = Notificacion.objects.filter(usuario=request.user, leido=False).count()
        return {'notificaciones_no_leidas': count}
    return {'notificaciones_no_leidas': 0}
