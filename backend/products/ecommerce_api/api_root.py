from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.reverse import reverse

@api_view(['GET'])
@permission_classes([AllowAny])
def api_root(request, format=None):
    return Response({
        'users': reverse('users-list', request=request, format=format),
        'products': reverse('product-list', request=request, format=format),
        'cart': reverse('cart-list', request=request, format=format),
        'orders': reverse('orders-list', request=request, format=format),
    })