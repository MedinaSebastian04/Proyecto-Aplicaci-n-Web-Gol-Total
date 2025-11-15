from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db import transaction
from decimal import Decimal
import uuid

from .models import Pedido, ItemPedido
from carrito.models import Carrito
from inventario.models import MovimientoStock


def crear_pedido_desde_carrito(carrito, datos_envio):
    """Crea un pedido a partir de un carrito de compras"""
    with transaction.atomic():
        # Crear el pedido
        pedido = Pedido.objects.create(
            usuario=carrito.usuario,
            numero_pedido=f"PED-{uuid.uuid4().hex[:8].upper()}",
            nombre=datos_envio['nombre'],
            apellido=datos_envio['apellido'],
            email=datos_envio['email'],
            telefono=datos_envio['telefono'],
            direccion=datos_envio['direccion'],
            ciudad=datos_envio['ciudad'],
            codigo_postal=datos_envio['codigo_postal'],
            metodo_pago=datos_envio['metodo_pago'],
            total=carrito.get_total_precio(),
            notas=datos_envio.get('notas', ''),
        )
        
        # Validar stock antes de crear pedido
        from inventario.models import Stock
        items_sin_stock = []
        
        for item_carrito in carrito.items.all():
            # Verificar stock disponible
            try:
                stock = Stock.objects.get(producto=item_carrito.producto)
                if not stock.puede_vender(item_carrito.cantidad):
                    items_sin_stock.append({
                        'producto': item_carrito.producto.nombre,
                        'solicitado': item_carrito.cantidad,
                        'disponible': stock.cantidad
                    })
            except Stock.DoesNotExist:
                items_sin_stock.append({
                    'producto': item_carrito.producto.nombre,
                    'solicitado': item_carrito.cantidad,
                    'disponible': 0
                })
        
        # Si hay items sin stock, abortar la transacción
        if items_sin_stock:
            error_msg = "Stock insuficiente para: "
            error_details = []
            for item in items_sin_stock:
                error_details.append(f"{item['producto']} (solicitado: {item['solicitado']}, disponible: {item['disponible']})")
            error_msg += ", ".join(error_details)
            raise ValueError(error_msg)
        
        # Crear los items del pedido y reducir stock
        for item_carrito in carrito.items.all():
            # Crear item del pedido
            ItemPedido.objects.create(
                pedido=pedido,
                producto=item_carrito.producto,
                precio=item_carrito.get_precio_unitario(),
                cantidad=item_carrito.cantidad
            )
            
            # Reducir stock de manera segura
            stock = Stock.objects.get(producto=item_carrito.producto)
            stock_reducido = stock.reducir_stock(item_carrito.cantidad)
            
            # Solo registrar movimiento si la reducción fue exitosa
            if stock_reducido:
                MovimientoStock.objects.create(
                    stock=stock,
                    tipo='SALIDA',
                    cantidad=item_carrito.cantidad,
                    motivo=f'Venta - Pedido {pedido.numero_pedido}',
                    usuario=carrito.usuario.username if carrito.usuario else 'Anónimo'
                )
            else:
                # Esto no debería ocurrir si la validación previa funciona correctamente
                raise ValueError(f'Error inesperado al reducir stock para {item_carrito.producto.nombre}')
        
        # Limpiar el carrito
        carrito.items.all().delete()
        
        return pedido


@login_required
def historial_pedidos(request):
    """Vista para mostrar el historial de pedidos del usuario"""
    pedidos = Pedido.objects.filter(usuario=request.user).order_by('-fecha_creacion')
    
    context = {
        'pedidos': pedidos,
    }
    
    return render(request, 'pedidos/historial.html', context)


@login_required
def detalle_pedido(request, numero_pedido):
    """Vista para mostrar el detalle de un pedido específico"""
    pedido = get_object_or_404(
        Pedido, 
        numero_pedido=numero_pedido,
        usuario=request.user
    )
    
    items = pedido.items.all().select_related('producto')
    
    context = {
        'pedido': pedido,
        'items': items,
    }
    
    return render(request, 'pedidos/detalle.html', context)


def seguimiento_pedido(request):
    """Vista para rastrear un pedido usando el número de pedido"""
    pedido = None
    numero_pedido = request.GET.get('numero')
    
    if numero_pedido:
        try:
            pedido = Pedido.objects.get(numero_pedido=numero_pedido.upper())
        except Pedido.DoesNotExist:
            messages.error(request, f'No se encontró el pedido {numero_pedido}')
    
    context = {
        'pedido': pedido,
        'numero_pedido': numero_pedido,
    }
    
    return render(request, 'pedidos/seguimiento.html', context)


@require_POST
def confirmar_pedido(request, numero_pedido):
    """Vista para confirmar un pedido (cambiar estado a CONFIRMADO)"""
    if not request.user.is_staff:
        return JsonResponse({'error': 'No autorizado'}, status=403)
    
    try:
        pedido = Pedido.objects.get(numero_pedido=numero_pedido)
        
        if pedido.estado == 'PENDIENTE':
            pedido.estado = 'CONFIRMADO'
            pedido.save()
            
            # Enviar email de confirmación (opcional)
            if pedido.email:
                enviar_email_estado_pedido(pedido)
            
            return JsonResponse({
                'success': True,
                'mensaje': f'Pedido {numero_pedido} confirmado exitosamente',
                'nuevo_estado': 'CONFIRMADO'
            })
        else:
            return JsonResponse({
                'error': f'El pedido está en estado {pedido.get_estado_display()}, no se puede confirmar'
            }, status=400)
            
    except Pedido.DoesNotExist:
        return JsonResponse({'error': 'Pedido no encontrado'}, status=404)


@require_POST
def cambiar_estado_pedido(request, numero_pedido):
    """Vista para cambiar el estado de un pedido"""
    if not request.user.is_staff:
        return JsonResponse({'error': 'No autorizado'}, status=403)
    
    nuevo_estado = request.POST.get('estado')
    
    if nuevo_estado not in dict(Pedido.ESTADO_CHOICES):
        return JsonResponse({'error': 'Estado inválido'}, status=400)
    
    try:
        pedido = Pedido.objects.get(numero_pedido=numero_pedido)
        estado_anterior = pedido.estado
        
        pedido.estado = nuevo_estado
        pedido.save()
        
        # Enviar email de actualización (opcional)
        if pedido.email:
            enviar_email_estado_pedido(pedido)
        
        return JsonResponse({
            'success': True,
            'mensaje': f'Estado del pedido {numero_pedido} actualizado de {estado_anterior} a {nuevo_estado}',
            'estado_anterior': estado_anterior,
            'nuevo_estado': nuevo_estado
        })
        
    except Pedido.DoesNotExist:
        return JsonResponse({'error': 'Pedido no encontrado'}, status=404)


def enviar_email_estado_pedido(pedido):
    """Enviar notificación usando la app 'notificaciones'."""
    try:
        from notificaciones.utils import enviar_notificacion
    except ImportError:
        # Fallback al send_mail original si no existe la app
        from django.core.mail import send_mail as _send_mail
        def enviar_notificacion(email, asunto, mensaje, guardar=True):
            if not email: return False
            _send_mail(asunto, mensaje, getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@tiendafutbol.com'), [email], fail_silently=True)
            return True

    if not getattr(pedido, 'email', None):
        return

    asunto_map = {
        'CONFIRMADO': f'Pedido confirmado - {pedido.numero_pedido}',
        'PROCESANDO': f'Pedido en proceso - {pedido.numero_pedido}',
        'ENVIADO': f'Pedido enviado - {pedido.numero_pedido}',
        'ENTREGADO': f'Pedido entregado - {pedido.numero_pedido}',
        'CANCELADO': f'Pedido cancelado - {pedido.numero_pedido}',
    }

    mensaje_map = {
        'CONFIRMADO': f'Tu pedido {pedido.numero_pedido} ha sido confirmado y será procesado pronto.',
        'PROCESANDO': f'Tu pedido {pedido.numero_pedido} está siendo preparado.',
        'ENVIADO': f'Tu pedido {pedido.numero_pedido} ha sido enviado. Lo recibirás pronto.',
        'ENTREGADO': f'Tu pedido {pedido.numero_pedido} ha sido entregado. ¡Gracias por tu compra!',
        'CANCELADO': f'Tu pedido {pedido.numero_pedido} ha sido cancelado.',
    }

    asunto = asunto_map.get(pedido.estado, f'Actualización de pedido - {pedido.numero_pedido}')
    mensaje = mensaje_map.get(pedido.estado, f'El estado de tu pedido {pedido.numero_pedido} ha sido actualizado.')

    enviar_notificacion(pedido.email, asunto, mensaje)

    """Enviar email de notificación cuando cambia el estado del pedido"""
    if not pedido.email:
        return
    
    asunto_map = {
        'CONFIRMADO': f'Pedido confirmado - {pedido.numero_pedido}',
        'PROCESANDO': f'Pedido en proceso - {pedido.numero_pedido}',
        'ENVIADO': f'Pedido enviado - {pedido.numero_pedido}',
        'ENTREGADO': f'Pedido entregado - {pedido.numero_pedido}',
        'CANCELADO': f'Pedido cancelado - {pedido.numero_pedido}',
    }
    
    mensaje_map = {
        'CONFIRMADO': f'Tu pedido {pedido.numero_pedido} ha sido confirmado y será procesado pronto.',
        'PROCESANDO': f'Tu pedido {pedido.numero_pedido} está siendo preparado.',
        'ENVIADO': f'Tu pedido {pedido.numero_pedido} ha sido enviado. Lo recibirás pronto.',
        'ENTREGADO': f'Tu pedido {pedido.numero_pedido} ha sido entregado. ¡Gracias por tu compra!',
        'CANCELADO': f'Tu pedido {pedido.numero_pedido} ha sido cancelado.',
    }
    
    try:
        send_mail(
            subject=asunto_map.get(pedido.estado, f'Actualización de pedido - {pedido.numero_pedido}'),
            message=mensaje_map.get(pedido.estado, f'El estado de tu pedido {pedido.numero_pedido} ha sido actualizado a {pedido.get_estado_display()}.'),
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@tiendafutbol.com'),
            recipient_list=[pedido.email],
            fail_silently=True,
        )
    except Exception as e:
        print(f"Error enviando email: {e}")


def estadisticas_pedidos(request):
    """Vista para mostrar estadísticas de pedidos (solo para staff)"""
    if not request.user.is_staff:
        return redirect('productos:inicio')
    
    from django.db.models import Count, Sum
    from django.utils import timezone
    from datetime import timedelta
    
    # Estadísticas generales
    total_pedidos = Pedido.objects.count()
    pedidos_mes = Pedido.objects.filter(
        fecha_creacion__gte=timezone.now() - timedelta(days=30)
    ).count()
    
    # Ventas por estado
    ventas_por_estado = Pedido.objects.values('estado').annotate(
        cantidad=Count('id'),
        total_ventas=Sum('total')
    ).order_by('estado')
    
    # Productos más vendidos
    from django.db.models import F
    productos_vendidos = ItemPedido.objects.values(
        'producto__nombre'
    ).annotate(
        cantidad_vendida=Sum('cantidad')
    ).order_by('-cantidad_vendida')[:10]
    
    context = {
        'total_pedidos': total_pedidos,
        'pedidos_mes': pedidos_mes,
        'ventas_por_estado': ventas_por_estado,
        'productos_vendidos': productos_vendidos,
    }
    
    return render(request, 'pedidos/estadisticas.html', context)