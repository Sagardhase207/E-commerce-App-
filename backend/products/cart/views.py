from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer, AddToCartSerializer, UpdateCartItemSerializer

class CartViewSet(viewsets.GenericViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartSerializer

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Cart.objects.none()
        return Cart.objects.filter(user=self.request.user)

    def get_or_create_cart(self):
        """Get the user's cart or create one if it doesn't exist."""
        if not self.request.user.is_authenticated:
            return None
        cart, created = Cart.objects.get_or_create(user=self.request.user)
        return cart

    def list(self, request):
        """Get the user's cart."""
        if not request.user.is_authenticated:
            return Response({"detail": "Authentication required to view cart"}, status=status.HTTP_401_UNAUTHORIZED)
        cart = self.get_or_create_cart()
        serializer = self.get_serializer(cart)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def add_item(self, request):
        """Add an item to the cart."""
        if not request.user.is_authenticated:
            return Response({"detail": "Authentication required to add items to cart"}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = AddToCartSerializer(data=request.data)
        if serializer.is_valid():
            cart = self.get_or_create_cart()
            product = serializer.validated_data['product']
            quantity = serializer.validated_data.get('quantity', 1)
            
            # Check if item already exists in cart
            cart_item, created = CartItem.objects.get_or_create(
                cart=cart,
                product=product,
                defaults={'quantity': quantity}
            )
            
            # If item already exists, update quantity
            if not created:
                cart_item.quantity += quantity
                cart_item.save()
            
            # Return updated cart
            cart_serializer = self.get_serializer(cart)
            return Response(cart_serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def update_item(self, request):
        """Update the quantity of an item in the cart."""
        item_id = request.data.get('item_id')
        if not item_id:
            return Response({"detail": "Item ID is required."}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            cart_item = CartItem.objects.get(cart__user=request.user, id=item_id)
        except CartItem.DoesNotExist:
            return Response({"detail": "Item not found in cart."}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = UpdateCartItemSerializer(data=request.data, context={'cart_item': cart_item})
        if serializer.is_valid():
            cart_item.quantity = serializer.validated_data['quantity']
            cart_item.save()
            
            # Return updated cart
            cart_serializer = self.get_serializer(cart_item.cart)
            return Response(cart_serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def remove_item(self, request):
        """Remove an item from the cart."""
        item_id = request.data.get('item_id')
        if not item_id:
            return Response({"detail": "Item ID is required."}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            cart_item = CartItem.objects.get(cart__user=request.user, id=item_id)
        except CartItem.DoesNotExist:
            return Response({"detail": "Item not found in cart."}, status=status.HTTP_404_NOT_FOUND)
        
        cart = cart_item.cart
        cart_item.delete()
        
        # Return updated cart
        cart_serializer = self.get_serializer(cart)
        return Response(cart_serializer.data)

    @action(detail=False, methods=['post'])
    def clear(self, request):
        """Clear all items from the cart."""
        cart = self.get_or_create_cart()
        cart.items.all().delete()
        
        # Return empty cart
        cart_serializer = self.get_serializer(cart)
        return Response(cart_serializer.data)