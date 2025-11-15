from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Carrito, ItemCarrito
from productos.models import Producto
from decimal import Decimal
import json

def obtener_carrito(request):
    """Obtener o crear carrito para el usuario actual o sesión"""
    if request.user.is_authenticated:
        carrito, created = Carrito.objects.get_or_create(usuario=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        carrito, created = Carrito.objects.get_or_create(session_key=session_key)
    return carrito

def ver_carrito(request):
    """Vista principal del carrito de compras"""
    carrito = obtener_carrito(request)
    items = carrito.items.all().select_related('producto')
    
    # Calcular totales
    total_items = carrito.get_total_items()
    total_precio = carrito.get_total_precio()
    
    # Información de envío
    costo_envio = Decimal('10.00') if total_precio < Decimal('100.00') else Decimal('0.00')
    total_final = total_precio + costo_envio
    envio_gratis = total_precio >= Decimal('100.00')
    cantidad_para_envio_gratis = max(Decimal('0.00'), Decimal('100.00') - total_precio) if not envio_gratis else Decimal('0.00')
    
    # Información adicional para cada item
    items_info = []
    for item in items:
        item_data = {
            'item': item,
            'producto': item.producto,
            'precio_unitario': item.get_precio_unitario(),
            'precio_total': item.get_precio_total(),
            'disponible': item.producto.disponible,
        }
        items_info.append(item_data)
    
    context = {
        'carrito': carrito,
        'items': items_info,
        'total_items': total_items,
        'total_precio': total_precio,
        'costo_envio': costo_envio,
        'total_final': total_final,
        'envio_gratis': envio_gratis,
        'cantidad_para_envio_gratis': cantidad_para_envio_gratis,
        'carrito_vacio': total_items == 0,
    }
    
    return render(request, 'carrito/carrito.html', context)

@require_POST
def agregar_al_carrito(request):
    """Agregar producto al carrito via AJAX"""
    try:
        data = json.loads(request.body)
        producto_id = data.get('producto_id')
        cantidad = int(data.get('cantidad', 1))
        
        if cantidad <= 0:
            return JsonResponse({
                'success': False,
                'message': 'La cantidad debe ser mayor a 0'
            })
        
        producto = get_object_or_404(Producto, id=producto_id, disponible=True)
        carrito = obtener_carrito(request)
        
        # Verificar si el producto ya está en el carrito
        item, created = ItemCarrito.objects.get_or_create(
            carrito=carrito,
            producto=producto,
            defaults={'cantidad': cantidad}
        )
        
        if not created:
            # Si ya existe, actualizar cantidad
            item.cantidad += cantidad
            item.save()
        
        # Calcular totales actualizados
        total_items = carrito.get_total_items()
        total_precio = carrito.get_total_precio()
        
        return JsonResponse({
            'success': True,
            'message': f'{producto.nombre} agregado al carrito',
            'total_items': total_items,
            'total_precio': str(total_precio),
            'item_cantidad': item.cantidad,
            'item_total': str(item.get_precio_total())
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error al agregar el producto al carrito'
        })

@require_POST
def actualizar_carrito(request):
    """Actualizar cantidad de un item del carrito"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        cantidad = int(data.get('cantidad', 1))
        
        carrito = obtener_carrito(request)
        item = get_object_or_404(ItemCarrito, id=item_id, carrito=carrito)
        
        if cantidad <= 0:
            # Si la cantidad es 0 o negativa, eliminar el item
            item.delete()
            action = 'removed'
        else:
            # Actualizar cantidad
            item.cantidad = cantidad
            item.save()
            action = 'updated'
        
        # Calcular totales actualizados
        total_items = carrito.get_total_items()
        total_precio = carrito.get_total_precio()
        
        response_data = {
            'success': True,
            'action': action,
            'total_items': total_items,
            'total_precio': str(total_precio),
        }
        
        if action == 'updated':
            response_data.update({
                'item_cantidad': item.cantidad,
                'item_total': str(item.get_precio_total())
            })
        
        return JsonResponse(response_data)
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error al actualizar el carrito'
        })

@require_POST
def eliminar_del_carrito(request):
    """Eliminar un producto del carrito"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        
        carrito = obtener_carrito(request)
        item = get_object_or_404(ItemCarrito, id=item_id, carrito=carrito)
        
        producto_nombre = item.producto.nombre
        item.delete()
        
        # Calcular totales actualizados
        total_items = carrito.get_total_items()
        total_precio = carrito.get_total_precio()
        
        return JsonResponse({
            'success': True,
            'message': f'{producto_nombre} eliminado del carrito',
            'total_items': total_items,
            'total_precio': str(total_precio),
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': 'Error al eliminar el producto del carrito'
        })

def limpiar_carrito(request):
    """Limpiar todo el carrito"""
    carrito = obtener_carrito(request)
    carrito.limpiar()
    
    messages.success(request, 'Carrito limpiado exitosamente')
    return redirect('carrito:ver_carrito')

def checkout(request):
    """Vista del proceso de checkout"""
    carrito = obtener_carrito(request)
    items = carrito.items.all().select_related('producto')
    
    if not items.exists():
        messages.warning(request, 'Tu carrito está vacío')
        return redirect('carrito:ver_carrito')
    
    # Verificar disponibilidad de productos
    productos_no_disponibles = []
    for item in items:
        if not item.producto.disponible:
            productos_no_disponibles.append(item.producto.nombre)
    
    if productos_no_disponibles:
        messages.error(
            request, 
            f'Los siguientes productos ya no están disponibles: {", ".join(productos_no_disponibles)}'
        )
        return redirect('carrito:ver_carrito')
    
    # Calcular totales
    total_items = carrito.get_total_items()
    total_precio = carrito.get_total_precio()
    
    # Información de envío (simulada)
    costo_envio = Decimal('10.00') if total_precio < Decimal('100.00') else Decimal('0.00')
    total_final = total_precio + costo_envio
    envio_gratis = total_precio >= Decimal('100.00')
    cantidad_para_envio_gratis = max(Decimal('0.00'), Decimal('100.00') - total_precio) if not envio_gratis else Decimal('0.00')
    
    context = {
        'carrito': carrito,
        'items': items,
        'total_items': total_items,
        'total_precio': total_precio,
        'costo_envio': costo_envio,
        'total_final': total_final,
        'envio_gratis': envio_gratis,
        'cantidad_para_envio_gratis': cantidad_para_envio_gratis,
    }
    
    return render(request, 'carrito/checkout.html', context)

@require_POST
def procesar_checkout(request):
    """Procesar el checkout y crear pedido"""
    carrito = obtener_carrito(request)
    
    if not carrito.items.exists():
        messages.error(request, 'No hay productos en el carrito')
        return redirect('carrito:ver_carrito')
    
    # Obtener datos del formulario
    datos_envio = {
        'nombre': request.POST.get('nombre'),
        'apellido': request.POST.get('apellido'),
        'email': request.POST.get('email'),
        'telefono': request.POST.get('telefono'),
        'direccion': request.POST.get('direccion'),
        'ciudad': request.POST.get('ciudad'),
        'codigo_postal': request.POST.get('codigo_postal'),
        'metodo_pago': request.POST.get('metodo_pago', 'EFECTIVO'),
        'notas': request.POST.get('notas', ''),
    }
    
    # Validar datos requeridos
    campos_requeridos = ['nombre', 'apellido', 'email', 'telefono', 'direccion', 'ciudad', 'codigo_postal']
    for campo in campos_requeridos:
        if not datos_envio.get(campo):
            messages.error(request, f'El campo {campo} es requerido')
            return redirect('carrito:checkout')
    
    try:
        # Importar función de creación de pedidos
        from pedidos.views import crear_pedido_desde_carrito
        
        # Crear el pedido
        pedido = crear_pedido_desde_carrito(carrito, datos_envio)
        
        messages.success(
            request, 
            f'¡Pedido creado exitosamente! Tu número de pedido es: {pedido.numero_pedido}'
        )
        
        # Redirigir al detalle del pedido si el usuario está autenticado
        if request.user.is_authenticated:
            return redirect('pedidos:detalle', numero_pedido=pedido.numero_pedido)
        else:
            # Para usuarios no autenticados, redirigir al seguimiento
            return redirect('pedidos:seguimiento')
            
    except Exception as e:
        messages.error(request, f'Error al procesar el pedido: {str(e)}')
        return redirect('carrito:checkout')

def get_carrito_count(request):
    """API endpoint para obtener la cantidad de items en el carrito"""
    carrito = obtener_carrito(request)
    return JsonResponse({
        'count': carrito.get_total_items(),
        'total': str(carrito.get_total_precio())
    })