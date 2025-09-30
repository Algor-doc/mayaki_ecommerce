# orders/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework import viewsets
from django.shortcuts import get_object_or_404
from django.conf import settings
from .models import Order
from .serializers import OrderSerializer
from products.models import ProductVariant
import stripe

stripe.api_key = getattr(settings, 'STRIPE_SECRET_KEY', None)

# Simple OrderViewSet for admin/users
class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all().order_by('-created_at')
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Order.objects.all().order_by('-created_at')
        return Order.objects.filter(user=user).order_by('-created_at')

# Cart API using session
class CartView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        cart = request.session.get('cart', {})
        # enrichir
        items = []
        total = 0
        for vid, qty in cart.items():
            try:
                variant = ProductVariant.objects.get(pk=vid)
                line_total = float(variant.price) * int(qty)
                items.append({
                    'variant_id': variant.id,
                    'product_name': variant.product.name,
                    'sku': variant.sku,
                    'qty': int(qty),
                    'unit_price': float(variant.price),
                    'line_total': line_total
                })
                total += line_total
            except ProductVariant.DoesNotExist:
                continue
        return Response({'items': items, 'total': total, 'count': len(items)})

    def post(self, request):
        # add/update item
        vid = str(request.data.get('variant_id'))
        qty = int(request.data.get('qty', 1))
        if not vid:
            return Response({'detail': 'variant_id required'}, status=status.HTTP_400_BAD_REQUEST)
        cart = request.session.get('cart', {})
        cart[vid] = cart.get(vid, 0) + qty
        request.session['cart'] = cart
        request.session.modified = True
        return Response({'ok': True, 'cart': cart})

    def delete(self, request):
        # remove variant from cart: expect variant_id
        vid = str(request.data.get('variant_id'))
        cart = request.session.get('cart', {})
        if vid in cart:
            cart.pop(vid)
            request.session['cart'] = cart
            request.session.modified = True
        return Response({'ok': True, 'cart': cart})

# Checkout: create Stripe Checkout Session from session cart
class CreateStripeSessionView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        cart = request.session.get('cart', {})
        if not cart:
            return Response({'detail': 'Cart empty'}, status=status.HTTP_400_BAD_REQUEST)
        line_items = []
        for vid, qty in cart.items():
            variant = get_object_or_404(ProductVariant, pk=vid)
            line_items.append({
                'price_data': {
                    'currency': 'usd',  # adapter selon besoin
                    'product_data': {'name': variant.product.name},
                    'unit_amount': int(float(variant.price) * 100),
                },
                'quantity': int(qty)
            })
        # create stripe session
        try:
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=line_items,
                mode='payment',
                success_url=settings.FRONTEND_SUCCESS_URL,
                cancel_url=settings.FRONTEND_CANCEL_URL,
            )
            return Response({'url': session.url})
        except Exception as e:
            return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Webhook handler to mark orders paid (skeleton)
class StripeWebhookView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        endpoint_secret = getattr(settings, 'STRIPE_ENDPOINT_SECRET', None)
        try:
            event = stripe.Webhook.construct_event(payload, sig_header, endpoint_secret) if endpoint_secret else stripe.Event.construct_from(request.data, stripe.api_key)
        except Exception as e:
            return Response(status=status.HTTP_400_BAD_REQUEST)
        # handle event types
        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            # TODO: reconcile session -> create order or mark order paid
            # tu peux stocker metadata dans session pour associer à l'ordre
        return Response(status=status.HTTP_200_OK)

