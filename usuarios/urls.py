from django.urls import path
from . import views

app_name = 'usuarios'  # importante

urlpatterns = [
    path('registro/', views.registro, name='registro'),
    path('login/', views.login_usuario, name='login'),
    path('logout/', views.logout_usuario, name='logout'),  # 👈 aquí cambia el name
    path('perfil/', views.perfil, name='perfil'),
]
