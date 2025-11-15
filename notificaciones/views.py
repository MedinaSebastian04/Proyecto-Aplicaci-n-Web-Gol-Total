from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Notificacion

def lista_notificaciones(request):
    # Lista todas las notificaciones del usuario
    notificaciones = Notificacion.objects.filter(usuario=request.user).order_by('-fecha_creacion')
    return render(request, 'notificaciones/lista.html', {'notificaciones': notificaciones})

@login_required
def marcar_todas_leidas(request):
    if request.method == "POST":
        Notificacion.objects.filter(usuario=request.user, leido=False).update(leido=True)
        return JsonResponse({"success": True})
    return JsonResponse({"success": False}, status=400)


