# orders/serializers.py
# orders/serializers.py
from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductVariantSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    variant = serializers.PrimaryKeyRelatedField(queryset=None)  # set queryset in __init__
    variant_detail = ProductVariantSerializer(source='variant', read_only=True)

    class Meta:
        model = OrderItem
        fields = ['id', 'variant', 'variant_detail', 'qty', 'price']
        read_only_fields = ['id', 'price', 'variant_detail']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Import late to avoid circular imports
        from products.models import ProductVariant
        self.fields['variant'].queryset = ProductVariant.objects.filter(active=True)

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = ['id', 'user', 'total', 'status', 'created_at', 'shipping_address', 'payment_intent', 'items']
        read_only_fields = ['id', 'total', 'status', 'created_at', 'payment_intent']

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        # user from context if available
        request = self.context.get('request', None)
        user = request.user if request and request.user.is_authenticated else None

        order = Order.objects.create(user=user, total=0, shipping_address=validated_data.get('shipping_address', {}))

        total = 0
        for it in items_data:
            variant = it['variant']
            qty = int(it['qty'])
            price = variant.price
            OrderItem.objects.create(order=order, variant=variant, qty=qty, price=price)
            total += price * qty
            # decrement stock here or in webhook after payment (safer to lock)
            variant.stock = max(0, variant.stock - qty)
            variant.save(update_fields=['stock'])

        order.total = total
        order.save(update_fields=['total'])
        return order

