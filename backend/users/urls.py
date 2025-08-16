from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, AddressViewSet

router = DefaultRouter()
router.register('', UserViewSet, basename='users')
router.register('addresses', AddressViewSet, basename='addresses')

urlpatterns = [
    path('', include(router.urls)),
]