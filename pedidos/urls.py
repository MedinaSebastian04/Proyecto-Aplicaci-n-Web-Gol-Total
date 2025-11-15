from django.urls import path
from . import views

app_name = 'pedidos'

urlpatterns = [
    # Vistas para usuarios
    path('historial/', views.historial_pedidos, name='historial'),
    path('detalle/<str:numero_pedido>/', views.detalle_pedido, name='detalle'),
    path('seguimiento/', views.seguimiento_pedido, name='seguimiento'),
    
    # APIs para gestión de pedidos (staff)
    path('api/confirmar/<str:numero_pedido>/', views.confirmar_pedido, name='confirmar_pedido'),
    path('api/cambiar-estado/<str:numero_pedido>/', views.cambiar_estado_pedido, name='cambiar_estado'),
    
    # Estadísticas (staff)
    path('estadisticas/', views.estadisticas_pedidos, name='estadisticas'),
]