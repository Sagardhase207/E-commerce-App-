from rest_framework import serializers
from .models import Order, OrderItem
from products.models import Product
from products.serializers import ProductSerializer
from users.serializers import AddressSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'quantity', 'price', 'total_price']
        read_only_fields = ['id', 'price', 'total_price']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = AddressSerializer(read_only=True)
    billing_address = AddressSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    order_number = serializers.CharField(read_only=True)
    total_items = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'user', 'status', 'status_display', 
            'payment_status', 'payment_status_display', 'payment_method', 'payment_method_display',
            'shipping_address', 'billing_address', 'subtotal', 'shipping_cost',
            'tax', 'discount', 'total', 'tracking_number', 'notes', 'items',
            'total_items', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'order_number', 'user', 'subtotal', 'total', 'created_at', 'updated_at'
        ]

class OrderCreateSerializer(serializers.ModelSerializer):
    shipping_address_id = serializers.IntegerField(write_only=True)
    billing_address_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Order
        fields = [
            'shipping_address_id', 'billing_address_id', 'payment_method',
            'notes'
        ]
    
    def validate_shipping_address_id(self, value):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("You must be authenticated to create an order.")
            
        user = request.user
        try:
            address = user.addresses.get(id=value)
            return address.id
        except:
            raise serializers.ValidationError("Invalid shipping address.")
    
    def validate_billing_address_id(self, value):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("You must be authenticated to create an order.")
            
        user = request.user
        try:
            address = user.addresses.get(id=value)
            return address.id
        except:
            raise serializers.ValidationError("Invalid billing address.")
    
    def create(self, validated_data):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("You must be authenticated to create an order.")
            
        user = request.user
        cart = user.cart
        
        # Check if cart is empty
        if cart.items.count() == 0:
            raise serializers.ValidationError({"non_field_errors": ["Your cart is empty."]})
        
        # Get addresses
        shipping_address_id = validated_data.pop('shipping_address_id')
        billing_address_id = validated_data.pop('billing_address_id', shipping_address_id)
        
        # Calculate totals
        subtotal = cart.total_price
        shipping_cost = 0  # Could be calculated based on shipping method, weight, etc.
        tax = subtotal * 0.1  # Example: 10% tax
        total = subtotal + shipping_cost + tax
        
        # Create order
        order = Order.objects.create(
            user=user,
            shipping_address_id=shipping_address_id,
            billing_address_id=billing_address_id,
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            tax=tax,
            total=total,
            **validated_data
        )
        
        # Create order items from cart items
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price,
                total_price=cart_item.product.price * cart_item.quantity
            )
            
            # Update product stock
            product = cart_item.product
            product.stock -= cart_item.quantity
            product.save()
        
        # Clear the cart
        cart.items.all().delete()
        
        return order

class OrderUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['status', 'payment_status', 'tracking_number', 'notes']