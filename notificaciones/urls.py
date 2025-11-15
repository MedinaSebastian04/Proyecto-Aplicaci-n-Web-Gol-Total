from django.urls import path
from . import views

app_name = 'notificaciones'

urlpatterns = [
    path('', views.lista_notificaciones, name='lista'),
    path('marcar-todas/', views.marcar_todas_leidas, name='marcar_todas_leidas'),
]


