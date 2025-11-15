from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Usuario
from django.urls import reverse
from .forms import PerfilForm
from notificaciones.models import Notificacion

def registro(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        telefono = request.POST.get('telefono', '')
        if Usuario.objects.filter(username=username).exists():
            messages.error(request, 'El nombre de usuario ya existe.')
        else:
            user = Usuario.objects.create_user(username=username, email=email, password=password, telefono=telefono)
            messages.success(request, 'Usuario registrado correctamente.')
            return redirect('usuarios:login')
    return render(request, 'usuarios/registro.html')

def login_usuario(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect(reverse('productos:inicio'))
        else:
            messages.error(request, 'Credenciales incorrectas.')
    return render(request, 'usuarios/login.html')

def logout_usuario(request):
    logout(request)
    return redirect('usuarios:login')

@login_required
def perfil(request):
    usuario = request.user
    if request.method == 'POST':
        form = PerfilForm(request.POST, request.FILES, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tu perfil ha sido actualizado correctamente.')
            return redirect('usuarios:perfil')
    else:
        form = PerfilForm(instance=usuario)

    return render(request, 'usuarios/perfil.html', {'form': form})

@login_required
def lista_notificaciones(request):
    notificaciones = Notificacion.objects.filter(usuario=request.user).order_by('-fecha_creacion')
    return render(request, 'notificaciones/lista_notificaciones.html', {'notificaciones': notificaciones})
