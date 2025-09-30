"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# core/urls.py
from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from products.views import ProductViewSet, ProductVariantViewSet, CategoryViewSet, BrandViewSet
from orders.views import OrderViewSet, CartView, CreateStripeSessionView, StripeWebhookView

router = routers.DefaultRouter()
router.register(r'products', ProductViewSet, basename='product')
router.register(r'variants', ProductVariantViewSet, basename='variant')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'brands', BrandViewSet, basename='brand')
router.register(r'orders', OrderViewSet, basename='order')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/cart/', CartView.as_view(), name='cart'),
    path('api/checkout/stripe/', CreateStripeSessionView.as_view(), name='stripe-create-session'),
    path('api/webhooks/stripe/', StripeWebhookView.as_view(), name='stripe-webhook'),
    # path('api-auth/', include('rest_framework.urls')),  # utile en dev
]
