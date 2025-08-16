from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductSerializer
from users.serializers import AddressSerializer
from users.models import Address

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'quantity', 'price']
        read_only_fields = ['id', 'price']

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    shipping_address = AddressSerializer(read_only=True)
    billing_address = AddressSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Order
        fields = ['id', 'status', 'status_display', 'shipping_address', 'billing_address', 
                  'payment_method', 'shipping_price', 'total_price', 'items', 
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'total_price', 'created_at', 'updated_at']

class OrderCreateSerializer(serializers.ModelSerializer):
    shipping_address_id = serializers.PrimaryKeyRelatedField(
        queryset=Address.objects.all(), write_only=True, source='shipping_address'
    )
    billing_address_id = serializers.PrimaryKeyRelatedField(
        queryset=Address.objects.all(), write_only=True, source='billing_address'
    )
    
    class Meta:
        model = Order
        fields = ['shipping_address_id', 'billing_address_id', 'payment_method']
    
    def validate_shipping_address_id(self, value):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("You must be authenticated to create an order.")
            
        if value.user != request.user:
            raise serializers.ValidationError("You can only use your own addresses.")
        return value
    
    def validate_billing_address_id(self, value):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("You must be authenticated to create an order.")
            
        if value.user != request.user:
            raise serializers.ValidationError("You can only use your own addresses.")
        return value