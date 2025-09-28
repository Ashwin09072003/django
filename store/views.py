from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
import stripe
import json
from decimal import Decimal
from .models import Product, Order, OrderItem

# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


def home(request):
    """Main page displaying products and orders"""
    products = Product.objects.all()
    orders = Order.objects.filter(status='paid').order_by('-created_at')[:10]
    
    context = {
        'products': products,
        'orders': orders,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
    }
    return render(request, 'store/home.html', context)


@require_POST
def create_checkout_session(request):
    """Create Stripe checkout session"""
    try:
        # Parse the cart data from request
        cart_data = json.loads(request.body)
        
        # Debug: Check if Stripe is properly configured
        if not settings.STRIPE_SECRET_KEY or settings.STRIPE_SECRET_KEY == 'sk_test_your_secret_key_here':
            return JsonResponse({'error': 'Stripe secret key not configured'}, status=500)
        
        # Validate cart data
        if not cart_data or not isinstance(cart_data, dict):
            return JsonResponse({'error': 'Invalid cart data'}, status=400)
        
        # Calculate total and create order
        total_amount = Decimal('0.00')
        order_items = []
        
        for product_id, quantity in cart_data.items():
            if quantity <= 0:
                continue
                
            try:
                product = Product.objects.get(id=product_id)
                item_total = product.price * quantity
                total_amount += item_total
                order_items.append({
                    'product': product,
                    'quantity': quantity,
                    'price': product.price
                })
            except Product.DoesNotExist:
                return JsonResponse({'error': f'Product {product_id} not found'}, status=400)
        
        if total_amount <= 0:
            return JsonResponse({'error': 'Cart is empty'}, status=400)
        
        # Create order
        order = Order.objects.create(
            total_amount=total_amount,
            status='pending'
        )
        
        # Create order items
        for item_data in order_items:
            OrderItem.objects.create(
                order=order,
                product=item_data['product'],
                quantity=item_data['quantity'],
                price=item_data['price']
            )
        
        # Create Stripe checkout session
        line_items = []
        for item_data in order_items:
            line_items.append({
                'price_data': {
                    'currency': 'inr',
                    'product_data': {
                        'name': item_data['product'].name,
                        'description': item_data['product'].description,
                    },
                    'unit_amount': int(item_data['product'].price * 100),  # Convert to cents
                },
                'quantity': item_data['quantity'],
            })
        
        print(f"Creating Stripe session with {len(line_items)} items")
        print(f"Total amount: {total_amount}")
        
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=request.build_absolute_uri(f'/success/{order.id}/'),
            cancel_url=request.build_absolute_uri('/'),
            metadata={
                'order_id': str(order.id),
            }
        )
        
        # Update order with Stripe session ID
        order.stripe_session_id = checkout_session.id
        order.save()
        
        return JsonResponse({
            'checkout_url': checkout_session.url,
            'order_id': str(order.id)
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def success(request, order_id):
    """Handle successful payment"""
    try:
        order = get_object_or_404(Order, id=order_id)
        
        # Retrieve the session from Stripe to verify payment
        if order.stripe_session_id:
            session = stripe.checkout.Session.retrieve(order.stripe_session_id)
            
            if session.payment_status == 'paid':
                order.status = 'paid'
                order.save()
                messages.success(request, f'Payment successful! Order {order.id} has been completed.')
            else:
                messages.error(request, 'Payment was not completed.')
        else:
            messages.error(request, 'Invalid order.')
            
    except Exception as e:
        messages.error(request, f'Error processing payment: {str(e)}')
    
    return redirect('home')


@csrf_exempt
def stripe_webhook(request):
    """Handle Stripe webhooks for payment confirmation"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        return HttpResponse(status=400)
    
    # Handle the checkout.session.completed event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        order_id = session['metadata']['order_id']
        
        try:
            order = Order.objects.get(id=order_id)
            order.status = 'paid'
            order.save()
        except Order.DoesNotExist:
            pass
    
    return HttpResponse(status=200)
