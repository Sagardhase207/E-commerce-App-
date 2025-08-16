from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderCreateSerializer
from cart.models import Cart

class OrderViewSet(viewsets.ModelViewSet):
    """
    API endpoint for user orders
    """
    serializer_class = OrderSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.AllowAny]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        # For authenticated users, return their orders
        if self.request.user.is_authenticated:
            return Order.objects.filter(user=self.request.user)
        # For anonymous users (Swagger UI), return an empty queryset
        # This prevents the TypeError when accessing Swagger UI
        return Order.objects.none()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return OrderCreateSerializer
        return OrderSerializer
    
    def perform_create(self, serializer):
        order = serializer.save(user=self.request.user)
        
        # Get user's active cart
        cart = Cart.objects.filter(user=self.request.user, is_active=True).first()
        
        if cart:
            # Create order items from cart items
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    price=cart_item.product.price
                )
            
            # Mark cart as inactive
            cart.is_active = False
            cart.save()
        
        return order