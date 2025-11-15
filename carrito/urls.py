from django.urls import path
from . import views

app_name = 'carrito'

urlpatterns = [
    path('', views.ver_carrito, name='ver_carrito'),
    path('agregar/', views.agregar_al_carrito, name='agregar'),
    path('actualizar/', views.actualizar_carrito, name='actualizar'),
    path('eliminar/', views.eliminar_del_carrito, name='eliminar'),
    path('limpiar/', views.limpiar_carrito, name='limpiar'),
    path('checkout/', views.checkout, name='checkout'),
    path('procesar-checkout/', views.procesar_checkout, name='procesar_checkout'),
    path('api/count/', views.get_carrito_count, name='api_count'),
]